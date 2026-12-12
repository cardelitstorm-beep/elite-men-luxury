<?php
declare(strict_types=1);

/**
 * MODAVO — Descoberta inicial de joias masculinas no Mercado Livre.
 * Busca limitada a candidatos; link de afiliado e comissão exigem validação separada.
 *
 * Busca anúncios novos pela API oficial do Mercado Livre (MLB).
 * NÃO gera link de afiliado, NÃO confirma comissão e NÃO publica/importa.
 * Saída: CSV de candidatos para curadoria humana e geração posterior de link afiliado.
 *
 * Requer PHP 8.2+, ext-curl e MERCADOLIBRE_ACCESS_TOKEN no ambiente.
 */

const API_BASE = 'https://api.mercadolibre.com';
const SITE_ID = 'MLB';
const MIN_PRICE_BRL = 80.00;
const RESULTS_PER_QUERY = 50;
const TARGET_PER_CATEGORY = 2;

$searches = [
    'Cordões e correntes' => ['cordão masculino', 'corrente masculina'],
    'Anéis'               => ['anel masculino'],
    'Pulseiras'            => ['pulseira masculina'],
    'Braceletes'           => ['bracelete masculino'],
    'Pingentes'            => ['pingente masculino'],
];

function apiGet(string $path, string $token): array
{
    $url = API_BASE . $path;
    $ch = curl_init($url);
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_FOLLOWLOCATION => true,
        CURLOPT_CONNECTTIMEOUT => 15,
        CURLOPT_TIMEOUT => 30,
        CURLOPT_HTTPHEADER => [
            'Accept: application/json',
            'Authorization: Bearer ' . $token,
            'User-Agent: MODAVO-ProductDiscovery/1.0',
        ],
    ]);
    $body = curl_exec($ch);
    $status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $error = curl_error($ch);
    curl_close($ch);

    if ($body === false) {
        throw new RuntimeException('Falha de conexão com a API: ' . $error);
    }
    $data = json_decode($body, true);
    if ($status < 200 || $status >= 300 || !is_array($data)) {
        $message = is_array($data)
            ? (string)($data['message'] ?? $data['error'] ?? 'Resposta inválida')
            : trim(strip_tags(substr((string)$body, 0, 240)));
        if ($message === '') $message = 'A API recusou a solicitação sem fornecer detalhes.';
        if ($status === 403) $message .= ' Verifique autorização, validade do token e permissões da aplicação.';
        throw new RuntimeException("API Mercado Livre HTTP {$status}: {$message}");
    }
    return $data;
}

function csvCell(mixed $value): string
{
    if (is_bool($value)) return $value ? 'sim' : 'não';
    if ($value === null) return '';
    return trim((string)$value);
}

$token = trim((string)getenv('MERCADOLIBRE_ACCESS_TOKEN'));
if ($token === '') {
    fwrite(STDERR, "BLOQUEADO: segredo MERCADOLIBRE_ACCESS_TOKEN ausente. Nenhuma busca foi executada.\n");
    exit(2);
}
if (!extension_loaded('curl')) {
    fwrite(STDERR, "BLOQUEADO: extensão PHP cURL não está instalada.\n");
    exit(2);
}

$all = [];
$errors = [];
foreach ($searches as $category => $terms) {
    foreach ($terms as $term) {
        $path = '/sites/' . SITE_ID . '/search?' . http_build_query([
            'q' => $term,
            'condition' => 'new',
            'limit' => RESULTS_PER_QUERY,
        ]);
        try {
            $response = apiGet($path, $token);
            foreach (($response['results'] ?? []) as $item) {
                $itemId = (string)($item['id'] ?? '');
                $price = isset($item['price']) ? (float)$item['price'] : 0.0;
                $condition = (string)($item['condition'] ?? '');
                $status = (string)($item['status'] ?? '');
                if ($itemId === '' || $price < MIN_PRICE_BRL || $condition !== 'new') {
                    continue;
                }
                if ($status !== '' && $status !== 'active') {
                    continue;
                }
                if (isset($all[$itemId])) {
                    continue;
                }
                $seller = is_array($item['seller'] ?? null) ? $item['seller'] : [];
                $all[$itemId] = [
                    'category' => $category,
                    'search_term' => $term,
                    'item_id' => $itemId,
                    'title' => (string)($item['title'] ?? ''),
                    'price_brl' => number_format($price, 2, '.', ''),
                    'condition' => $condition,
                    'status' => $status,
                    'sold_quantity' => (int)($item['sold_quantity'] ?? 0),
                    'available_quantity' => (int)($item['available_quantity'] ?? 0),
                    'seller_id' => (string)($seller['id'] ?? ''),
                    'seller_nickname' => (string)($seller['nickname'] ?? ''),
                    'seller_power_status' => (string)($seller['power_seller_status'] ?? ''),
                    'permalink' => (string)($item['permalink'] ?? ''),
                    'image_url' => (string)($item['thumbnail'] ?? ''),
                    'affiliate_url' => '',
                    'commission_percent' => '',
                    'review_status' => 'AGUARDANDO_LINK_AFILIADO_E_COMISSAO',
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
foreach ($all as $candidate) {
    $byCategory[$candidate['category']][] = $candidate;
}
$selected = [];
foreach ($searches as $category => $_terms) {
    $items = $byCategory[$category] ?? [];
    usort($items, static function (array $a, array $b): int {
        return ($b['sold_quantity'] <=> $a['sold_quantity'])
            ?: ((float)$b['price_brl'] <=> (float)$a['price_brl']);
    });
    foreach (array_slice($items, 0, TARGET_PER_CATEGORY) as $item) {
        $selected[] = $item;
    }
}

if (count($selected) === 0) {
    fwrite(STDERR, "Nenhum candidato passou pelos filtros; arquivo de importação não será criado.\n");
    exit(1);
}

$outputDir = dirname(__DIR__) . '/dist';
if (!is_dir($outputDir) && !mkdir($outputDir, 0775, true) && !is_dir($outputDir)) {
    throw new RuntimeException('Não foi possível criar a pasta dist/.');
}
$outputPath = $outputDir . '/modavo-candidatos-joias.csv';
$fp = fopen($outputPath, 'wb');
if ($fp === false) {
    throw new RuntimeException('Não foi possível criar o CSV de candidatos.');
}
fwrite($fp, "\xEF\xBB\xBF");
$headers = [
    'Categoria', 'Termo de busca', 'MLB ID', 'Título', 'Preço BRL',
    'Condição', 'Status', 'Vendidos (indicador)', 'Quantidade disponível (faixa)',
    'Seller ID', 'Apelido do vendedor', 'Status MercadoLíder',
    'URL do anúncio (referência)', 'URL da imagem',
    'Link afiliado MODAVO (pendente)', 'Comissão % (pendente)', 'Situação',
];
fputcsv($fp, $headers, ';', '"', '');
foreach ($selected as $item) {
    $row = [
        $item['category'], $item['search_term'], $item['item_id'], $item['title'],
        $item['price_brl'], $item['condition'], $item['status'],
        $item['sold_quantity'], $item['available_quantity'], $item['seller_id'],
        $item['seller_nickname'], $item['seller_power_status'], $item['permalink'],
        $item['image_url'], $item['affiliate_url'], $item['commission_percent'],
        $item['review_status'],
    ];
    fputcsv($fp, array_map('csvCell', $row), ';', '"', '');
}
fclose($fp);

$summary = [
    'candidatos_encontrados' => count($all),
    'candidatos_selecionados' => count($selected),
    'meta' => 10,
    'categorias' => array_count_values(array_column($selected, 'category')),
    'consultas_com_pendencia' => count($errors),
    'arquivo' => 'dist/modavo-candidatos-joias.csv',
    'importacao_ou_publicacao' => false,
];
echo json_encode($summary, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT) . PHP_EOL;
