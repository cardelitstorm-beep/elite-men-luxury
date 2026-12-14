<?php
/**
 * Plugin Name: MODAVO — Resolvedor Mercado Livre para PAP
 * Description: Resolve links do Mercado Livre e permite salvar produtos verificados como rascunho no PAP Afiliados Pro.
 * Version: 0.2.0
 * Author: MODAVO
 */

if (!defined('ABSPATH')) { exit; }

final class MODAVO_ML_PAP_Resolver {
    const PAGE = 'modavo-ml-pap-resolver';

    public static function init() {
        add_action('admin_menu', array(__CLASS__, 'menu'));
    }

    public static function menu() {
        add_management_page(
            'MODAVO — Resolver link Mercado Livre',
            'MODAVO — Resolver link ML',
            'manage_options',
            self::PAGE,
            array(__CLASS__, 'render')
        );
    }

    private static function allowed_host($host) {
        $host = strtolower((string) $host);
        $allowed = array('meli.la', 'mercadolivre.com.br', 'www.mercadolivre.com.br', 'mercadolivre.com', 'www.mercadolivre.com');
        if (in_array($host, $allowed, true)) return true;
        return (bool) preg_match('/(^|\\.)mercadolivre\\.com\\.br$/', $host);
    }

    private static function resolve($url) {
        $url = esc_url_raw(trim($url));
        if (!$url || !wp_http_validate_url($url)) {
            return new WP_Error('invalid_url', 'Informe uma URL HTTPS válida.');
        }
        $parts = wp_parse_url($url);
        if (empty($parts['scheme']) || strtolower($parts['scheme']) !== 'https' || empty($parts['host']) || !self::allowed_host($parts['host'])) {
            return new WP_Error('blocked_host', 'Por segurança, somente links HTTPS do meli.la ou Mercado Livre são aceitos.');
        }

        $current = $url;
        $response = null;
        for ($i = 0; $i < 6; $i++) {
            $p = wp_parse_url($current);
            if (empty($p['host']) || !self::allowed_host($p['host'])) {
                return new WP_Error('redirect_host', 'O redirecionamento saiu dos domínios permitidos do Mercado Livre.');
            }
            $response = wp_safe_remote_get($current, array(
                'timeout' => 20,
                'redirection' => 0,
                'limit_response_size' => 2500000,
                'headers' => array('User-Agent' => 'Mozilla/5.0 (compatible; MODAVOProductResolver/0.1; +https://modavo.com.br)')
            ));
            if (is_wp_error($response)) return $response;
            $code = (int) wp_remote_retrieve_response_code($response);
            $location = wp_remote_retrieve_header($response, 'location');
            if ($code >= 300 && $code < 400 && $location) {
                $current = (string) WP_Http::make_absolute_url($location, $current);
                continue;
            }
            if ($code < 200 || $code >= 300) {
                return new WP_Error('http_status', 'Mercado Livre respondeu HTTP ' . $code . '.');
            }
            break;
        }
        if (!$response || (int) wp_remote_retrieve_response_code($response) >= 300) {
            return new WP_Error('too_many_redirects', 'O link excedeu o limite de redirecionamentos.');
        }
        $html = (string) wp_remote_retrieve_body($response);
        if (!$html) return new WP_Error('empty_page', 'A página final não retornou conteúdo legível.');

        $title = '';
        $image = '';
        $description = '';
        $price = '';
        $currency = 'BRL';
        if (preg_match('/<meta[^>]+property=["\\']og:title["\\'][^>]+content=["\\']([^"\\']+)/i', $html, $m) ||
            preg_match('/<meta[^>]+content=["\\']([^"\\']+)["\\'][^>]+property=["\\']og:title["\\']/i', $html, $m)) $title = html_entity_decode($m[1], ENT_QUOTES, 'UTF-8');
        if (preg_match('/<meta[^>]+property=["\\']og:image["\\'][^>]+content=["\\']([^"\\']+)/i', $html, $m) ||
            preg_match('/<meta[^>]+content=["\\']([^"\\']+)["\\'][^>]+property=["\\']og:image["\\']/i', $html, $m)) $image = html_entity_decode($m[1], ENT_QUOTES, 'UTF-8');
        if (preg_match('/<meta[^>]+name=["\\']description["\\'][^>]+content=["\\']([^"\\']+)/i', $html, $m) ||
            preg_match('/<meta[^>]+content=["\\']([^"\\']+)["\\'][^>]+name=["\\']description["\\']/i', $html, $m)) $description = html_entity_decode($m[1], ENT_QUOTES, 'UTF-8');

        if (preg_match('/"price"\\s*:\\s*"?([0-9]+(?:\\.[0-9]{1,2})?)/i', $html, $m)) $price = $m[1];
        if (!$title && preg_match('/<title[^>]*>(.*?)<\\/title>/is', $html, $m)) $title = trim(html_entity_decode(wp_strip_all_tags($m[1]), ENT_QUOTES, 'UTF-8'));

        return array(
            'final_url' => esc_url_raw($current),
            'title' => sanitize_text_field($title),
            'image' => esc_url_raw($image),
            'description' => sanitize_textarea_field($description),
            'price' => $price,
            'currency' => $currency,
            'http_code' => (int) wp_remote_retrieve_response_code($response),
            'bytes' => strlen($html)
        );
    }


    /**
     * Canonicaliza apenas a representação da URL; preserva query string,
     * pois ela pode carregar parâmetros de atribuição afiliada.
     */
    private static function normalize_affiliate_url($url) {
        $url = html_entity_decode(trim((string) $url), ENT_QUOTES, 'UTF-8');
        $url = esc_url_raw($url);
        if (!$url) return '';
        $parts = wp_parse_url($url);
        if (empty($parts['scheme']) || empty($parts['host'])) return '';
        $scheme = strtolower($parts['scheme']);
        $host = strtolower($parts['host']);
        $port = isset($parts['port']) ? (int) $parts['port'] : 0;
        if (($scheme === 'https' && $port === 443) || ($scheme === 'http' && $port === 80)) $port = 0;
        $path = isset($parts['path']) ? $parts['path'] : '';
        if ($path !== '/') $path = rtrim($path, '/');
        $normalized = $scheme . '://' . $host . ($port ? ':' . $port : '') . $path;
        if (isset($parts['query']) && $parts['query'] !== '') $normalized .= '?' . $parts['query'];
        return $normalized;
    }

    /**
     * Procura o mesmo link em todos os estados, inclusive lixeira.
     * Verifica metadados PAP/Resolvedor e URLs legadas no conteúdo.
     */
    private static function find_duplicate_product($affiliate_url) {
        global $wpdb;
        $needle = self::normalize_affiliate_url($affiliate_url);
        if (!$needle) return 0;

        $parts = wp_parse_url($needle);
        $host = !empty($parts['host']) ? $parts['host'] : '';
        if (!$host) return 0;

        $statuses = array('publish', 'future', 'draft', 'pending', 'private', 'trash');
        $status_placeholders = implode(',', array_fill(0, count($statuses), '%s'));
        $like = '%' . $wpdb->esc_like($host) . '%';
        $sql = "SELECT DISTINCT p.ID, p.post_content, p.post_excerpt, pm.meta_value
            FROM {$wpdb->posts} p
            LEFT JOIN {$wpdb->postmeta} pm
                ON pm.post_id = p.ID
                AND pm.meta_key IN ('papafpro_affiliate_link', '_modavo_affiliate_url')
            WHERE p.post_type = %s
                AND p.post_status IN ($status_placeholders)
                AND (
                    pm.meta_value LIKE %s
                    OR p.post_content LIKE %s
                    OR p.post_excerpt LIKE %s
                )
            ORDER BY p.ID ASC";
        $params = array_merge(array('papafpro_product'), $statuses, array($like, $like, $like));
        $rows = $wpdb->get_results($wpdb->prepare($sql, $params));
        if (!$rows) return 0;

        foreach ($rows as $row) {
            $candidates = array();
            if (!empty($row->meta_value)) $candidates[] = $row->meta_value;
            foreach (array($row->post_content, $row->post_excerpt) as $text) {
                if (!$text) continue;
                if (preg_match_all('~https?://[^\s"\'<>]+~i', $text, $matches)) {
                    foreach ($matches[0] as $match) {
                        $candidates[] = rtrim($match, ".,;:!?)\\]}");
                    }
                }
            }
            foreach ($candidates as $candidate) {
                if (self::normalize_affiliate_url($candidate) === $needle) {
                    return (int) $row->ID;
                }
            }
        }
        return 0;
    }

    private static function save_draft($result, $affiliate_url) {
        if (empty($result['title']) || empty($result['image']) || empty($affiliate_url)) return new WP_Error('missing_product_data', 'Título, foto e link de afiliado são obrigatórios.');
        $affiliate_url = esc_url_raw(trim($affiliate_url));
        $parts = wp_parse_url($affiliate_url);
        if (!$affiliate_url || empty($parts['scheme']) || strtolower($parts['scheme']) !== 'https' || empty($parts['host']) || !self::allowed_host($parts['host'])) return new WP_Error('invalid_affiliate_url', 'O link precisa ser HTTPS do Mercado Livre.');

        $normalized_url = self::normalize_affiliate_url($affiliate_url);
        if (!$normalized_url) return new WP_Error('invalid_affiliate_url', 'Não foi possível normalizar o link afiliado.');

        // add_option é atômico no WordPress e evita duas submissões simultâneas
        // do mesmo link criarem dois rascunhos antes da consulta de duplicidade.
        $lock_key = 'modavo_ml_pap_lock_' . md5($normalized_url);
        if (get_option($lock_key, false) !== false) {
            $lock_started = (int) get_option($lock_key);
            if ($lock_started > 0 && (time() - $lock_started) > 300) {
                delete_option($lock_key); // recupera lock abandonado há mais de cinco minutos
            }
        }
        if (!add_option($lock_key, time(), '', 'no')) {
            return new WP_Error('duplicate_check_busy', 'Este link está sendo processado em outra solicitação. Aguarde e tente novamente.');
        }

        try {
            $duplicate_id = self::find_duplicate_product($affiliate_url);
            if ($duplicate_id) {
                return new WP_Error('duplicate_product', 'Este link já aparece no produto PAP ID ' . $duplicate_id . ' (incluindo registros na lixeira). Nenhum duplicado foi criado.');
            }

            require_once ABSPATH . 'wp-admin/includes/media.php';
            require_once ABSPATH . 'wp-admin/includes/file.php';
            require_once ABSPATH . 'wp-admin/includes/image.php';
            $image_id = media_sideload_image($result['image'], 0, $result['title'], 'id');
            if (is_wp_error($image_id) || !$image_id) return new WP_Error('image_import_failed', 'A foto não pôde ser importada. O produto não foi criado.');

            $content = '<!-- MODAVO_AFILIADO: ' . esc_url($affiliate_url) . ' -->' . "\n";
            if (!empty($result['description'])) $content .= '<!-- wp:paragraph --><p>' . esc_html($result['description']) . '</p><!-- /wp:paragraph -->' . "\n";
            if (!empty($result['price'])) $content .= '<!-- wp:paragraph --><p><strong>Preço observado:</strong> ' . esc_html($result['price']) . ' ' . esc_html($result['currency']) . ' (confirmar no anúncio antes de publicar).</p><!-- /wp:paragraph -->' . "\n";
            $content .= '<!-- wp:paragraph --><p><a href="' . esc_url($affiliate_url) . '" target="_blank" rel="nofollow sponsored noopener">Ver oferta no Mercado Livre</a></p><!-- /wp:paragraph -->';
            $post_id = wp_insert_post(array('post_type'=>'papafpro_product','post_status'=>'draft','post_title'=>sanitize_text_field($result['title']),'post_content'=>$content,'post_excerpt'=>sanitize_textarea_field($result['description'])), true);
            if (is_wp_error($post_id)) { wp_delete_attachment($image_id, true); return $post_id; }
            set_post_thumbnail($post_id, $image_id);
            update_post_meta($post_id, '_modavo_affiliate_url', $affiliate_url);
            update_post_meta($post_id, '_modavo_final_url', esc_url_raw($result['final_url']));
            update_post_meta($post_id, '_modavo_source', 'mercadolivre');
            return (int)$post_id;
        } finally {
            delete_option($lock_key);
        }
    }


    public static function render() {
        if (!current_user_can('manage_options')) return;
        echo '<div class="wrap"><h1>MODAVO — Resolver link Mercado Livre</h1>';
        echo '<p>Resolva o link, confira título e foto e salve no PAP como rascunho. Nada é publicado automaticamente.</p>';
        if (isset($_POST['modavo_save_draft']) && check_admin_referer(self::PAGE)) {
            $result = self::resolve(wp_unslash($_POST['modavo_url']));
            if (is_wp_error($result)) echo '<div class="notice notice-error"><p>' . esc_html($result->get_error_message()) . '</p></div>';
            else {
                $post_id = self::save_draft($result, wp_unslash($_POST['modavo_url']));
                if (is_wp_error($post_id)) echo '<div class="notice notice-error"><p>' . esc_html($post_id->get_error_message()) . '</p></div>';
                else echo '<div class="notice notice-success"><p>Rascunho criado no PAP. ID: ' . (int)$post_id . '. Revise antes de publicar.</p></div>';
            }
        }
        if (isset($_POST['modavo_preview']) && check_admin_referer(self::PAGE)) {
            $url = wp_unslash($_POST['modavo_url']); $result = self::resolve($url);
            if (is_wp_error($result)) echo '<div class="notice notice-error"><p>' . esc_html($result->get_error_message()) . '</p></div>';
            else {
                echo '<div class="notice notice-success"><p>Link resolvido. Confira os dados antes de salvar.</p></div><table class="widefat striped" style="max-width:900px"><tbody>';
                foreach ($result as $key=>$value) { echo '<tr><th style="width:180px">' . esc_html($key) . '</th><td>'; if ($key==='image' && $value) echo '<img src="' . esc_url($value) . '" style="max-width:180px;height:auto" /><br>'; echo esc_html((string)$value) . '</td></tr>'; }
                echo '</tbody></table>';
                if (!empty($result['title']) && !empty($result['image'])) {
                    echo '<form method="post" style="margin-top:16px">'; wp_nonce_field(self::PAGE);
                    echo '<input type="hidden" name="modavo_url" value="' . esc_attr($url) . '">';
                    submit_button('Salvar como rascunho no PAP','primary','modavo_save_draft',false); echo '</form>';
                } else echo '<div class="notice notice-warning"><p>Sem título ou foto utilizável: cadastro bloqueado.</p></div>';
            }
        }
        echo '<form method="post" style="margin-top:20px">'; wp_nonce_field(self::PAGE);
        echo '<p><label for="modavo_url"><strong>Link de afiliado Mercado Livre</strong></label><br><input type="url" id="modavo_url" name="modavo_url" class="regular-text" style="width:min(600px,100%)" placeholder="https://meli.la/..." required></p>';
        submit_button('Resolver e visualizar dados','secondary','modavo_preview'); echo '</form>';
        echo '<hr><h2>Diagnóstico PAP</h2>';
        if (get_post_type_object('papafpro_product')) echo '<p>Tipo papafpro_product disponível. Os novos produtos ficam em rascunho, com imagem destacada e link afiliado no conteúdo.</p>';
        else echo '<p>O tipo papafpro_product não está registrado nesta requisição.</p>';
        echo '</div>';
    }

}
MODAVO_ML_PAP_Resolver::init();
