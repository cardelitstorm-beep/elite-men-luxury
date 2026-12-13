<?php
/**
 * Plugin Name: MODAVO — Vitrine Dinâmica PAP
 * Description: Vitrine dinâmica baseada no PAP, com aprovação interna e prévia técnica restrita.
 * Version: 0.2.2
 * Author: MODAVO
 * Requires PHP: 8.0
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

const MODAVO_PAP_SHOWCASE_META = '_modavo_publicacao_aprovada';

/** Keep the approval flag private; expose only an editor-context REST field. */
function modavo_pap_showcase_register_meta() {
    register_post_meta( 'papafpro_product', MODAVO_PAP_SHOWCASE_META, array(
        'type' => 'boolean',
        'single' => true,
        'show_in_rest' => array( 'schema' => array( 'type' => 'boolean', 'context' => array( 'edit' ) ) ),
        'sanitize_callback' => 'rest_sanitize_boolean',
        'auth_callback' => function ( $allowed, $meta_key, $post_id ) {
            return $post_id && current_user_can( 'edit_post', $post_id );
        },
    ) );
}
add_action( 'init', 'modavo_pap_showcase_register_meta', 100 );

/** Authenticated editor-only REST field. The value is never returned to public visitors. */
function modavo_pap_showcase_register_rest_field() {
    register_rest_field( 'papafpro_product', 'modavo_vitrine_liberada', array(
        'get_callback' => function ( $object ) {
            $post_id = absint( $object['id'] ?? 0 );
            if ( ! $post_id || ! current_user_can( 'edit_post', $post_id ) ) { return null; }
            return '1' === (string) get_post_meta( $post_id, MODAVO_PAP_SHOWCASE_META, true );
        },
        'update_callback' => function ( $value, $post ) {
            $post_id = is_object( $post ) ? absint( $post->ID ) : 0;
            if ( ! $post_id || ! current_user_can( 'edit_post', $post_id ) ) { return new WP_Error( 'modavo_forbidden', 'Sem permissão para alterar a liberação da vitrine.', array( 'status' => 403 ) ); }
            if ( rest_sanitize_boolean( $value ) ) {
                update_post_meta( $post_id, MODAVO_PAP_SHOWCASE_META, '1' );
            } else {
                delete_post_meta( $post_id, MODAVO_PAP_SHOWCASE_META );
            }
            return true;
        },
        'schema' => array(
            'description' => 'Liberação interna de exibição. Não representa aprovação comercial.',
            'type' => 'boolean',
            'context' => array( 'edit' ),
        ),
    ) );
}
add_action( 'rest_api_init', 'modavo_pap_showcase_register_rest_field' );

/** Explicit internal gate in the PAP editor; it is not a substitute for commercial review. */
function modavo_pap_showcase_add_metabox() {
    add_meta_box( 'modavo-pap-showcase-approval', 'MODAVO — Liberação da vitrine', 'modavo_pap_showcase_render_metabox', 'papafpro_product', 'side', 'high' );
}
add_action( 'add_meta_boxes_papafpro_product', 'modavo_pap_showcase_add_metabox' );

function modavo_pap_showcase_render_metabox( $post ) {
    wp_nonce_field( 'modavo_pap_showcase_save', 'modavo_pap_showcase_nonce' );
    $approved = get_post_meta( $post->ID, MODAVO_PAP_SHOWCASE_META, true );
    ?>
    <p><label for="modavo_pap_showcase_approved">
        <input type="checkbox" id="modavo_pap_showcase_approved" name="modavo_pap_showcase_approved" value="1" <?php checked( $approved, '1' ); ?> />
        Liberar exibição na vitrine MODAVO
    </label></p>
    <p class="description">Controle interno de exibição. Não altera o status do PAP e não substitui a aprovação comercial documentada.</p>
    <?php
}

function modavo_pap_showcase_save_metabox( $post_id ) {
    if ( ! isset( $_POST['modavo_pap_showcase_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['modavo_pap_showcase_nonce'] ) ), 'modavo_pap_showcase_save' ) ) { return; }
    if ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) { return; }
    if ( wp_is_post_revision( $post_id ) || 'papafpro_product' !== get_post_type( $post_id ) ) { return; }
    if ( ! current_user_can( 'edit_post', $post_id ) ) { return; }

    if ( isset( $_POST['modavo_pap_showcase_approved'] ) && '1' === sanitize_text_field( wp_unslash( $_POST['modavo_pap_showcase_approved'] ) ) ) {
        update_post_meta( $post_id, MODAVO_PAP_SHOWCASE_META, '1' );
    } else {
        delete_post_meta( $post_id, MODAVO_PAP_SHOWCASE_META );
    }
}
add_action( 'save_post_papafpro_product', 'modavo_pap_showcase_save_metabox' );

/**
 * Production: [modavo_pap_vitrine colunas="4" limite="24"]
 * Restricted test preview: [modavo_pap_vitrine modo_teste="1" teste_id="141"]
 * Test mode is restricted to a logged-in user who can edit the exact PAP record.
 */
function modavo_pap_showcase_shortcode( $atts ) {
    if ( ! post_type_exists( 'papafpro_product' ) || ! shortcode_exists( 'papafpro_produtos' ) ) {
        return current_user_can( 'edit_posts' ) ? '<p class="modavo-vitrine-aviso">A integração PAP não está disponível. Nenhum catálogo alternativo será exibido.</p>' : '';
    }

    $atts = shortcode_atts( array( 'colunas' => 4, 'limite' => 24, 'modo_teste' => '0', 'teste_id' => '0' ), $atts, 'modavo_pap_vitrine' );
    $columns = max( 1, min( 4, absint( $atts['colunas'] ) ) );
    $test_mode = '1' === (string) $atts['modo_teste'];

    if ( $test_mode ) {
        $test_id = absint( $atts['teste_id'] );
        $test_post = $test_id ? get_post( $test_id ) : null;
        if ( ! is_user_logged_in() || ! $test_post || 'papafpro_product' !== $test_post->post_type || ! current_user_can( 'edit_post', $test_id ) ) {
            return '';
        }
        if ( ! in_array( $test_post->post_status, array( 'publish', 'draft' ), true ) ) {
            return '';
        }
        if ( '1' !== (string) get_post_meta( $test_id, MODAVO_PAP_SHOWCASE_META, true ) ) {
            return '<p class="modavo-vitrine-teste-bloqueado">Prévia técnica: o produto não está liberado na vitrine de teste.</p>';
        }
        // Bypass WP_Query front-end draft filtering only after exact-record capability checks.
        $ids = (string) absint( $test_id );
        return do_shortcode( sprintf( '[papafpro_produtos ids="%s" colunas="%d"]', esc_attr( $ids ), $columns ) );
    }

    $limit = max( 1, min( 100, absint( $atts['limite'] ) ) );

    $args = array(
        'post_type' => 'papafpro_product',
        'post_status' => $statuses,
        'posts_per_page' => $limit,
        'fields' => 'ids',
        'no_found_rows' => true,
        'ignore_sticky_posts' => true,
        'meta_query' => array( array( 'key' => MODAVO_PAP_SHOWCASE_META, 'value' => '1', 'compare' => '=' ) ),
        'orderby' => array( 'menu_order' => 'ASC', 'date' => 'DESC' ),
    );
    if ( $test_mode ) { $args['post__in'] = $post__in; }

    $query = new WP_Query( $args );
    if ( empty( $query->posts ) ) {
        return '<p class="modavo-vitrine-vazia">Nossa curadoria masculina está sendo atualizada. Em breve, novos produtos estarão disponíveis.</p>';
    }

    $ids = implode( ',', array_map( 'absint', $query->posts ) );
    return do_shortcode( sprintf( '[papafpro_produtos ids="%s" colunas="%d"]', esc_attr( $ids ), $columns ) );
}
add_shortcode( 'modavo_pap_vitrine', 'modavo_pap_showcase_shortcode' );
