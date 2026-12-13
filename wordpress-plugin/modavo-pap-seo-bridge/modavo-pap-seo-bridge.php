
<?php
/**
 * Plugin Name: MODAVO — Integração SEO Individual do PAP
 * Description: Disponibiliza metadados SEO individuais no CPT do PAP para integração com a REST API.
 * Version: 1.0.1
 * Author: MODAVO
 */

if ( ! defined( 'ABSPATH' ) ) {
    exit;
}

/**
 * Verifica se o usuário pode editar o produto associado ao metadado.
 */
function modavo_pap_seo_meta_auth( $allowed, $meta_key, $post_id ) {
    if ( ! $post_id || ! get_post( $post_id ) ) {
        return false;
    }

    return current_user_can( 'edit_post', $post_id );
}

/**
 * Registra os metadados SEO no CPT do PAP.
 */
function modavo_pap_seo_register_fields( $post_type, $post_type_object = null ) {

    if ( 'papafpro_product' !== $post_type ) {
        return;
    }

    if ( ! post_type_exists( 'papafpro_product' ) ) {
        return;
    }

    add_post_type_support( 'papafpro_product', 'custom-fields' );

    $seo_fields = array(
        'jetpack_seo_html_title',
        'advanced_seo_description',
    );

    $registered = get_registered_meta_keys(
        'post',
        'papafpro_product'
    );

    foreach ( $seo_fields as $meta_key ) {

        // Não sobrescreve registros feitos por outros plugins.
        if ( isset( $registered[ $meta_key ] ) ) {
            continue;
        }

        register_post_meta(
            'papafpro_product',
            $meta_key,
            array(
                'type'              => 'string',
                'single'            => true,
                'show_in_rest'      => true,
                'sanitize_callback' => 'sanitize_text_field',
                'auth_callback'     => 'modavo_pap_seo_meta_auth',
            )
        );
    }
}

/**
 * Captura o registro do CPT quando o PAP o declara.
 */
add_action(
    'registered_post_type',
    'modavo_pap_seo_register_fields',
    20,
    2
);

/**
 * Recuperação para instalações em que o CPT já foi registrado.
 */
function modavo_pap_seo_register_late() {

    if ( post_type_exists( 'papafpro_product' ) ) {
        modavo_pap_seo_register_fields( 'papafpro_product' );
    }
}

add_action( 'init', 'modavo_pap_seo_register_late', 99 );
