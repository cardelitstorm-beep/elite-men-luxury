<?php
/**
 * Verify authenticated REST editors retain full PAP read access,
 * while public REST queries remain subject to the approval gate.
 * Run with: php tests/test-rest-editor-bypass.php
 */
define( 'REST_REQUEST', true );
$GLOBALS['modavo_test_hooks'] = array();
$GLOBALS['modavo_test_can_edit'] = true;

function add_action( $hook, $callback, $priority = 10, $accepted_args = 1 ) {
    $GLOBALS['modavo_test_hooks']['action'][ $hook ][] = $callback;
}
function add_filter( $hook, $callback, $priority = 10, $accepted_args = 1 ) {
    $GLOBALS['modavo_test_hooks']['filter'][ $hook ][] = $callback;
}
function add_shortcode( $tag, $callback ) {}
function is_admin() { return false; }
function wp_doing_ajax() { return false; }
function current_user_can( $capability ) { return 'edit_posts' === $capability && $GLOBALS['modavo_test_can_edit']; }

class ModavoRestTestQuery {
    private $vars;
    public function __construct( $vars = array() ) { $this->vars = $vars; }
    public function get( $key ) { return $this->vars[ $key ] ?? null; }
    public function set( $key, $value ) { $this->vars[ $key ] = $value; }
}
class ModavoRestTestWpdb {
    public $posts = 'wp_posts';
    public $postmeta = 'wp_postmeta';
    public function prepare( $sql, ...$args ) {
        foreach ( $args as $arg ) {
            $replacement = "'" . addslashes( (string) $arg ) . "'";
            $sql = preg_replace( '/%s|%d/', $replacement, $sql, 1 );
        }
        return $sql;
    }
}
function modavo_rest_assert( $condition, $message ) {
    if ( ! $condition ) {
        fwrite( STDERR, "FAIL: {$message}\n" );
        exit( 1 );
    }
    echo "PASS: {$message}\n";
}

require __DIR__ . '/../wordpress-plugin/modavo-pap-dynamic-showcase/modavo-pap-dynamic-showcase.php';
$GLOBALS['wpdb'] = new ModavoRestTestWpdb();
$pre_get_posts = $GLOBALS['modavo_test_hooks']['action']['pre_get_posts'][0];
$posts_where = $GLOBALS['modavo_test_hooks']['filter']['posts_where'][0];

$editor_query = new ModavoRestTestQuery( array( 'post_type' => 'papafpro_product' ) );
call_user_func( $pre_get_posts, $editor_query );
modavo_rest_assert( null === $editor_query->get( 'meta_query' ), 'authenticated REST editor can read all PAP states' );

$editor_mixed = new ModavoRestTestQuery( array( 'post_type' => array( 'post', 'papafpro_product' ) ) );
modavo_rest_assert( ' WHERE 1=1' === call_user_func( $posts_where, ' WHERE 1=1', $editor_mixed ), 'authenticated REST editor mixed query is not filtered' );

$GLOBALS['modavo_test_can_edit'] = false;
$public_query = new ModavoRestTestQuery( array( 'post_type' => 'papafpro_product' ) );
call_user_func( $pre_get_posts, $public_query );
modavo_rest_assert( is_array( $public_query->get( 'meta_query' ) ) && MODAVO_PAP_SHOWCASE_META === $public_query->get( 'meta_query' )[0]['key'], 'public REST PAP query requires approval=true' );

$public_mixed = new ModavoRestTestQuery( array( 'post_type' => array( 'post', 'papafpro_product' ) ) );
$public_where = call_user_func( $posts_where, ' WHERE 1=1', $public_mixed );
modavo_rest_assert( false !== strpos( $public_where, "meta_value = '1'" ), 'public REST mixed query gates PAP rows' );

echo "All REST editor/public gate tests passed.\n";
