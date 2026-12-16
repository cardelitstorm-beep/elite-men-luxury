<?php
/**
 * Plugin Name: MODAVO — Ponte PAP para WooCommerce
 * Description: Sincroniza produtos PAP individualmente para rascunhos de produtos externos WooCommerce, com vínculo idempotente e trava fail-closed de publicação.
 * Version: 1.0.0
 * Author: MODAVO
 * Requires Plugins: woocommerce
 */

if (!defined('ABSPATH')) { exit; }

final class MODAVO_PAP_Woo_Bridge {
    const PAGE = 'modavo-pap-woocommerce';
    const PAP_TYPE = 'papafpro_product';
    const APPROVAL_META = '_modavo_publicacao_aprovada';
    const PAP_ID_META = '_modavo_pap_id';
    const SOURCE_META = '_modavo_sync_source';
    const VERSION_META = '_modavo_sync_version';
    const VERSION = '1.0.0';

    public static function init() {
        add_action('admin_menu', array(__CLASS__, 'menu'));
        add_action('admin_post_modavo_pap_wc_sync', array(__CLASS__, 'handle_sync'));
        add_filter('wp_insert_post_data', array(__CLASS__, 'block_unapproved_publish'), 10, 2);
    }

    public static function menu() {
        add_management_page(
            'MODAVO — PAP para WooCommerce',
            'MODAVO — PAP → WooCommerce',
            'manage_woocommerce',
            self::PAGE,
            array(__CLASS__, 'render')
        );
    }

    private static function can_manage() {
        return current_user_can('manage_woocommerce') || current_user_can('manage_options');
    }

    private static function pap_post($pap_id) {
        $post = get_post($pap_id);
        if (!$post || self::PAP_TYPE !== $post->post_type || 'trash' === $post->post_status) {
            return new WP_Error('pap_not_found', 'ID não encontrado como produto ativo do PAP.');
        }
        return $post;
    }

    private static function affiliate_url($pap_id, $post) {
        $url = trim((string) get_post_meta($pap_id, '_modavo_affiliate_url', true));
        if (!$url && preg_match('/<!--\s*MODAVO_AFILIADO:\s*(https:\/\/[^\s]+)\s*-->/', (string) $post->post_content, $m)) {
            $url = trim($m[1]);
        }
        $url = esc_url_raw($url);
        $parts = wp_parse_url($url);
        if (!$url || empty($parts['scheme']) || 'https' !== strtolower($parts['scheme']) ||
            empty($parts['host']) || !preg_match('/(^|\.)meli\.la$/i', $parts['host'])) {
            return new WP_Error('invalid_affiliate_url', 'Link afiliado HTTPS meli.la ausente ou inválido no PAP.');
        }
        return $url;
    }

    private static function find_target($pap_id) {
        $query = new WP_Query(array(
            'post_type' => 'product',
            'post_status' => array('draft', 'pending', 'private', 'publish'),
            'posts_per_page' => 3,
            'fields' => 'ids',
            'meta_key' => self::PAP_ID_META,
            'meta_value' => (string) $pap_id,
            'no_found_rows' => true,
        ));
        if (count($query->posts) > 1) {
            return new WP_Error('multiple_targets', 'Mais de um produto WooCommerce aponta para este PAP. Sincronização bloqueada para evitar duplicidade.');
        }
        if (!$query->posts) return 0;
        $target_id = (int) $query->posts[0];
        if (self::SOURCE_META !== get_post_meta($target_id, self::SOURCE_META, true)) {
            return new WP_Error('foreign_target', 'O produto encontrado não possui a assinatura de origem MODAVO. Nenhuma alteração foi feita.');
        }
        return $target_id;
    }

    private static function sync_one($pap_id) {
        if (!class_exists('WooCommerce') || !function_exists('wc_get_product')) {
            return new WP_Error('woocommerce_unavailable', 'WooCommerce não está ativo.');
        }
        $pap = self::pap_post($pap_id);
        if (is_wp_error($pap)) return $pap;

        $affiliate_url = self::affiliate_url($pap_id, $pap);
        if (is_wp_error($affiliate_url)) return $affiliate_url;

        $image_id = (int) get_post_thumbnail_id($pap_id);
        if (!$image_id || !wp_attachment_is_image($image_id)) {
            return new WP_Error('missing_image', 'PAP sem imagem destacada válida. Produto não sincronizado.');
        }
        if (!trim((string) $pap->post_title)) {
            return new WP_Error('missing_title', 'PAP sem título. Produto não sincronizado.');
        }

        $target_id = self::find_target($pap_id);
        if (is_wp_error($target_id)) return $target_id;

        if (!$target_id) {
            $sku = 'PAP-' . absint($pap_id);
            $sku_owner = wc_get_product_id_by_sku($sku);
            if ($sku_owner) {
                return new WP_Error('sku_collision', 'SKU ' . $sku . ' já pertence a outro produto. Revisão manual necessária.');
            }
            $product = new WC_Product_External();
            $product->set_sku($sku);
            $product->set_status('draft');
            $product->set_name(wp_strip_all_tags($pap->post_title));
            $product->set_description(wp_kses_post($pap->post_content));
            $product->set_short_description(wp_kses_post($pap->post_excerpt));
            $product->set_product_url($affiliate_url);
            $product->set_button_text('Ver oferta');
            $product->set_image_id($image_id);
            $product->update_meta_data(self::PAP_ID_META, (string) $pap_id);
            $product->update_meta_data(self::SOURCE_META, self::SOURCE_META);
            $product->update_meta_data(self::VERSION_META, self::VERSION);
            $product->update_meta_data('_modavo_pap_affiliate_url', $affiliate_url);
            $product->update_meta_data('_modavo_pap_last_sync_gmt', gmdate('c'));
            $product->save();
            $target_id = (int) $product->get_id();
            if (!$target_id) return new WP_Error('create_failed', 'WooCommerce não confirmou a criação do rascunho.');
            return array('id' => $target_id, 'action' => 'created');
        }

        $product = wc_get_product($target_id);
        if (!$product || !$product instanceof WC_Product_External) {
            return new WP_Error('wrong_product_type', 'O produto vinculado não é do tipo externo. Não foi alterado.');
        }
        // Nunca promover status: qualquer sincronização mantém o destino em rascunho.
        $product->set_status('draft');
        $product->set_name(wp_strip_all_tags($pap->post_title));
        $product->set_description(wp_kses_post($pap->post_content));
        $product->set_short_description(wp_kses_post($pap->post_excerpt));
        $product->set_product_url($affiliate_url);
        $product->set_button_text('Ver oferta');
        $product->set_image_id($image_id);
        $product->update_meta_data(self::VERSION_META, self::VERSION);
        $product->update_meta_data('_modavo_pap_affiliate_url', $affiliate_url);
        $product->update_meta_data('_modavo_pap_last_sync_gmt', gmdate('c'));
        $product->save();
        return array('id' => $target_id, 'action' => 'updated_as_draft');
    }

    public static function handle_sync() {
        if (!self::can_manage()) wp_die(esc_html__('Acesso negado.', 'modavo'));
        check_admin_referer(self::PAGE);
        $pap_id = isset($_POST['pap_id']) ? absint(wp_unslash($_POST['pap_id'])) : 0;
        $result = $pap_id ? self::sync_one($pap_id) : new WP_Error('invalid_id', 'Informe um ID PAP válido.');

        if (is_wp_error($result)) {
            $message = rawurlencode($result->get_error_message());
            wp_safe_redirect(add_query_arg(array('page' => self::PAGE, 'modavo_error' => $message), admin_url('tools.php')));
            exit;
        }
        $message = rawurlencode('PAP ' . $pap_id . ' → WooCommerce #' . $result['id'] . ' (' . $result['action'] . '). Status: rascunho.');
        wp_safe_redirect(add_query_arg(array('page' => self::PAGE, 'modavo_notice' => $message), admin_url('tools.php')));
        exit;
    }

    /**
     * Fail-closed: a linked WooCommerce product cannot be published unless
     * the source PAP carries the approval flag AND timestamp + evidence reference.
     * The sync routine itself always writes draft, irrespective of approval.
     */
    public static function block_unapproved_publish($data, $postarr) {
        if (empty($postarr['ID']) || 'product' !== ($data['post_type'] ?? '')) return $data;
        $target_id = absint($postarr['ID']);
        $pap_id = absint(get_post_meta($target_id, self::PAP_ID_META, true));
        if (!$pap_id || 'publish' !== ($data['post_status'] ?? '')) return $data;

        $pap = self::pap_post($pap_id);
        $approved = !is_wp_error($pap)
            && '1' === (string) get_post_meta($pap_id, self::APPROVAL_META, true)
            && '' !== trim((string) get_post_meta($pap_id, 'verified_at', true))
            && '' !== trim((string) get_post_meta($pap_id, 'evidence_ref', true));

        if (!$approved) {
            $data['post_status'] = 'draft';
            if (defined('DOING_AUTOSAVE') && DOING_AUTOSAVE) return $data;
            add_filter('redirect_post_location', static function($location) {
                return add_query_arg('modavo_publication_blocked', '1', $location);
            });
        }
        return $data;
    }

    public static function render() {
        if (!self::can_manage()) return;
        echo '<div class="wrap"><h1>MODAVO — PAP → WooCommerce</h1>';
        echo '<p>Sincronização individual e manual. Cada produto do PAP vira produto externo WooCommerce em <strong>rascunho</strong>. Repetir a operação atualiza o mesmo vínculo, sem criar outro produto.</p>';
        if (!empty($_GET['modavo_error'])) {
            echo '<div class="notice notice-error"><p>' . esc_html(rawurldecode(wp_unslash($_GET['modavo_error']))) . '</p></div>';
        }
        if (!empty($_GET['modavo_notice'])) {
            echo '<div class="notice notice-success"><p>' . esc_html(rawurldecode(wp_unslash($_GET['modavo_notice']))) . '</p></div>';
        }
        if (!empty($_GET['modavo_publication_blocked'])) {
            echo '<div class="notice notice-error"><p>Publicação bloqueada: o PAP de origem não possui aprovação individual verificável.</p></div>';
        }
        if (!post_type_exists(self::PAP_TYPE)) {
            echo '<div class="notice notice-error"><p>O tipo de conteúdo papafpro_product não está registrado. Nenhuma sincronização pode ser executada.</p></div>';
        } elseif (!class_exists('WooCommerce')) {
            echo '<div class="notice notice-error"><p>WooCommerce não está ativo. Nenhuma sincronização pode ser executada.</p></div>';
        }
        echo '<form method="post" action="' . esc_url(admin_url('admin-post.php')) . '">';
        echo '<input type="hidden" name="action" value="modavo_pap_wc_sync">';
        wp_nonce_field(self::PAGE);
        echo '<p><label for="modavo-pap-id"><strong>ID do produto no PAP</strong></label><br>';
        echo '<input id="modavo-pap-id" name="pap_id" type="number" min="1" step="1" required class="small-text"></p>';
        submit_button('Sincronizar este PAP como rascunho');
        echo '</form>';
        echo '<hr><h2>Regras de segurança</h2><ul>';
        echo '<li>Não publica, não importa em lote e não altera o PAP.</li>';
        echo '<li>Exige título, imagem destacada e link HTTPS meli.la no PAP.</li>';
        echo '<li>Usa SKU PAP-{ID} e metadados de vínculo para impedir duplicatas.</li>';
        echo '<li>Sincronizações futuras mantêm o WooCommerce em rascunho.</li>';
        echo '<li>A publicação de produto vinculado é bloqueada sem _modavo_publicacao_aprovada=1, verified_at e evidence_ref no PAP.</li>';
        echo '</ul></div>';
    }
}

MODAVO_PAP_Woo_Bridge::init();
