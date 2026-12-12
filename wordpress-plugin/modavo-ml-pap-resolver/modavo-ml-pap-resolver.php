<?php
/**
 * Plugin Name: MODAVO — Resolvedor Mercado Livre para PAP
 * Description: Resolve links meli.la no WordPress e apresenta uma prévia verificável para a operação PAP Afiliados Pro. Não cria produtos automaticamente.
 * Version: 0.1.0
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

    public static function render() {
        if (!current_user_can('manage_options')) return;
        echo '<div class="wrap"><h1>MODAVO — Resolver link Mercado Livre</h1>';
        echo '<p>Resolve links curtos meli.la e extrai os dados públicos disponíveis. Esta versão é somente de diagnóstico: não cria nem publica produtos até confirmarmos os campos próprios do PAP.</p>';
        if (isset($_POST['modavo_url']) && check_admin_referer(self::PAGE)) {
            $result = self::resolve(wp_unslash($_POST['modavo_url']));
            if (is_wp_error($result)) {
                echo '<div class="notice notice-error"><p>' . esc_html($result->get_error_message()) . '</p></div>';
            } else {
                echo '<div class="notice notice-success"><p>Link resolvido. Confira os dados abaixo.</p></div>';
                echo '<table class="widefat striped" style="max-width:900px"><tbody>';
                foreach ($result as $key => $value) {
                    echo '<tr><th style="width:180px">' . esc_html($key) . '</th><td>';
                    if ($key === 'image' && $value) echo '<img src="' . esc_url($value) . '" style="max-width:180px;height:auto" /><br>';
                    echo esc_html((string) $value) . '</td></tr>';
                }
                echo '</tbody></table>';
            }
        }
        echo '<form method="post" style="margin-top:20px">';
        wp_nonce_field(self::PAGE);
        echo '<p><label for="modavo_url"><strong>Link de afiliado Mercado Livre</strong></label><br>';
        echo '<input type="url" id="modavo_url" name="modavo_url" class="regular-text" style="width: min(600px, 100%)" placeholder="https://meli.la/..." required></p>';
        submit_button('Resolver e visualizar dados');
        echo '</form>';
        echo '<hr><h2>Diagnóstico do tipo PAP</h2>';
        $type = get_post_type_object('papafpro_product');
        if ($type) {
            echo '<p>Post type <code>papafpro_product</code> registrado. Suportes: ' . esc_html(implode(', ', get_all_post_type_supports('papafpro_product') ? array_keys(get_all_post_type_supports('papafpro_product')) : array())) . '.</p>';
            $meta = get_registered_meta_keys('post', 'papafpro_product');
            echo '<p>Metadados registrados via WordPress: ' . esc_html($meta ? implode(', ', array_keys($meta)) : 'nenhum exposto pela API de metadados') . '.</p>';
        } else {
            echo '<p>O post type papafpro_product não está registrado nesta requisição.</p>';
        }
        echo '</div>';
    }
}
MODAVO_ML_PAP_Resolver::init();
