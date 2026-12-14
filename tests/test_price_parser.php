<?php
define('ABSPATH', __DIR__);
function add_action() {}
function wp_strip_all_tags($value) { return strip_tags($value); }
require dirname(__DIR__) . '/modavo-ml-pap-resolver.php';

function expect_price($html, $expected, $label) {
    $method = new ReflectionMethod('MODAVO_ML_PAP_Resolver', 'extract_price');
    $method->setAccessible(true);
    $actual = $method->invoke(null, $html);
    if ($actual !== $expected) {
        fwrite(STDERR, "FAIL {$label}: expected {$expected}, got {$actual}\n");
        exit(1);
    }
    echo "PASS {$label}: {$actual}\n";
}

expect_price('<script type="application/ld+json">{"offers":{"price":"183.90","priceCurrency":"BRL"}}</script>', '183.90', 'JSON-LD decimal');
expect_price('<div class="price">R$ 183,90</div>', '183.90', 'Brazilian visible decimal');
expect_price('<div class="price">R$ 1.234,56</div>', '1234.56', 'Brazilian thousands and decimal');
expect_price('<div class="price">R$ 183,90 2 cores disponíveis</div>', '183.90', 'price extraction stops before following digits');
expect_price('<meta itemprop="price" content="183.90">', '183.90', 'product price metadata');
expect_price('<div>R$ 183</div>', '183.00', 'Brazilian integer price');
expect_price('<div>R$ 0,00</div>', '', 'zero price rejected');
expect_price('<div>Parcelamento em 12x de R$ 15,90</div>', '', 'installment amount is not a product price');
expect_price('<div>Sem valor informado</div>', '', 'missing price remains empty');
