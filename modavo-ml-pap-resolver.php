<?php
/**
 * Plugin Name: MODAVO — Resolvedor Mercado Livre para PAP
 * Description: Confere e corrige em lotes os produtos PAP existentes usando os links Mercado Livre, mantendo-os como rascunho.
 * Version: 0.3.1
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
        $price = '';
        if (preg_match('/"price"\\s*:\\s*"?(\\d+(?:\\.\\d{1,2})?)/i', $html, $m)) $price = $m[1];
        if (!$title && preg_match('/<title[^>]*>(.*?)<\\/title>/is', $html, $m)) $title = trim(html_entity_decode(wp_strip_all_tags($m[1]), ENT_QUOTES, 'UTF-8'));
        if ($image && !wp_http_validate_url($image)) $image = '';
        return array('final_url'=>esc_url_raw($current), 'title'=>sanitize_text_field($title), 'image'=>esc_url_raw($image),
            'description'=>sanitize_textarea_field($description), 'price'=>$price, 'currency'=>'BRL',
            'http_code'=>(int)wp_remote_retrieve_response_code($response));
    }
    private static function strings_from_value($value, &$out) {
        if (is_string($value)) $out[] = $value;
        elseif (is_array($value)) foreach ($value as $v) self::strings_from_value($v, $out);
    }
    private static function find_affiliate_url($post_id) {
        $values = array();
        $post = get_post($post_id);
        if ($post) $values[] = $post->post_content;
        self::strings_from_value(get_post_meta($post_id), $values);
        foreach ($values as $value) {
            if (preg_match_all('~https://(?:meli\\.la|(?:www\\.)?mercadolivre\\.com(?:\\.br)?)/[^\\s"<>]+~i', $value, $matches)) {
                foreach ($matches[0] as $url) {
                    $url = esc_url_raw(rtrim($url, '.,;)]}'));
                    if ($url) return $url;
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
        update_post_meta($post_id, '_modavo_affiliate_url', $affiliate_url);
        update_post_meta($post_id, '_modavo_final_url', $data['final_url']);
        update_post_meta($post_id, '_modavo_source', 'mercadolivre');
        update_post_meta($post_id, '_modavo_checked_at', current_time('mysql'));
        update_post_meta($post_id, '_modavo_resolved_title', $data['title']);
        if (!empty($data['price'])) update_post_meta($post_id, '_modavo_observed_price', $data['price']);
        return true;
    }
    private static function process_batch($after_id) {
        // Use an ID cursor so editing records cannot shift the next batch.
        $ids = get_posts(array('post_type'=>'papafpro_product','post_status'=>'draft',
            'numberposts'=>-1,'orderby'=>'ID','order'=>'ASC','fields'=>'ids','exclude'=>array(),
            'suppress_filters'=>false, 'meta_query'=>array()));
        $ids = array_values(array_filter($ids, function($id) use ($after_id) { return (int)$id > (int)$after_id; }));
        sort($ids, SORT_NUMERIC); $ids = array_slice($ids, 0, self::BATCH);
        $report = array(); $last = (int)$after_id;
        foreach ($ids as $id) {
            $last = (int)$id;
            $url = self::find_affiliate_url($id);
            if (!$url) { $report[] = 'PAP #'.$id.': ignorado — nenhum link Mercado Livre encontrado.'; continue; }
            $data = self::resolve($url);
            if (is_wp_error($data)) { $report[] = 'PAP #'.$id.': falha ao consultar — '.$data->get_error_message(); continue; }
            $saved = self::update_existing($id, $url, $data);
            if (is_wp_error($saved)) $report[] = 'PAP #'.$id.': ignorado — '.$saved->get_error_message();
            else $report[] = 'PAP #'.$id.': atualizado em rascunho — '.$data['title'];
        }
        return array('report'=>$report, 'last_id'=>$last, 'count'=>count($ids), 'done'=>count($ids)<self::BATCH);
    }
    public static function render() {
        if (!current_user_can('manage_options')) return;
        echo '<div class="wrap"><h1>MODAVO — Revisão de produtos PAP pelo Mercado Livre</h1>';
        echo '<p>Audita somente rascunhos PAP em lotes de 10. Preserva título SEO, descrição, conteúdo, link afiliado e imagem existentes. Não publica, não exclui e não altera produtos já publicados.</p>';
        if (isset($_POST['modavo_run_batch']) && check_admin_referer(self::PAGE)) {
            $after = isset($_POST['after_id']) ? max(0, (int)$_POST['after_id']) : 0;
            $result = self::process_batch($after);
            echo '<div class="notice notice-info"><p>Lote processado: '.$result['count'].' registro(s). Último ID verificado: '.$result['last_id'].'.</p></div><ul>';
            foreach ($result['report'] as $line) echo '<li>'.esc_html($line).'</li>';
            echo '</ul>';
            if (!$result['done']) {
                echo '<form method="post">'; wp_nonce_field(self::PAGE);
                echo '<input type="hidden" name="after_id" value="'.(int)$result['last_id'].'">';
                submit_button('Processar próximo lote de 10','primary','modavo_run_batch',false); echo '</form>';
            } else echo '<p><strong>Fim dos registros encontrados nesta consulta.</strong></p>';
        } else {
            echo '<form method="post">'; wp_nonce_field(self::PAGE);
            echo '<input type="hidden" name="after_id" value="0">';
            submit_button('Iniciar correção — primeiro lote de 10','primary','modavo_run_batch'); echo '</form>';
        }
        echo '<p><em>Comissão, avaliação e vendas não são inventadas nem alteradas por este resolvedor; só serão preenchidas quando houver fonte autenticada e verificável.</em></p></div>';
    }
}
MODAVO_ML_PAP_Resolver::init();
