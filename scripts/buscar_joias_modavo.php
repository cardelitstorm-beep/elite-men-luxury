<?php
declare(strict_types=1);

/**
 * MODAVO — Descoberta de candidatas via buscador oficial de produtos do Mercado Livre.
 * Usa /products/search (catálogo) e consulta /products/{id} para obter buy_box_winner.
 * Não gera links afiliados, não confirma comissão e não publica/importa.
 * Requer PHP 8.2+, ext-curl e MERCADOLIBRE_ACCESS_TOKEN.
 */
const API_BASE = 'https://api.mercadolibre.com';
const SITE_ID = 'MLB';
const MIN_PRICE_BRL = 80.00;
const RESULTS_PER_QUERY = 20;
const TARGET_PER_CATEGORY = 2;

$searches = [
    'Cordões e correntes' => ['cordão masculino', 'corrente masculina'],
    'Anéis' => ['anel masculino'],
    'Pulseiras' => ['pulseira masculina'],
    'Braceletes' => ['bracelete masculino'],
    'Pingentes' => ['pingente masculino'],
];

function apiGet(string $path, string $token): array
{
    $responseHeaders = [];
    $ch = curl_init(API_BASE . $path);
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_FOLLOWLOCATION => true,
        CURLOPT_CONNECTTIMEOUT => 15,
        CURLOPT_TIMEOUT => 30,
        CURLOPT_HTTPHEADER => [
            'Accept: application/json',
            'Authorization: Bearer ' . $token,
            'User-Agent: MODAVO-ProductDiscovery/1.2',
        ],
        CURLOPT_HEADERFUNCTION => static function ($curl, string $line) use (&$responseHeaders): int {
            $length = strlen($line);
            $parts = explode(':', $line, 2);
            if (count($parts) === 2) {
                $name = strtolower(trim($parts[0]));
                if (in_array($name, ['content-type', 'date', 'server', 'x-request-id', 'x-content-type-options', 'retry-after'], true)) {
                    $responseHeaders[$name] = trim($parts[1]);
                }
            }
            return $length;
        },
    ]);
    $body = curl_exec($ch);
    $status = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $curlNumber = curl_errno($ch);
    $error = curl_error($ch);
    curl_close($ch);
    if ($body === false) {
        throw new RuntimeException('Falha cURL; errno=' . $curlNumber . '; erro=' . ($error ?: 'não informado'));
    }
    $data = json_decode($body, true);
    if ($status < 200 || $status >= 300 || !is_array($data)) {
        $safe = [];
        if (is_array($data)) {
            foreach (['code', 'error', 'message', 'status', 'blocked_by'] as $key) {
                if (isset($data[$key]) && is_scalar($data[$key])) $safe[$key] = (string)$data[$key];
            }
        } else {
            $snippet = trim(preg_replace('/\\s+/', ' ', strip_tags(substr((string)$body, 0, 900))) ?? '');
            $snippet = preg_replace('/(?:APP_USR|TEST)-[A-Za-z0-9._-]+/i', '[REDACTED_TOKEN]', $snippet) ?? $snippet;
            $snippet = preg_replace('/[A-Z0-9._%+-]+@[A-Z0-9.-]+\\.[A-Z]{2,}/i', '[REDACTED_EMAIL]', $snippet) ?? $snippet;
            $safe['body_preview'] = substr($snippet, 0, 500);
        }
        $diagnostic = [
            'host' => 'api.mercadolibre.com',
            'path' => parse_url($path, PHP_URL_PATH),
            'http_status' => $status,
            'curl_errno' => $curlNumber,
            'response_headers' => $responseHeaders,
            'response_body_safe' => $safe,
        ];
        throw new RuntimeException('DIAGNOSTICO_API=' . json_encode($diagnostic, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE));
    }
    return $data;
}

function csvCell(mixed $value): string
{
    if (is_bool($value)) return $value ? 'sim' : 'não';
    return $value === null ? '' : trim((string)$value);
}

$token = trim((string)getenv('MERCADOLIBRE_ACCESS_TOKEN'));
if ($token === '') {
    fwrite(STDERR, "BLOQUEADO: segredo MERCADOLIBRE_ACCESS_TOKEN ausente.\n");
    exit(2);
}
if (!extension_loaded('curl')) {
    fwrite(STDERR, "BLOQUEADO: extensão PHP cURL ausente.\n");
    exit(2);
}

// Pré-teste isolado: valida o token sem registrar nem exibir seu conteúdo ou dados do perfil.
try {
    apiGet('/users/me', $token);
    echo "DIAGNOSTICO_AUTENTICACAO: OK — /users/me aceitou o token.\n";
} catch (Throwable $e) {
    fwrite(STDERR, "DIAGNOSTICO_AUTENTICACAO: FALHOU — " . $e->getMessage() . "\n");
    fwrite(STDERR, "Busca interrompida antes das consultas de catálogo. Nenhum token foi exibido.\n");
    exit(3);
}

$all = [];
$errors = [];
foreach ($searches as $category => $terms) {
    foreach ($terms as $term) {
        try {
            $searchPath = '/products/search?' . http_build_query([
                'status' => 'active',
                'site_id' => SITE_ID,
                'q' => $term,
                'limit' => RESULTS_PER_QUERY,
            ]);
            $search = apiGet($searchPath, $token);
            foreach (($search['results'] ?? []) as $product) {
                $productId = (string)($product['id'] ?? '');
                if ($productId === '') continue;
                $detail = apiGet('/products/' . rawurlencode($productId), $token);
                $winner = $detail['buy_box_winner'] ?? null;
                if (!is_array($winner)) continue;

                $itemId = (string)($winner['item_id'] ?? '');
                $price = isset($winner['price']) ? (float)$winner['price'] : 0.0;
                $condition = (string)($winner['condition'] ?? '');
                $seller = is_array($winner['seller'] ?? null) ? $winner['seller'] : [];
                if ($itemId === '' || $price < MIN_PRICE_BRL || $condition !== 'new') continue;
                if (isset($all[$itemId])) continue;

                $pictures = $detail['pictures'] ?? [];
                $image = '';
                if (is_array($pictures) && isset($pictures[0]['url'])) {
                    $image = (string)$pictures[0]['url'];
                }
                $all[$itemId] = [
                    'category' => $category,
                    'search_term' => $term,
                    'item_id' => $itemId,
                    'title' => (string)($detail['name'] ?? $product['name'] ?? ''),
                    'price_brl' => number_format($price, 2, '.', ''),
                    'condition' => $condition,
                    'status' => (string)($detail['status'] ?? ''),
                    'sold_quantity' => (int)($winner['sold_quantity'] ?? 0),
                    'available_quantity' => (int)($winner['available_quantity'] ?? 0),
                    'seller_id' => (string)($winner['seller_id'] ?? ''),
                    'seller_nickname' => '',
                    'seller_power_status' => (string)($seller['reputation_level_id'] ?? ''),
                    'permalink' => (string)($winner['permalink'] ?? ''),
                    'image_url' => $image,
                    'affiliate_url' => '',
                    'commission_percent' => '',
                    'review_status' => 'AGUARDANDO_VALIDACAO_DO_ANUNCIO_LINK_AFILIADO_E_COMISSAO',
                ];
            }
        } catch (Throwable $e) {
            $errors[] = $category . ' / ' . $term . ': ' . $e->getMessage();
            fwrite(STDERR, "PENDÊNCIA: {$category} / {$term}: {$e->getMessage()}\n");
        }
        usleep(250000);
    }
}

$byCategory = [];
foreach ($all as $candidate) $byCategory[$candidate['category']][] = $candidate;
$selected = [];
foreach ($searches as $category => $_terms) {
    $items = $byCategory[$category] ?? [];
    usort($items, static fn(array $a, array $b): int =>
        ($b['sold_quantity'] <=> $a['sold_quantity']) ?:
        ((float)$b['price_brl'] <=> (float)$a['price_brl'])
    );
    foreach (array_slice($items, 0, TARGET_PER_CATEGORY) as $item) $selected[] = $item;
}

if (count($selected) === 0) {
    fwrite(STDERR, "Nenhum candidato elegível no buscador de catálogo; nada será importado.\n");
    exit(1);
}

$outputDir = dirname(__DIR__) . '/dist';
if (!is_dir($outputDir) && !mkdir($outputDir, 0775, true) && !is_dir($outputDir)) {
    throw new RuntimeException('Não foi possível criar dist/.');
}
$outputPath = $outputDir . '/modavo-candidatos-joias.csv';
$fp = fopen($outputPath, 'wb');
if ($fp === false) throw new RuntimeException('Não foi possível criar CSV.');
fwrite($fp, "\xEF\xBB\xBF");
$headers = [
    'Categoria','Termo de busca','MLB ID','Título','Preço BRL','Condição','Status',
    'Vendidos (indicador)','Quantidade disponível','Seller ID','Apelido do vendedor',
    'Reputação do vendedor','URL do anúncio','URL da imagem',
    'Link afiliado (pendente)','Comissão % (pendente)','Situação',
];
fputcsv($fp, $headers, ';', '"', '');
foreach ($selected as $item) {
    $row = [
        $item['category'],$item['search_term'],$item['item_id'],$item['title'],
        $item['price_brl'],$item['condition'],$item['status'],$item['sold_quantity'],
        $item['available_quantity'],$item['seller_id'],$item['seller_nickname'],
        $item['seller_power_status'],$item['permalink'],$item['image_url'],
        $item['affiliate_url'],$item['commission_percent'],$item['review_status'],
    ];
    fputcsv($fp, array_map('csvCell', $row), ';', '"', '');
}
fclose($fp);

echo json_encode([
    'endpoint' => '/products/search + /products/{id}',
    'candidatos_encontrados' => count($all),
    'candidatos_selecionados' => count($selected),
    'meta' => 10,
    'categorias' => array_count_values(array_column($selected, 'category')),
    'consultas_com_pendencia' => count($errors),
    'arquivo' => 'dist/modavo-candidatos-joias.csv',
    'importacao_ou_publicacao' => false,
], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT) . PHP_EOL;
