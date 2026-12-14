<?php
/**
 * Plugin Name: MODAVO — Resolvedor Mercado Livre para PAP
 * Description: Audita produtos publicados somente leitura e corrige campos de preço em rascunhos PAP usando links do Mercado Livre.
 * Version: 0.4.1
 * Author: MODAVO
 */
if (!defined('ABSPATH')) { exit; }

final class MODAVO_ML_PAP_Resolver {
    const PAGE = 'modavo-ml-pap-resolver';
    const BATCH = 10;

    public static function init() { add_action('admin_menu', array(__CLASS__, 'menu')); }
    public static function menu() {
        add_management_page('MODAVO — Revisão PAP Mercado Livre', 'MODAVO — Revisão PAP', 'manage_options', self::PAGE, array(__CLASS__, 'render'));
    }
    private static function allowed_host($host) {
        $host = strtolower((string)$host);
        return $host === 'meli.la' || $host === 'mercadolivre.com' || $host === 'www.mercadolivre.com' ||
            $host === 'mercadolivre.com.br' || $host === 'www.mercadolivre.com.br' ||
            (bool)preg_match('/(^|\\.)mercadolivre\\.com(\\.br)?$/', $host);
    }
    private static function resolve($url) {
        $url = esc_url_raw(trim($url));
        if (!$url || !wp_http_validate_url($url)) return new WP_Error('invalid_url', 'Link inválido.');
        $parts = wp_parse_url($url);
        if (empty($parts['scheme']) || strtolower($parts['scheme']) !== 'https' || empty($parts['host']) || !self::allowed_host($parts['host'])) return new WP_Error('blocked_host', 'Somente links HTTPS do Mercado Livre/meli.la são aceitos.');
        $current = $url; $response = null;
        for ($i=0; $i<8; $i++) {
            $p = wp_parse_url($current);
            if (empty($p['host']) || !self::allowed_host($p['host'])) return new WP_Error('redirect_host', 'Redirecionamento para domínio não permitido.');
            $response = wp_safe_remote_get($current, array(
                'timeout'=>25, 'redirection'=>0, 'limit_response_size'=>3000000,
                'headers'=>array('User-Agent'=>'Mozilla/5.0 (compatible; MODAVOProductResolver/0.3)')
            ));
            if (is_wp_error($response)) return $response;
            $code = (int)wp_remote_retrieve_response_code($response);
            $location = wp_remote_retrieve_header($response, 'location');
            if ($code>=300 && $code<400 && $location) { $current = (string)WP_Http::make_absolute_url($location, $current); continue; }
            if ($code<200 || $code>=300) return new WP_Error('http_status', 'Mercado Livre respondeu HTTP '.$code.'.');
            break;
        }
        if (!$response || (int)wp_remote_retrieve_response_code($response)>=300) return new WP_Error('redirect_limit', 'Limite de redirecionamentos excedido.');
        $html = (string)wp_remote_retrieve_body($response);
        if (!$html) return new WP_Error('empty_page', 'Anúncio sem conteúdo legível.');
        $meta = function($property, $attribute) use ($html) {
            $p = preg_quote($property, '/'); $a = preg_quote($attribute, '/');
            if (preg_match('/<meta[^>]+'.$a.'=["\']'.$p.'["\'][^>]+content=["\']([^"\']*)/i', $html, $m) ||
                preg_match('/<meta[^>]+content=["\']([^"\']*)["\'][^>]+'.$a.'=["\']'.$p.'["\']/i', $html, $m)) return html_entity_decode($m[1], ENT_QUOTES, 'UTF-8');
            return '';
        };
        $title = $meta('og:title','property');
        $image = $meta('og:image','property');
        $description = $meta('description','name');
        $price = self::extract_price($html);
        if (!$title && preg_match('/<title[^>]*>(.*?)<\\/title>/is', $html, $m)) $title = trim(html_entity_decode(wp_strip_all_tags($m[1]), ENT_QUOTES, 'UTF-8'));
        if ($image && !wp_http_validate_url($image)) $image = '';
        return array('final_url'=>esc_url_raw($current), 'title'=>sanitize_text_field($title), 'image'=>esc_url_raw($image),
            'description'=>sanitize_textarea_field($description), 'price'=>$price, 'currency'=>'BRL',
            'http_code'=>(int)wp_remote_retrieve_response_code($response));
    }
    private static function normalize_price($raw) {
        $value = html_entity_decode(wp_strip_all_tags((string)$raw), ENT_QUOTES, 'UTF-8');
        $value = str_replace(array("\xc2\xa0", "\xe2\x80\xaf"), ' ', $value);
        $value = preg_replace('/\s+/u', '', trim($value));
        $value = preg_replace('/^(?:R\$|BRL)/i', '', $value);
        $value = preg_replace('/[^0-9,.\-]/', '', $value);
        if ($value === '' || strpos($value, '-') !== false) return '';

        $comma = strrpos($value, ',');
        $dot = strrpos($value, '.');
        if ($comma !== false && $dot !== false) {
            if ($comma > $dot) {
                $value = str_replace('.', '', $value);
                $value = str_replace(',', '.', $value);
            } else {
                $value = str_replace(',', '', $value);
            }
        } elseif ($comma !== false) {
            $value = str_replace(',', '.', $value);
        } elseif ($dot !== false && preg_match('/\.\d{3}$/', $value)) {
            $value = str_replace('.', '', $value);
        }

        if (!preg_match('/^\d+(?:\.\d{1,2})?$/', $value)) return '';
        $number = (float)$value;
        return $number > 0 ? number_format($number, 2, '.', '') : '';
    }
    private static function extract_price($html) {
        // Prefer structured product data, where decimal separators are unambiguous.
        if (preg_match('/"price"\s*:\s*"?([0-9]+(?:[.,][0-9]{1,2})?)"?/i', $html, $m)) {
            $price = self::normalize_price($m[1]);
            if ($price !== '') return $price;
        }

        // Product price metadata is also preferred over visible promotional/installment text.
        if (preg_match_all('/<meta\b[^>]*(?:itemprop|property)=["\'](?:price|product:price:amount)["\'][^>]*>/i', $html, $tags)) {
            foreach ($tags[0] as $tag) {
                if (preg_match('/content=["\']([^"\']+)["\']/i', $tag, $m)) {
                    $price = self::normalize_price($m[1]);
                    if ($price !== '') return $price;
                }
            }
        }

        // Fallback for Brazilian visible prices such as R$ 183,90 or R$ 1.234,56.
        $visible = html_entity_decode(wp_strip_all_tags($html), ENT_QUOTES, 'UTF-8');
        if (preg_match_all('/R\\s*\\$\\s*([0-9]+(?:[.,][0-9]{3})*(?:[.,][0-9]{1,2})?)', $visible, $matches, PREG_OFFSET_CAPTURE)) {
            foreach ($matches[0] as $index => $whole_match) {
                $prefix = substr($visible, max(0, $whole_match[1] - 40), min(40, $whole_match[1]));
                // Never mistake an installment amount for the full product price.
                if (preg_match('/(?:\d+\s*x\s*de|parcelas?\s+de|por\s+parcela)\s*$/iu', $prefix)) continue;
                $price = self::normalize_price($matches[1][$index][0]);
                if ($price !== '') return $price;
            }
        }
        return '';
    }
    private static function strings_from_value($value, &$out) {
        if (is_string($value)) $out[] = $value;
        elseif (is_array($value)) foreach ($value as $v) self::strings_from_value($v, $out);
    }
    private static function find_affiliate_url($post_id) {
        // The PAP native affiliate-link field is the source of truth. Do not let
        // unrelated URLs in the description or other metadata take precedence.
        $native_url = trim((string)get_post_meta($post_id, 'papafpro_affiliate_link', true));
        if ($native_url !== '' && wp_http_validate_url($native_url)) {
            $native_parts = wp_parse_url($native_url);
            if (!empty($native_parts['scheme']) && strtolower($native_parts['scheme']) === 'https' &&
                !empty($native_parts['host']) && self::allowed_host($native_parts['host'])) {
                return esc_url_raw($native_url);
            }
        }

        // Legacy fallback only when the PAP native field is empty or invalid.
        $values = array();
        $post = get_post($post_id);
        if ($post) $values[] = $post->post_content;
        self::strings_from_value(get_post_meta($post_id), $values);
        foreach ($values as $value) {
            if (preg_match_all('~https://(?:[a-z0-9-]+\\.)*(?:meli\\.la|mercadolivre\\.com(?:\\.br)?)/[^\\s"<>]+~i', $value, $matches)) {
                foreach ($matches[0] as $url) {
                    $url = esc_url_raw(rtrim($url, '.,;)]}'));
                    $parts = wp_parse_url($url);
                    if (!$url || empty($parts['host']) || !self::allowed_host($parts['host']) || !wp_http_validate_url($url)) {
                        continue;
                    }
                    return $url;
                }
            }
        }
        return '';
    }
    private static function update_existing($post_id, $affiliate_url, $data) {
        $post = get_post($post_id);
        if (!$post || $post->post_type !== 'papafpro_product' || $post->post_status !== 'draft') {
            return new WP_Error('unsafe_status', 'Somente rascunhos PAP podem ser processados; registro preservado.');
        }
        if (empty($data['title']) || empty($data['final_url'])) {
            return new WP_Error('missing_fields', 'Anúncio sem título ou URL final; cadastro preservado.');
        }
        // Auditoria somente: preserva título SEO, descrição, conteúdo, link afiliado e imagem já cadastrados.
        // Preserva título SEO, descrição, conteúdo, link afiliado e imagem existentes.
        update_post_meta($post_id, '_modavo_affiliate_url', $affiliate_url);
        update_post_meta($post_id, '_modavo_final_url', $data['final_url']);
        update_post_meta($post_id, '_modavo_source', 'mercadolivre');
        update_post_meta($post_id, '_modavo_checked_at', current_time('mysql'));
        update_post_meta($post_id, '_modavo_resolved_title', $data['title']);
        // O teste controlado confirmou que este campo nativo do PAP aceita gravação e releitura via REST.
        // Só atualiza rascunhos e somente quando o anúncio fornece um preço numérico positivo.
        if (isset($data['price']) && is_numeric($data['price']) && (float)$data['price'] > 0) {
            $native_price = number_format((float)$data['price'], 2, '.', '');
            update_post_meta($post_id, 'papafpro_affiliate_price', $native_price);
            update_post_meta($post_id, '_modavo_observed_price', $native_price);
        }
        return true;
    }
    private static function audit_published() {
        $ids = get_posts(array(
            'post_type'=>'papafpro_product', 'post_status'=>'publish',
            'numberposts'=>-1, 'orderby'=>'ID', 'order'=>'ASC', 'fields'=>'ids',
            'suppress_filters'=>false
        ));
        $summary = array(
            'total'=>count($ids), 'price_missing'=>0, 'price_text_only'=>0,
            'link_missing'=>0, 'image_missing'=>0, 'approval_false'=>0,
            'rating_missing'=>0, 'commercial_meta_missing'=>0
        );
        $rows = array();
        foreach ($ids as $id) {
            $post = get_post($id);
            if (!$post) continue;
            $price = get_post_meta($id, 'papafpro_affiliate_price', true);
            $link = get_post_meta($id, 'papafpro_affiliate_link', true);
            $rating = get_post_meta($id, 'papafpro_rating', true);
            $approved = get_post_meta($id, '_modavo_publicacao_aprovada', true);
            $image = get_post_thumbnail_id($id);
            if (!$image) $image = get_post_meta($id, 'papafpro_image_url', true);
            $all_meta = get_post_meta($id);
            $commercial_keys = array();
            foreach (array_keys($all_meta) as $key) {
                if (preg_match('/commission|comiss[aã]o|seller|vendedor/i', (string)$key)) $commercial_keys[] = (string)$key;
            }
            $has_text_price = (bool)preg_match('/R\\$\\s*[0-9][0-9.,]*/u', $post->post_content . ' ' . $post->post_excerpt);
            $price_ok = $price !== '' && is_numeric($price) && (float)$price > 0;
            $link_ok = is_string($link) && $link !== '';
            $image_ok = !empty($image);
            $approved_ok = in_array($approved, array(true, 1, '1', 'true', 'yes'), true);
            $rating_ok = is_numeric($rating) && (float)$rating > 0;
            $issues = array();
            if (!$price_ok) { $summary['price_missing']++; $issues[] = $has_text_price ? 'preço nativo ausente; preço aparece no texto' : 'preço nativo ausente'; }
            if (!$price_ok && $has_text_price) $summary['price_text_only']++;
            if (!$link_ok) { $summary['link_missing']++; $issues[] = 'link PAP ausente'; }
            if (!$image_ok) { $summary['image_missing']++; $issues[] = 'imagem ausente'; }
            if (!$approved_ok) { $summary['approval_false']++; $issues[] = 'sem aprovação interna'; }
            if (!$rating_ok) { $summary['rating_missing']++; $issues[] = 'avaliação PAP ausente/zero'; }
            if (!$commercial_keys) { $summary['commercial_meta_missing']++; $issues[] = 'nenhuma chave de comissão/vendedor identificada'; }
            $rows[] = array(
                'id'=>(int)$id, 'title'=>$post->post_title,
                'price_ok'=>$price_ok, 'link_ok'=>$link_ok, 'image_ok'=>$image_ok,
                'approved_ok'=>$approved_ok, 'rating_ok'=>$rating_ok,
                'commercial_keys'=>$commercial_keys, 'issues'=>$issues
            );
        }
        return array('summary'=>$summary, 'rows'=>$rows);
    }
    private static function process_target($target_id) {
        $target_id = absint($target_id);
        if (!$target_id) return array('message'=>'Informe um ID PAP válido.');
        $post = get_post($target_id);
        if (!$post || $post->post_type !== 'papafpro_product') {
            return array('message'=>'ID não encontrado como produto PAP; nenhum registro alterado.');
        }
        if ($post->post_status !== 'draft') {
            return array('message'=>'Bloqueado: somente um rascunho PAP pode ser processado; nenhum registro alterado.');
        }
        $url = self::find_affiliate_url($target_id);
        if (!$url) return array('message'=>'Nenhum link Mercado Livre válido no campo PAP ou metadados legados; cadastro preservado.');
        $data = self::resolve($url);
        if (is_wp_error($data)) return array('message'=>'Falha ao consultar anúncio; cadastro preservado: '.$data->get_error_message());
        $saved = self::update_existing($target_id, $url, $data);
        if (is_wp_error($saved)) return array('message'=>'Cadastro preservado: '.$saved->get_error_message());
        return array('message'=>'PAP #'.$target_id.' processado como rascunho. Título observado: '.$data['title'].'. Preço extraído: '.(isset($data['price']) && $data['price'] !== '' ? $data['price'] : 'não identificado').'.');
    }
    public static function render() {
        if (!current_user_can('manage_options')) return;
        echo '<div class="wrap"><h1>MODAVO — Revisão de produtos PAP pelo Mercado Livre</h1>';
        echo '<p>A auditoria dos publicados é somente leitura. A correção automática continua restrita a rascunhos PAP; não publica, não exclui e não altera produtos publicados.</p>';

        echo '<h2>Auditoria dos produtos publicados</h2>';
        echo '<form method="post">';
        wp_nonce_field(self::PAGE);
        submit_button('Auditar publicados — somente leitura', 'secondary', 'modavo_audit_published', false);
        echo '</form>';
        if (isset($_POST['modavo_audit_published']) && check_admin_referer(self::PAGE)) {
            $audit = self::audit_published();
            $s = $audit['summary'];
            echo '<div class="notice notice-info"><p><strong>Total:</strong> '.(int)$s['total'].
                ' | <strong>Preço nativo ausente:</strong> '.(int)$s['price_missing'].
                ' | <strong>Preço somente no texto:</strong> '.(int)$s['price_text_only'].
                ' | <strong>Link ausente:</strong> '.(int)$s['link_missing'].
                ' | <strong>Imagem ausente:</strong> '.(int)$s['image_missing'].
                ' | <strong>Sem aprovação:</strong> '.(int)$s['approval_false'].
                ' | <strong>Avaliação zero/ausente:</strong> '.(int)$s['rating_missing'].
                ' | <strong>Sem chave de comissão/vendedor:</strong> '.(int)$s['commercial_meta_missing'].'</p></div><ul>';
            foreach ($audit['rows'] as $row) {
                $detail = $row['issues'] ? implode('; ', $row['issues']) : 'sem pendências nos campos verificados';
                if ($row['commercial_keys']) $detail .= '; chaves comerciais encontradas: '.implode(', ', $row['commercial_keys']);
                echo '<li><strong>PAP #'.(int)$row['id'].' — '.esc_html($row['title']).':</strong> '.esc_html($detail).'</li>';
            }
            echo '</ul><p><em>Comissão e vendedor são apenas sinalizados quando há metadados identificáveis; esta auditoria não inventa nem altera esses valores.</em></p>';
        }

        echo '<h2>Teste controlado de um único rascunho PAP</h2>';
        if (isset($_POST['modavo_run_target']) && check_admin_referer(self::PAGE)) {
            $target_id = isset($_POST['target_id']) ? absint($_POST['target_id']) : 0;
            $result = self::process_target($target_id);
            echo '<div class="notice notice-info"><p>'.esc_html($result['message']).'</p></div>';
        }
        echo '<form method="post">'; wp_nonce_field(self::PAGE);
        echo '<label for="modavo_target_id"><strong>ID do único rascunho PAP autorizado para teste:</strong></label> ';
        echo '<input id="modavo_target_id" name="target_id" type="number" min="1" step="1" required>';
        submit_button('Processar somente este ID','primary','modavo_run_target',false);
        echo '</form>';
        echo '<p><em>Comissão, avaliação e vendas não são inventadas nem alteradas pelo resolvedor. Preço nativo só é atualizado em rascunho quando o anúncio retorna valor numérico positivo.</em></p></div>';
    }
}
MODAVO_ML_PAP_Resolver::init();
