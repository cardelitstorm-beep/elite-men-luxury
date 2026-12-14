<?php
/**
 * Plugin Name: MODAVO — Auditor de Integridade PAP
 * Description: Audita links afiliados e dados de anúncios em lotes, com persistência verificável e sem alterar/publicar produtos.
 * Version: 0.4.0
 * Author: MODAVO
 */
if (!defined('ABSPATH')) { exit; }

final class MODAVO_ML_PAP_Resolver {
    const PAGE = 'modavo-ml-pap-resolver';
    const BATCH = 5;
    const CURSOR_OPTION = 'modavo_pap_audit_cursor_v04';
    const META_KEYS = array(
        '_modavo_affiliate_url', '_modavo_final_url', '_modavo_source',
        '_modavo_checked_at', '_modavo_resolved_title', '_modavo_observed_price',
        '_modavo_audit_status', '_modavo_audit_score', '_modavo_audit_message',
        '_modavo_audit_http_code', '_modavo_audit_currency'
    );

    public static function init() {
        add_action('admin_menu', array(__CLASS__, 'menu'));
        add_action('init', array(__CLASS__, 'register_meta'));
    }
    public static function register_meta() {
        foreach (self::META_KEYS as $key) {
            register_post_meta('papafpro_product', $key, array(
                'type' => 'string', 'single' => true, 'show_in_rest' => true,
                'auth_callback' => function() { return current_user_can('edit_posts'); }
            ));
        }
    }
    public static function menu() {
        add_management_page('MODAVO — Auditoria PAP', 'MODAVO — Auditoria PAP', 'manage_options', self::PAGE, array(__CLASS__, 'render'));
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
        if (empty($parts['scheme']) || strtolower($parts['scheme']) !== 'https' || empty($parts['host']) || !self::allowed_host($parts['host'])) {
            return new WP_Error('blocked_host', 'Somente links HTTPS do Mercado Livre/meli.la são aceitos.');
        }
        $current = $url; $response = null; $resolved = false;
        for ($i=0; $i<8; $i++) {
            $p = wp_parse_url($current);
            if (empty($p['host']) || !self::allowed_host($p['host'])) return new WP_Error('redirect_host', 'Redirecionamento para domínio não permitido.');
            $response = wp_safe_remote_get($current, array(
                'timeout'=>20, 'redirection'=>0, 'limit_response_size'=>3000000,
                'headers'=>array('User-Agent'=>'Mozilla/5.0 (compatible; MODAVOProductAudit/0.4)')
            ));
            if (is_wp_error($response)) return $response;
            $code = (int)wp_remote_retrieve_response_code($response);
            $location = wp_remote_retrieve_header($response, 'location');
            if ($code>=300 && $code<400 && $location) {
                $next = (string)WP_Http::make_absolute_url($location, $current);
                $np = wp_parse_url($next);
                if (empty($np['scheme']) || strtolower($np['scheme']) !== 'https' || empty($np['host']) || !self::allowed_host($np['host'])) {
                    return new WP_Error('redirect_host', 'Destino do redirecionamento não autorizado.');
                }
                $current = $next; continue;
            }
            if ($code<200 || $code>=300) return new WP_Error('http_status', 'Mercado Livre respondeu HTTP '.$code.'.');
            $resolved = true; break;
        }
        if (!$resolved || !$response) return new WP_Error('redirect_limit', 'Limite de redirecionamentos excedido.');
        $final = wp_parse_url($current);
        if (empty($final['host']) || !self::allowed_host($final['host']) || strtolower($final['host']) === 'meli.la') {
            return new WP_Error('final_destination', 'Não foi possível confirmar destino final no Mercado Livre.');
        }
        $html = (string)wp_remote_retrieve_body($response);
        if (!$html) return new WP_Error('empty_page', 'Anúncio sem conteúdo legível.');
        $meta = function($property, $attribute) use ($html) {
            $a = preg_quote($attribute, '~');
            if (!preg_match_all('~<meta\\b[^>]*>~i', $html, $tags)) return '';
            foreach ($tags[0] as $tag) {
                if (!preg_match("~\\b".$a."\\s*=\\s*([\"'])(.*?)\\1~i", $tag, $attribute_match)) continue;
                $found = html_entity_decode($attribute_match[2], ENT_QUOTES, 'UTF-8');
                if (strcasecmp($found, $property) !== 0) continue;
                if (preg_match("~\\bcontent\\s*=\\s*([\"'])(.*?)\\1~i", $tag, $content_match)) {
                    return html_entity_decode($content_match[2], ENT_QUOTES, 'UTF-8');
                }
            }
            return '';
        };
        $title = $meta('og:title','property');
        $image = $meta('og:image','property');
        $description = $meta('description','name');
        $price = '';
        $price_patterns = array(
            '/<meta[^>]+(?:property|name)=["\\x27]product:price:amount["\\x27][^>]+content=["\\x27]([0-9]+(?:[.,][0-9]{1,2})?)/i',
            '/"price"\\s*:\\s*"?(\\d+(?:[.,]\\d{1,2})?)/i',
            '/"amount"\\s*:\\s*"?(\\d+(?:[.,]\\d{1,2})?)/i',
            '/itemprop=["\\x27]price["\\x27][^>]+content=["\\x27]([0-9]+(?:[.,][0-9]{1,2})?)/i'
        );
        foreach ($price_patterns as $pattern) {
            if (preg_match($pattern, $html, $m)) { $price = str_replace(',', '.', $m[1]); break; }
        }
        if (!$title && preg_match('/<title[^>]*>(.*?)<\\/title>/is', $html, $m)) {
            $title = trim(html_entity_decode(wp_strip_all_tags($m[1]), ENT_QUOTES, 'UTF-8'));
        }
        if ($image && !wp_http_validate_url($image)) $image = '';
        return array(
            'final_url'=>esc_url_raw($current), 'title'=>sanitize_text_field($title),
            'image'=>esc_url_raw($image), 'description'=>sanitize_textarea_field($description),
            'price'=>$price, 'currency'=>'BRL', 'http_code'=>(string)(int)wp_remote_retrieve_response_code($response)
        );
    }
    private static function strings_from_value($value, &$out) {
        if (is_string($value)) $out[] = $value;
        elseif (is_array($value)) foreach ($value as $v) self::strings_from_value($v, $out);
    }
    private static function find_affiliate_url($post_id) {
        $values = array(); $post = get_post($post_id);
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
    private static function normalize($text) {
        $text = remove_accents(strtolower(wp_strip_all_tags((string)$text)));
        $text = preg_replace('/[^a-z0-9 ]+/', ' ', $text);
        $words = preg_split('/\\s+/', trim($text));
        $stop = array('masculino','masculina','com','de','da','do','e','para','no','na','em','um','uma','mercado','livre','produto','oficial');
        $words = array_values(array_unique(array_filter($words, function($w) use ($stop) { return strlen($w)>1 && !in_array($w,$stop,true); })));
        return $words;
    }
    private static function compare_titles($registered, $observed) {
        $a = self::normalize($registered); $b = self::normalize($observed);
        if (!$a || !$b) return 0;
        $intersection = array_intersect($a, $b);
        $denominator = max(1, min(count($a), count($b)));
        return (int)round((count($intersection) / $denominator) * 100);
    }
    private static function save_and_verify($post_id, $key, $value) {
        $value = (string)$value;
        update_post_meta($post_id, $key, $value);
        return (string)get_post_meta($post_id, $key, true) === $value;
    }
    private static function update_existing($post_id, $affiliate_url, $data) {
        $post = get_post($post_id);
        if (!$post || $post->post_type !== 'papafpro_product' || $post->post_status !== 'draft') {
            return new WP_Error('unsafe_status', 'Somente rascunhos PAP podem ser auditados; registro preservado.');
        }
        if (empty($data['title']) || empty($data['final_url'])) return new WP_Error('missing_fields', 'Anúncio sem título ou URL final; registro preservado.');
        $score = self::compare_titles($post->post_title, $data['title']);
        $status = $score >= 55 ? 'candidate_match' : 'mismatch';
        $message = $score >= 55
            ? 'Compatibilidade textual candidata; confirmar características e imagem antes de aprovar.'
            : 'Divergência textual; revisão manual obrigatória.';
        $values = array(
            '_modavo_affiliate_url'=>$affiliate_url,
            '_modavo_final_url'=>$data['final_url'],
            '_modavo_source'=>'mercadolivre',
            '_modavo_checked_at'=>current_time('mysql'),
            '_modavo_resolved_title'=>$data['title'],
            '_modavo_audit_score'=>(string)$score,
            '_modavo_audit_message'=>$message,
            '_modavo_audit_http_code'=>(string)$data['http_code'],
            '_modavo_audit_currency'=>$data['currency'],
            // Completion marker is deliberately last: partial writes must remain retryable.
            '_modavo_audit_status'=>$status
        );
        // A missing price is not evidence that the prior observed value is invalid; never erase it.
        if ($data['price'] !== '') $values['_modavo_observed_price'] = $data['price'];
        foreach ($values as $key=>$value) {
            if (!self::save_and_verify($post_id, $key, $value)) return new WP_Error('meta_verify_failed', 'Falha ao confirmar gravação do campo '.$key.'.');
        }
        return array('status'=>$status, 'score'=>$score, 'message'=>$message, 'price'=>$data['price']);
    }
    private static function process_batch($after_id) {
        $all_ids = get_posts(array('post_type'=>'papafpro_product','post_status'=>'draft','numberposts'=>-1,
            'orderby'=>'ID','order'=>'ASC','fields'=>'ids','suppress_filters'=>false));
        sort($all_ids, SORT_NUMERIC);
        // Only completed audits are excluded. Failed or interrupted records remain eligible for retry.
        $completed_count = 0;
        // Produtos já auditado anteriormente (candidate_match/mismatch) ficam fora da fila.
        $pending_ids = array_values(array_filter($all_ids, function($id) use (&$completed_count) {
            $status = get_post_meta($id, '_modavo_audit_status', true);
            if (in_array($status, array('candidate_match','mismatch'), true)) {
                $completed_count++;
                return false;
            }
            return true;
        }));
        $after_id = max(0, (int)$after_id);
        // A sweep is finite: failed records are reported once, not retried forever in the same run.
        // Reset the cursor explicitly to start a new retry sweep.
        $remaining_ids = array_values(array_filter($pending_ids, function($id) use ($after_id) { return (int)$id > $after_id; }));
        $ids = array_slice($remaining_ids, 0, self::BATCH);
        $report = array(); $last = $after_id;
        $counts = array('candidate_match'=>0,'mismatch'=>0,'failed'=>0,'skipped'=>$completed_count);
        foreach ($ids as $id) {
            $last = (int)$id;
            $url = self::find_affiliate_url($id);
            if (!$url) { $counts['failed']++; $report[] = 'PAP #'.$id.': falha — nenhum link Mercado Livre encontrado.'; continue; }
            $data = self::resolve($url);
            if (is_wp_error($data)) { $counts['failed']++; $report[] = 'PAP #'.$id.': falha de redirecionamento/consulta — '.$data->get_error_message(); continue; }
            $saved = self::update_existing($id, $url, $data);
            if (is_wp_error($saved)) { $counts['failed']++; $report[] = 'PAP #'.$id.': falha de persistência — '.$saved->get_error_message(); continue; }
            $counts[$saved['status']]++;
            $price = $saved['price'] !== '' ? 'R$ '.$saved['price'] : 'não identificado';
            $report[] = 'PAP #'.$id.': '.$saved['status'].'; similaridade textual '.$saved['score'].'%; preço '.$price.'. '.$saved['message'];
        }
        update_option(self::CURSOR_OPTION, $last, false);
        return array('report'=>$report,'last_id'=>$last,'count'=>count($ids),'done'=>count($ids)<self::BATCH,'counts'=>$counts);
    }
    public static function render() {
        if (!current_user_can('manage_options')) return;
        $cursor = (int)get_option(self::CURSOR_OPTION, 0);
        $show_next_batch = true;
        echo '<div class="wrap"><h1>MODAVO — Auditoria de integridade PAP</h1>';
        echo '<p>Auditoria somente de rascunhos. Não altera título, descrição, conteúdo, link afiliado, imagem ou status; não publica nem exclui.</p>';
        if (isset($_POST['modavo_reset_cursor']) && check_admin_referer(self::PAGE)) {
            update_option(self::CURSOR_OPTION, 0, false); $cursor = 0;
            echo '<div class="notice notice-warning"><p>Cursor reiniciado. Produtos já auditados serão ignorados para evitar repetição.</p></div>';
        }
        if (isset($_POST['modavo_run_batch']) && check_admin_referer(self::PAGE)) {
            $after = isset($_POST['after_id']) ? max(0, (int)$_POST['after_id']) : $cursor;
            $result = self::process_batch($after);
            echo '<div class="notice notice-info"><p>Lote consultado: '.$result['count'].'; último ID: '.$result['last_id'].'.</p></div><ul>';
            foreach ($result['report'] as $line) echo '<li>'.esc_html($line).'</li>';
            echo '</ul><p><strong>Resumo:</strong> candidatos '.$result['counts']['candidate_match'].'; divergências '.$result['counts']['mismatch'].'; falhas '.$result['counts']['failed'].'; ignorados por já auditados '.$result['counts']['skipped'].'.</p>';
            if ($result['done']) echo '<p><strong>Varredura concluída.</strong> Para tentar novamente apenas os registros ainda pendentes, reinicie o cursor.</p>';
            $show_next_batch = !$result['done'];
            $cursor = $result['last_id'];
        }
        if ($show_next_batch) {
            echo '<form method="post">'; wp_nonce_field(self::PAGE);
            echo '<input type="hidden" name="after_id" value="'.(int)$cursor.'">';
            submit_button('Processar próximo lote de 5','primary','modavo_run_batch',false);
            echo '</form>';
        }
        echo '<form method="post">'; wp_nonce_field(self::PAGE);
        submit_button('Reiniciar cursor (sem apagar auditorias)','secondary','modavo_reset_cursor',false);
        echo '</form>';
        echo '<p><em>Compatibilidade textual é apenas triagem, não prova de identidade. Produtos candidatos e divergentes exigem confirmação de características e imagem. Preço vazio significa que a página não forneceu um valor identificável.</em></p></div>';
    }
}
MODAVO_ML_PAP_Resolver::init();
