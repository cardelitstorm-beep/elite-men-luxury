<?php
/**
 * Plugin Name: MODAVO — Integração SEO Individual do PAP
 * Description: Expõe o CPT papafpro_product à edição de SEO individual do Jetpack SEO, sem alterar produtos ou status.
 * Version: 1.0.0
 * Author: MODAVO
 */
if ( ! defined( 'ABSPATH' ) ) { exit; }

function modavo_pap_seo_enable_custom_fields( $post_type, $post_type_object ) {
    if ( 'papafpro_product' !== $post_type ) {
        return;
    }
    add_post_type_support( 'papafpro_product', 'custom-fields' );
    $registered = get_registered_meta_keys( 'post', 'papafpro_product' );
    $seo_meta = array( 'jetpack_seo_html_title', 'advanced_seo_description' );
    foreach ( $seo_meta as $meta_key ) {
        if ( isset( $registered[ $meta_key ] ) ) { continue; }
        register_post_meta( 'papafpro_product', $meta_key, array(
            'type' => 'string',
            'single' => true,
            'show_in_rest' => true,
            'sanitize_callback' => 'sanitize_text_field',
            'auth_callback' => function( $allowed, $key, $post_id ) {
                return current_user_can( 'edit_post', $post_id );
            },
        ) );
    }
}
add_action( 'registered_post_type', 'modavo_pap_seo_enable_custom_fields', 20, 2 );

function modavo_pap_seo_late_support() {
    if ( post_type_exists( 'papafpro_product' ) ) {
        modavo_pap_seo_enable_custom_fields( 'papafpro_product', get_post_type_object( 'papafpro_product' ) );
    }
}
add_action( 'init', 'modavo_pap_seo_late_support', 99 );
