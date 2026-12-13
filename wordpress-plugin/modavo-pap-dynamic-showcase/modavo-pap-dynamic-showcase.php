<?php
/**
 * Plugin Name: MODAVO — Vitrine Dinâmica PAP
 * Description: Exibe automaticamente apenas produtos PAP publicados e explicitamente aprovados para a vitrine MODAVO.
 * Version: 0.1.0
 * Author: MODAVO
 * Requires PHP: 8.0
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

const MODAVO_PAP_SHOWCASE_META = '_modavo_publicacao_aprovada';

/** Internal approval flag; deliberately not exposed in the public REST API. */
function modavo_pap_showcase_register_meta() {
    register_post_meta( 'papafpro_product', MODAVO_PAP_SHOWCASE_META, array(
        'type' => 'boolean',
        'single' => true,
        'show_in_rest' => false,
        'sanitize_callback' => 'rest_sanitize_boolean',
        'auth_callback' => function ( $allowed, $meta_key, $post_id ) {
            return $post_id && current_user_can( 'edit_post', $post_id );
        },
    ) );
}
add_action( 'init', 'modavo_pap_showcase_register_meta', 100 );

/** Manual approval control. WordPress publish status alone never grants showcase eligibility. */
function modavo_pap_showcase_add_metabox() {
    add_meta_box( 'modavo-pap-showcase-approval', 'MODAVO — Aprovação para vitrine', 'modavo_pap_showcase_render_metabox', 'papafpro_product', 'side', 'high' );
}
add_action( 'add_meta_boxes_papafpro_product', 'modavo_pap_showcase_add_metabox' );

function modavo_pap_showcase_render_metabox( $post ) {
    wp_nonce_field( 'modavo_pap_showcase_save', 'modavo_pap_showcase_nonce' );
    $approved = get_post_meta( $post->ID, MODAVO_PAP_SHOWCASE_META, true );
    ?>
    <p><label for="modavo_pap_showcase_approved">
        <input type="checkbox" id="modavo_pap_showcase_approved" name="modavo_pap_showcase_approved" value="1" <?php checked( $approved, '1' ); ?> />
        Aprovado comercialmente para aparecer na vitrine MODAVO
    </label></p>
    <p class="description">Marque somente após confirmar todos os critérios comerciais MODAVO. O status WordPress “Publicado” sozinho não libera a exibição.</p>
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

/** [modavo_pap_vitrine colunas="4" limite="24"] — queries PAP live and delegates card rendering to PAP Afiliados Pro. */
function modavo_pap_showcase_shortcode( $atts ) {
    if ( ! post_type_exists( 'papafpro_product' ) || ! shortcode_exists( 'papafpro_produtos' ) ) {
        return current_user_can( 'edit_posts' ) ? '<p class="modavo-vitrine-aviso">A integração PAP não está disponível. Nenhum catálogo alternativo será exibido.</p>' : '';
    }

    $atts = shortcode_atts( array( 'colunas' => 4, 'limite' => 24 ), $atts, 'modavo_pap_vitrine' );
    $columns = max( 1, min( 4, absint( $atts['colunas'] ) ) );
    $limit = max( 1, min( 100, absint( $atts['limite'] ) ) );

    $query = new WP_Query( array(
        'post_type' => 'papafpro_product',
        'post_status' => 'publish',
        'posts_per_page' => $limit,
        'fields' => 'ids',
        'no_found_rows' => true,
        'ignore_sticky_posts' => true,
        'meta_query' => array( array( 'key' => MODAVO_PAP_SHOWCASE_META, 'value' => '1', 'compare' => '=' ) ),
        'orderby' => array( 'menu_order' => 'ASC', 'date' => 'DESC' ),
    ) );

    if ( empty( $query->posts ) ) {
        return '<p class="modavo-vitrine-vazia">Nossa curadoria masculina está sendo atualizada. Em breve, novos produtos estarão disponíveis.</p>';
    }

    $ids = implode( ',', array_map( 'absint', $query->posts ) );
    return do_shortcode( sprintf( '[papafpro_produtos ids="%s" colunas="%d"]', esc_attr( $ids ), $columns ) );
}
add_shortcode( 'modavo_pap_vitrine', 'modavo_pap_showcase_shortcode' );
