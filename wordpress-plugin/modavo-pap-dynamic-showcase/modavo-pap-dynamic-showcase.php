<?php
/**
 * Plugin Name: MODAVO — Vitrine Dinâmica PAP
 * Description: Vitrine dinâmica baseada no PAP, com aprovação interna e prévia técnica restrita.
 * Version: 0.2.6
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
        'post_status' => array( 'publish' ),
        'posts_per_page' => $limit,
        'fields' => 'ids',
        'no_found_rows' => true,
        'ignore_sticky_posts' => true,
        'meta_query' => array( array( 'key' => MODAVO_PAP_SHOWCASE_META, 'value' => '1', 'compare' => '=' ) ),
        'orderby' => array( 'menu_order' => 'ASC', 'date' => 'DESC' ),
    );

    $query = new WP_Query( $args );
    if ( empty( $query->posts ) ) {
        return '<p class="modavo-vitrine-vazia">Nossa curadoria masculina está sendo atualizada. Em breve, novos produtos estarão disponíveis.</p>';
    }

    $ids = implode( ',', array_map( 'absint', $query->posts ) );
    return do_shortcode( sprintf( '[papafpro_produtos ids="%s" colunas="%d"]', esc_attr( $ids ), $columns ) );
}
add_shortcode( 'modavo_pap_vitrine', 'modavo_pap_showcase_shortcode' );


/**
 * Keep editor/admin and authenticated REST editing workflows readable.
 * Public REST requests remain customer-facing and continue through the gate.
 */
function modavo_pap_showcase_skip_approval_gate() {
    if ( is_admin() ) {
        if ( ! function_exists( 'wp_doing_ajax' ) || ! wp_doing_ajax() ) { return true; }
        if ( function_exists( 'current_user_can' ) && current_user_can( 'edit_posts' ) ) { return true; }
    }
    if ( defined( 'REST_REQUEST' ) && REST_REQUEST
        && function_exists( 'current_user_can' ) && current_user_can( 'edit_posts' ) ) {
        return true;
    }
    return false;
}

/**
 * Detect a PAP category in nested taxonomy query clauses.
 * This is used to protect archive/custom queries that do not declare
 * post_type explicitly in their query vars.
 */
function modavo_pap_showcase_tax_query_has_pap_category( $clauses ) {
    if ( ! is_array( $clauses ) ) { return false; }
    foreach ( $clauses as $clause ) {
        if ( ! is_array( $clause ) ) { continue; }
        if ( isset( $clause['taxonomy'] ) && 'papafpro_category' === $clause['taxonomy'] ) {
            return true;
        }
        if ( modavo_pap_showcase_tax_query_has_pap_category( $clause ) ) {
            return true;
        }
    }
    return false;
}

/**
 * The native [papafpro_produtos] shortcode filters by post_status=publish,
 * but does not enforce MODAVO approval. Apply the approval gate to every
 * public query that can include PAP products, not only our own shortcode.
 *
 * Exact PAP queries use WP_Query meta_query (including when suppress_filters
 * is enabled). Mixed/any queries use posts_where so non-PAP post types keep
 * their normal visibility while PAP rows require the explicit true flag.
 */
function modavo_pap_showcase_enforce_query_approval( $query ) {
    if ( modavo_pap_showcase_skip_approval_gate() 
        || ! is_object( $query ) || ! method_exists( $query, 'get' ) || ! method_exists( $query, 'set' ) ) {
        return;
    }

    $post_type = $query->get( 'post_type' );
    $pap_category_query = 'papafpro_category' === $query->get( 'taxonomy' )
        || ! empty( $query->get( 'papafpro_category' ) )
        || modavo_pap_showcase_tax_query_has_pap_category( $query->get( 'tax_query' ) );

    // WordPress taxonomy query vars normally infer the associated post type.
    // Set it explicitly as a fail-safe for the MODAVO category URLs.
    if ( $pap_category_query && empty( $post_type ) ) {
        $query->set( 'post_type', 'papafpro_product' );
        $post_type = 'papafpro_product';
    }

    $exact_pap_query = 'papafpro_product' === $post_type
        || ( is_array( $post_type ) && 1 === count( $post_type ) && in_array( 'papafpro_product', $post_type, true ) );

    if ( $exact_pap_query ) {
        $meta_query = $query->get( 'meta_query' );
        if ( ! is_array( $meta_query ) ) { $meta_query = array(); }
        $meta_query[] = array(
            'key' => MODAVO_PAP_SHOWCASE_META,
            'value' => '1',
            'compare' => '=',
        );
        $query->set( 'meta_query', $meta_query );
        return;
    }

    // posts_where is suppressed when suppress_filters=true. In that rare
    // mixed/any case, remove PAP from the query rather than risk a leak.
    $mixed_query_includes_pap = 'any' === $post_type
        || ( is_array( $post_type ) && in_array( 'papafpro_product', $post_type, true ) );
    if ( ! $mixed_query_includes_pap || ! $query->get( 'suppress_filters' ) ) { return; }

    if ( 'any' === $post_type ) {
        $public_types = function_exists( 'get_post_types' )
            ? get_post_types( array( 'public' => true, 'exclude_from_search' => false ), 'names' )
            : array( 'post', 'page' );
        $public_types = array_values( array_diff( (array) $public_types, array( 'papafpro_product' ) ) );
        $query->set( 'post_type', $public_types ? $public_types : array( 'post' ) );
    } else {
        $remaining_types = array_values( array_diff( $post_type, array( 'papafpro_product' ) ) );
        $query->set( 'post_type', $remaining_types ? $remaining_types : array( 'post' ) );
    }
}
add_action( 'pre_get_posts', 'modavo_pap_showcase_enforce_query_approval', 20 );

/** Protect mixed post-type and post_type=any queries without hiding other post types. */
function modavo_pap_showcase_enforce_mixed_query_approval( $where, $query ) {
    if ( modavo_pap_showcase_skip_approval_gate() 
        || ! is_object( $query ) || ! method_exists( $query, 'get' ) ) {
        return $where;
    }

    $post_type = $query->get( 'post_type' );
    $mixed_query_includes_pap = 'any' === $post_type
        || ( is_array( $post_type ) && in_array( 'papafpro_product', $post_type, true ) );

    $has_pap_taxonomy = 'papafpro_category' === $query->get( 'taxonomy' )
        || ! empty( $query->get( 'papafpro_category' ) )
        || modavo_pap_showcase_tax_query_has_pap_category( $query->get( 'tax_query' ) );

    if ( ! $mixed_query_includes_pap && ! $has_pap_taxonomy ) { return $where; }

    global $wpdb;
    if ( ! isset( $wpdb->posts, $wpdb->postmeta ) || ! method_exists( $wpdb, 'prepare' ) ) {
        // Fail closed for a query known to include PAP products.
        return $where . ' AND 1=0';
    }

    return $where . $wpdb->prepare(
        " AND ( {$wpdb->posts}.post_type <> %s OR EXISTS ( SELECT 1 FROM {$wpdb->postmeta} AS modavo_pap_approval WHERE modavo_pap_approval.post_id = {$wpdb->posts}.ID AND modavo_pap_approval.meta_key = %s AND modavo_pap_approval.meta_value = %s ) )",
        'papafpro_product',
        MODAVO_PAP_SHOWCASE_META,
        '1'
    );
}
add_filter( 'posts_where', 'modavo_pap_showcase_enforce_mixed_query_approval', 20, 2 );
