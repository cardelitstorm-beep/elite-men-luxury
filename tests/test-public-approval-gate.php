<?php
/**
 * Standalone contract tests for the MODAVO PAP public approval gate.
 * Run with: php tests/test-public-approval-gate.php
 */
$GLOBALS['modavo_test_hooks'] = array();
$GLOBALS['modavo_test_admin'] = false;
$GLOBALS['modavo_test_ajax'] = false;
$GLOBALS['modavo_test_can_edit'] = true;

function add_action( $hook, $callback, $priority = 10, $accepted_args = 1 ) {
    $GLOBALS['modavo_test_hooks']['action'][ $hook ][] = $callback;
}
function add_filter( $hook, $callback, $priority = 10, $accepted_args = 1 ) {
    $GLOBALS['modavo_test_hooks']['filter'][ $hook ][] = $callback;
}
function add_shortcode( $tag, $callback ) {}
function is_admin() { return $GLOBALS['modavo_test_admin']; }
function wp_doing_ajax() { return $GLOBALS['modavo_test_ajax']; }
function current_user_can( $capability ) { return 'edit_posts' === $capability && $GLOBALS['modavo_test_can_edit']; }
function get_post_types( $args = array(), $output = 'names' ) { return array( 'post', 'page', 'papafpro_product' ); }

class ModavoTestQuery {
    private $vars;
    public function __construct( $vars = array() ) { $this->vars = $vars; }
    public function get( $key ) { return $this->vars[ $key ] ?? null; }
    public function set( $key, $value ) { $this->vars[ $key ] = $value; }
}
class ModavoTestWpdb {
    public $posts = 'wp_posts';
    public $postmeta = 'wp_postmeta';
    public function prepare( $sql, ...$args ) {
        foreach ( $args as $arg ) {
            $replacement = is_numeric( $arg ) ? (string) $arg : "'" . addslashes( (string) $arg ) . "'";
            $sql = preg_replace( '/%s|%d/', $replacement, $sql, 1 );
        }
        return $sql;
    }
}
function modavo_test_assert( $condition, $message ) {
    if ( ! $condition ) {
        fwrite( STDERR, "FAIL: {$message}\n" );
        exit( 1 );
    }
    echo "PASS: {$message}\n";
}

require __DIR__ . '/../wordpress-plugin/modavo-pap-dynamic-showcase/modavo-pap-dynamic-showcase.php';
$GLOBALS['wpdb'] = new ModavoTestWpdb();

$pre_get_posts = $GLOBALS['modavo_test_hooks']['action']['pre_get_posts'][0];
$posts_where = $GLOBALS['modavo_test_hooks']['filter']['posts_where'][0];

// Exact PAP query: add explicit approval=true without replacing existing filters.
$existing = array( array( 'key' => 'existing_meta', 'value' => 'x' ) );
$pap_query = new ModavoTestQuery( array( 'post_type' => 'papafpro_product', 'meta_query' => $existing ) );
call_user_func( $pre_get_posts, $pap_query );
$meta_query = $pap_query->get( 'meta_query' );
modavo_test_assert( 2 === count( $meta_query ), 'exact PAP query retains existing meta_query and appends approval gate' );
modavo_test_assert( MODAVO_PAP_SHOWCASE_META === $meta_query[1]['key'] && '1' === $meta_query[1]['value'] && '=' === $meta_query[1]['compare'], 'exact PAP query requires explicit true; false and missing meta do not match' );

// Mixed/any queries: only PAP rows are gated; unrelated post types remain visible.
$mixed = new ModavoTestQuery( array( 'post_type' => array( 'post', 'papafpro_product' ) ) );
$mixed_where = call_user_func( $posts_where, ' WHERE 1=1', $mixed );
modavo_test_assert( false !== strpos( $mixed_where, "wp_posts.post_type <> 'papafpro_product'" ), 'mixed query keeps non-PAP post types outside the gate' );
modavo_test_assert( false !== strpos( $mixed_where, "meta_key = '" . MODAVO_PAP_SHOWCASE_META . "'" ) && false !== strpos( $mixed_where, "meta_value = '1'" ), 'mixed query requires exact approval=true for PAP rows' );

$any = new ModavoTestQuery( array( 'post_type' => 'any' ) );
$any_where = call_user_func( $posts_where, ' WHERE 1=1', $any );
modavo_test_assert( false !== strpos( $any_where, 'EXISTS ( SELECT 1 FROM wp_postmeta' ), 'post_type=any queries receive the PAP approval gate' );

// If WordPress suppresses SQL filters, fail closed by removing PAP from mixed/any queries.
$mixed_suppressed = new ModavoTestQuery( array( 'post_type' => array( 'post', 'papafpro_product' ), 'suppress_filters' => true ) );
call_user_func( $pre_get_posts, $mixed_suppressed );
modavo_test_assert( array( 'post' ) === $mixed_suppressed->get( 'post_type' ), 'mixed query with suppress_filters=true excludes PAP rather than bypassing approval' );

$any_suppressed = new ModavoTestQuery( array( 'post_type' => 'any', 'suppress_filters' => true ) );
call_user_func( $pre_get_posts, $any_suppressed );
modavo_test_assert( ! in_array( 'papafpro_product', $any_suppressed->get( 'post_type' ), true ), 'post_type=any with suppress_filters=true excludes PAP' );

// Taxonomy archives are covered even when post_type is not explicitly set.
$archive = new ModavoTestQuery( array( 'tax_query' => array( array( 'taxonomy' => 'papafpro_category', 'field' => 'slug', 'terms' => array( 'correntes' ) ) ) ) );
$archive_where = call_user_func( $posts_where, ' WHERE 1=1', $archive );
modavo_test_assert( false !== strpos( $archive_where, "meta_value = '1'" ), 'PAP category archive receives the approval gate' );

$category_var = new ModavoTestQuery( array( 'papafpro_category' => 'aneis' ) );
call_user_func( $pre_get_posts, $category_var );
modavo_test_assert( 'papafpro_product' === $category_var->get( 'post_type' ), 'direct MODAVO category query var is scoped to PAP products' );
modavo_test_assert( MODAVO_PAP_SHOWCASE_META === $category_var->get( 'meta_query' )[0]['key'], 'direct MODAVO category query var receives approval=true gate' );

// Non-PAP queries and ordinary wp-admin queries are unchanged.
$ordinary = new ModavoTestQuery( array( 'post_type' => 'post' ) );
modavo_test_assert( ' WHERE 1=1' === call_user_func( $posts_where, ' WHERE 1=1', $ordinary ), 'ordinary post query remains unchanged' );
$GLOBALS['modavo_test_admin'] = true;
$admin_query = new ModavoTestQuery( array( 'post_type' => 'papafpro_product' ) );
call_user_func( $pre_get_posts, $admin_query );
modavo_test_assert( null === $admin_query->get( 'meta_query' ), 'wp-admin editing queries are not modified' );
modavo_test_assert( ' WHERE 1=1' === call_user_func( $posts_where, ' WHERE 1=1', $admin_query ), 'wp-admin SQL is not modified' );

// Authenticated admin AJAX remains usable; public AJAX requests remain gated.
$GLOBALS['modavo_test_ajax'] = true;
$GLOBALS['modavo_test_can_edit'] = true;
$admin_ajax = new ModavoTestQuery( array( 'post_type' => 'papafpro_product' ) );
call_user_func( $pre_get_posts, $admin_ajax );
modavo_test_assert( null === $admin_ajax->get( 'meta_query' ), 'privileged admin AJAX query is not modified' );

$GLOBALS['modavo_test_can_edit'] = false;
$public_ajax = new ModavoTestQuery( array( 'post_type' => 'papafpro_product' ) );
call_user_func( $pre_get_posts, $public_ajax );
modavo_test_assert( is_array( $public_ajax->get( 'meta_query' ) ), 'public AJAX PAP query remains gated' );

echo "All MODAVO PAP approval-gate contract tests passed.\n";
