<?php
// Lightweight isolated regression tests; no WordPress site or production data is touched.
define('ABSPATH', __DIR__);
$GLOBALS['modavo_test_posts'] = array();
$GLOBALS['modavo_test_meta'] = array();
$GLOBALS['modavo_test_ids'] = range(1, 10);

class WP_Error {
    private $code;
    public function __construct($code, $message = '') { $this->code = $code; }
    public function get_error_code() { return $this->code; }
}
function is_wp_error($value) { return $value instanceof WP_Error; }
function add_action() {}
function register_post_meta() {}
function add_management_page() {}
function get_posts($args) { return $GLOBALS['modavo_test_ids']; }
function get_post($id) { return $GLOBALS['modavo_test_posts'][$id] ?? null; }
function get_post_meta($id, $key = '', $single = false) {
    $all = $GLOBALS['modavo_test_meta'][$id] ?? array();
    if ($key === '') return $all;
    return $all[$key] ?? '';
}
function update_post_meta($id, $key, $value) {
    $GLOBALS['modavo_test_meta'][$id][$key] = $value;
    return true;
}
function update_option($key, $value, $autoload = null) { $GLOBALS['modavo_test_options'][$key] = $value; }
function current_time($format) { return '2026-12-14 00:00:00'; }
function remove_accents($value) { return $value; }
function wp_strip_all_tags($value) { return strip_tags($value); }

require dirname(__DIR__) . '/modavo-ml-pap-resolver.php';

function expect_true($condition, $message) {
    if (!$condition) {
        fwrite(STDERR, "FAIL: {$message}\n");
        exit(1);
    }
}

$GLOBALS['modavo_test_posts'][99] = (object) array(
    'ID' => 99, 'post_type' => 'papafpro_product',
    'post_status' => 'draft', 'post_title' => 'Camisa polo azul'
);
$GLOBALS['modavo_test_meta'][99]['_modavo_observed_price'] = '149.90';

$update = new ReflectionMethod('MODAVO_ML_PAP_Resolver', 'update_existing');
$update->setAccessible(true);
$result = $update->invoke(null, 99, 'https://meli.la/exemplo', array(
    'title' => 'Camisa polo azul',
    'final_url' => 'https://www.mercadolivre.com.br/item',
    'price' => '',
    'http_code' => '200',
    'currency' => 'BRL'
));
expect_true(!is_wp_error($result), 'draft audit should complete');
expect_true(
    $GLOBALS['modavo_test_meta'][99]['_modavo_observed_price'] === '149.90',
    'an absent scraped price must not erase the previously stored observed price'
);

$GLOBALS['modavo_test_posts'][100] = (object) array(
    'ID' => 100, 'post_type' => 'papafpro_product',
    'post_status' => 'publish', 'post_title' => 'Produto publicado'
);
$before = $GLOBALS['modavo_test_meta'][100] ?? array();
$blocked = $update->invoke(null, 100, 'https://meli.la/exemplo', array(
    'title' => 'Produto publicado',
    'final_url' => 'https://www.mercadolivre.com.br/item',
    'price' => '10.00',
    'http_code' => '200',
    'currency' => 'BRL'
));
expect_true(is_wp_error($blocked), 'published PAP product must be rejected');
expect_true(($GLOBALS['modavo_test_meta'][100] ?? array()) === $before, 'published product metadata must remain untouched');

$batch = new ReflectionMethod('MODAVO_ML_PAP_Resolver', 'process_batch');
$batch->setAccessible(true);
$first = $batch->invoke(null, 0);
$second = $batch->invoke(null, 5);
$finished = $batch->invoke(null, 10);
expect_true($first['count'] === 5 && !$first['done'], 'first batch should contain five pending drafts');
expect_true($second['count'] === 5 && !$second['done'], 'second batch should contain the next five pending drafts');
expect_true($finished['count'] === 0 && $finished['done'], 'a completed sweep must terminate instead of cycling failed records');

echo "PASS: price preservation, published-product guard, and finite batch cursor.\n";
