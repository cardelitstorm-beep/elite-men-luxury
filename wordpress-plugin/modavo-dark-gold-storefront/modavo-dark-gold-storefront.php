<?php
/**
 * Plugin Name: MODAVO — Dark Gold Storefront
 * Description: Vitrine responsiva premium para MODAVO, integrada ao catálogo PAP Afiliados Pro.
 * Version: 0.1.3
 * Author: MODAVO
 * Text Domain: modavo-dark-gold
 */
if (!defined('ABSPATH')) { exit; }

final class MODAVO_Dark_Gold_Storefront {
    const VERSION = '0.1.3';
    const OPTION_AMBASSADOR = 'modavo_dark_gold_ambassador_id';

    public static function init() {
        add_shortcode('modavo_home', array(__CLASS__, 'render_home'));
        add_shortcode('modavo_vitrine', array(__CLASS__, 'render_vitrine'));
        add_action('wp_enqueue_scripts', array(__CLASS__, 'register_assets'));
        add_action('admin_menu', array(__CLASS__, 'admin_menu'));
        add_action('admin_init', array(__CLASS__, 'register_settings'));
    }

    public static function register_assets() {
        $url = plugin_dir_url(__FILE__);
        wp_register_style('modavo-dark-gold', $url . 'assets/css/storefront.css', array(), self::VERSION);
        wp_register_script('modavo-dark-gold', $url . 'assets/js/storefront.js', array(), self::VERSION, true);
    }

    private static function assets() {
        wp_enqueue_style('modavo-dark-gold');
        wp_enqueue_script('modavo-dark-gold');
    }

    public static function admin_menu() {
        add_options_page(
            'MODAVO Dark Gold',
            'MODAVO Dark Gold',
            'manage_options',
            'modavo-dark-gold',
            array(__CLASS__, 'settings_page')
        );
    }

    public static function register_settings() {
        register_setting('modavo_dark_gold_settings', self::OPTION_AMBASSADOR, array(
            'type' => 'integer',
            'sanitize_callback' => 'absint',
            'default' => 0
        ));
        add_settings_section('modavo_dark_gold_brand', 'Identidade visual', function() {
            echo '<p>Selecione na Biblioteca de Mídia a imagem oficial do Embaixador MODAVO. A imagem não é copiada nem inventada pelo plugin.</p>';
        }, 'modavo-dark-gold');
        add_settings_field(self::OPTION_AMBASSADOR, 'ID da imagem do Embaixador', function() {
            printf(
                '<input type="number" min="0" step="1" name="%1$s" value="%2$d" class="regular-text"><p class="description">Abra Mídia → Biblioteca, edite a imagem e copie o ID do anexo.</p>',
                esc_attr(self::OPTION_AMBASSADOR),
                absint(get_option(self::OPTION_AMBASSADOR, 0))
            );
        }, 'modavo-dark-gold', 'modavo_dark_gold_brand');
    }

    public static function settings_page() {
        if (!current_user_can('manage_options')) { return; }
        echo '<div class="wrap"><h1>MODAVO — Dark Gold Storefront</h1><form method="post" action="options.php">';
        settings_fields('modavo_dark_gold_settings');
        do_settings_sections('modavo-dark-gold');
        submit_button('Salvar identidade');
        echo '</form><p>Use o shortcode <code>[modavo_home]</code> em uma página Elementor. Para uma vitrine isolada: <code>[modavo_vitrine categoria="aneis" limite="8"]</code>.</p></div>';
    }

    private static function categories() {
        if (!taxonomy_exists('papafpro_category')) { return array(); }
        $terms = get_terms(array('taxonomy' => 'papafpro_category', 'hide_empty' => true));
        return is_wp_error($terms) ? array() : $terms;
    }

    private static function product_url($post_id) {
        $keys = array('_modavo_affiliate_url', 'modavo_affiliate_url', '_papafpro_affiliate_url', 'papafpro_affiliate_url');
        foreach ($keys as $key) {
            $value = get_post_meta($post_id, $key, true);
            if (is_string($value) && wp_http_validate_url($value)) { return esc_url($value); }
        }
        $content = (string) get_post_field('post_content', $post_id);
        if (preg_match('/MODAVO_AFILIADO:\s*(https:\/\/[^\s<]+)/i', $content, $m)) {
            return esc_url(trim($m[1], "\"' "));
        }
        if (preg_match('/href=["\'](https:\/\/[^"\']+)["\']/i', $content, $m)) {
            return esc_url($m[1]);
        }
        return '';
    }

    private static function product_title($post_id) {
        $title = trim(wp_strip_all_tags((string) get_the_title($post_id)));
        $title = preg_replace('/\\s*[-–—]\\s*R\\$\\s*[\\d.,]+\\s*$/u', '', $title);
        $title = preg_replace('/\\s+no Mercado Livre\\.?$/iu', '', $title);
        return trim($title);
    }

    private static function product_description($post_id) {
        $content = (string) get_post_field('post_content', $post_id);
        $description = '';
        if (preg_match_all('/<p\\b[^>]*>(.*?)<\\/p>/is', $content, $matches)) {
            foreach ($matches[1] as $candidate) {
                $candidate = trim(html_entity_decode(wp_strip_all_tags($candidate), ENT_QUOTES | ENT_HTML5, 'UTF-8'));
                if ($candidate === '' || preg_match('/olha o que eu encontrei|rascunho em revisão|oferta de afiliado|confira no anúncio|preço e disponibilidade podem mudar/i', $candidate)) {
                    continue;
                }
                $description = $candidate;
                break;
            }
        }
        if ($description === '') {
            $excerpt = trim(html_entity_decode(wp_strip_all_tags((string) get_the_excerpt($post_id)), ENT_QUOTES | ENT_HTML5, 'UTF-8'));
            $excerpt = preg_replace('/^Olha o que eu encontrei!\\s*/iu', '', $excerpt);
            $excerpt = preg_replace('/\\s+no Mercado Livre\\.?$/iu', '', $excerpt);
            if (!preg_match('/rascunho em revisão|preço e disponibilidade podem mudar/i', $excerpt)) {
                $description = $excerpt;
            }
        }
        return $description ? wp_trim_words($description, 18) : '';
    }

    private static function product_price($post_id) {
        $keys = array('_modavo_price', 'modavo_price', '_papafpro_price', 'papafpro_price', '_price');
        foreach ($keys as $key) {
            $value = get_post_meta($post_id, $key, true);
            if ($value !== '' && is_numeric(str_replace(',', '.', (string) $value))) {
                return 'R$ ' . number_format((float) str_replace(',', '.', (string) $value), 2, ',', '.');
            }
        }
        return '';
    }

    private static function product_card($post_id) {
        $image = get_the_post_thumbnail($post_id, 'large', array('class' => 'modavo-product-image', 'loading' => 'lazy'));
        $url = self::product_url($post_id);
        $full_image = get_the_post_thumbnail_url($post_id, 'full');
        if (!$image || !$url) { return ''; }
        $title = self::product_title($post_id);
        $description = self::product_description($post_id);
        $price = self::product_price($post_id);
        $terms = get_the_terms($post_id, 'papafpro_category');
        $slugs = array();
        if ($terms && !is_wp_error($terms)) {
            foreach ($terms as $term) { $slugs[] = $term->slug; }
        }
        $rating = get_post_meta($post_id, '_modavo_rating', true);
        $sales = get_post_meta($post_id, '_modavo_sales_count', true);
        ob_start(); ?>
        <article class="modavo-product-card" data-category="<?php echo esc_attr(implode(' ', $slugs)); ?>" data-search="<?php echo esc_attr(function_exists('mb_strtolower') ? mb_strtolower($title . ' ' . $description) : strtolower($title . ' ' . $description)); ?>">
            <div class="modavo-product-photo">
                <a class="modavo-product-image-link" href="<?php echo esc_url($url); ?>" target="_blank" rel="nofollow sponsored noopener" aria-label="<?php echo esc_attr('Ver oferta de ' . $title); ?>"><?php echo $image; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?></a>
                <button class="modavo-product-zoom" type="button" data-full-image="<?php echo esc_url($full_image); ?>" aria-label="<?php echo esc_attr(sprintf('Ampliar foto de %s', $title)); ?>">⌕</button><span class="modavo-photo-shade"></span>
            </div>
            <div class="modavo-product-info">
                <?php if ($rating !== '' && is_numeric($rating)) : ?><span class="modavo-rating" aria-label="Avaliação <?php echo esc_attr($rating); ?> de 5">★ <?php echo esc_html(number_format((float) $rating, 1, ',', '.')); ?></span><?php endif; ?>
                <h3><?php echo esc_html($title); ?></h3>
                <?php if ($description) : ?><p><?php echo esc_html($description); ?></p><?php endif; ?>
                <div class="modavo-product-bottom">
                    <a class="modavo-buy" href="<?php echo esc_url($url); ?>" target="_blank" rel="nofollow sponsored noopener">COMPRE JÁ <span aria-hidden="true">↗</span></a>
                    <?php if ($price) : ?><strong class="modavo-price"><?php echo esc_html($price); ?></strong><?php else : ?><small class="modavo-price-note">Consulte o preço atualizado no anúncio.</small><?php endif; ?>
                </div>
                <?php if ($sales !== '' && is_numeric($sales)) : ?><small class="modavo-sales"><?php echo esc_html(number_format_i18n((int) $sales)); ?> vendidos</small><?php endif; ?>
            </div>
        </article>
        <?php return ob_get_clean();
    }

    private static function query_products($args = array()) {
        $defaults = array(
            'post_type' => 'papafpro_product',
            'post_status' => 'publish',
            'posts_per_page' => 8,
            'orderby' => 'date',
            'order' => 'DESC',
            'no_found_rows' => true
        );
        $category_filter = isset($_GET['categoria']) ? sanitize_title(wp_unslash($_GET['categoria'])) : '';
        if ($category_filter && taxonomy_exists('papafpro_category')) {
            $filter = array(
                'taxonomy' => 'papafpro_category',
                'field' => 'slug',
                'terms' => $category_filter
            );
            if (!empty($args['tax_query'])) {
                $args['tax_query'] = array('relation' => 'AND', $args['tax_query'], $filter);
            } else {
                $args['tax_query'] = array($filter);
            }
        }
        return new WP_Query(wp_parse_args($args, $defaults));
    }

    public static function render_vitrine($atts) {
        self::assets();
        $atts = shortcode_atts(array('categoria' => '', 'limite' => 8, 'titulo' => 'Escolhas MODAVO'), $atts, 'modavo_vitrine');
        $args = array('posts_per_page' => max(1, min(24, absint($atts['limite']))));
        if ($atts['categoria'] && taxonomy_exists('papafpro_category')) {
            $args['tax_query'] = array(array(
                'taxonomy' => 'papafpro_category',
                'field' => 'slug',
                'terms' => sanitize_title($atts['categoria'])
            ));
        }
        $query = self::query_products($args);
        ob_start(); ?>
        <section class="modavo-section modavo-vitrine">
            <div class="modavo-section-heading"><span class="modavo-kicker">CURADORIA MODAVO</span><h2><?php echo esc_html($atts['titulo']); ?></h2><span class="modavo-heading-rule"></span></div>
            <div class="modavo-product-grid">
                <?php if ($query->have_posts()) : while ($query->have_posts()) : $query->the_post(); echo self::product_card(get_the_ID()); endwhile; else : ?>
                    <p class="modavo-empty">Estamos preparando novas escolhas para esta coleção.</p>
                <?php endif; wp_reset_postdata(); ?>
            </div>
        </section>
        <?php return ob_get_clean();
    }

    public static function render_home() {
        self::assets();
        $logo = get_custom_logo();
        $ambassador_id = absint(get_option(self::OPTION_AMBASSADOR, 0));
        $ambassador = $ambassador_id ? wp_get_attachment_image($ambassador_id, 'large', false, array('class' => 'modavo-ambassador-image', 'loading' => 'eager')) : '';
        $categories = self::categories();
        $featured = self::query_products(array(
            'posts_per_page' => 8,
            'meta_query' => array(array('key' => '_modavo_featured', 'value' => '1', 'compare' => '='))
        ));
        $latest = self::query_products(array('posts_per_page' => 24));
        $best = self::query_products(array(
            'posts_per_page' => 8,
            'meta_key' => '_modavo_sales_count',
            'orderby' => 'meta_value_num',
            'order' => 'DESC',
            'meta_query' => array(array('key' => '_modavo_sales_count', 'compare' => 'EXISTS'))
        ));
        ob_start(); ?>
        <div class="modavo-storefront">
            <div class="modavo-topline"></div>
            <header class="modavo-header"><div class="modavo-header-inner">
                <div class="modavo-header-identity">
                    <a class="modavo-brand" href="<?php echo esc_url(home_url('/')); ?>" aria-label="MODAVO início">
                        <?php if ($logo) : echo $logo; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?>
                        <?php else : ?><span class="modavo-monogram">M</span><?php endif; ?>
                        <span class="modavo-brand-word">MODAVO<small>JOIAS & ACESSÓRIOS MASCULINOS</small></span>
                    </a>
                    <?php if ($ambassador) : ?><span class="modavo-header-ambassador" aria-label="Embaixador MODAVO"><?php echo $ambassador; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?></span><?php endif; ?>
                </div>
                <button class="modavo-menu-toggle" type="button" aria-expanded="false" aria-controls="modavo-navigation">MENU <span>☰</span></button>
                <nav class="modavo-navigation" id="modavo-navigation" aria-label="Navegação principal">
                    <a href="#modavo-categorias">CATEGORIAS</a><a href="#modavo-destaques">DESTAQUES</a><a href="#modavo-mais-vendidos">MAIS VENDIDOS</a><a href="#modavo-sobre">A MODAVO</a>
                </nav>
            </div></header>

            <main>
                <section class="modavo-hero">
                    <div class="modavo-hero-glow"></div>
                    <div class="modavo-hero-inner">
                        <div class="modavo-hero-copy">
                            <span class="modavo-kicker">PRESENÇA É UM DETALHE QUE MARCA</span>
                            <h1>O detalhe certo.<br><em>A presença inesquecível.</em></h1>
                            <p>Joias e acessórios masculinos escolhidos com critério para expressar personalidade, confiança e estilo.</p>
                            <a class="modavo-cta" href="#modavo-destaques">DESCUBRA A CURADORIA <span>↗</span></a>
                            <div class="modavo-hero-note"><span></span> UMA SELEÇÃO COM IDENTIDADE</div>
                        </div>
                        <div class="modavo-hero-products">
                            <?php
                            $hero_products = self::query_products(array('posts_per_page' => 4));
                            if ($hero_products->have_posts()) :
                                while ($hero_products->have_posts()) : $hero_products->the_post();
                                    $hero_image = get_the_post_thumbnail(get_the_ID(), 'large', array('class' => 'modavo-hero-product-image', 'loading' => 'eager'));
                                    if ($hero_image) : ?>
                                        <div class="modavo-hero-product"><?php echo $hero_image; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped ?><span><?php echo esc_html(get_the_title()); ?></span></div>
                                    <?php endif;
                                endwhile;
                                wp_reset_postdata();
                            else : ?>
                                <div class="modavo-hero-product-placeholder"><span>MODAVO</span><small>CURADORIA DE JOIAS MASCULINAS</small></div>
                            <?php endif; ?>
                        </div>
                    </div>
                    <div class="modavo-hero-bottomline"></div>
                </section>

                <div class="modavo-assurance"><span>CURADORIA COM CRITÉRIO</span><i></i><span>ESTILO COM PERSONALIDADE</span><i></i><span>COMPRA NO MERCADO LIVRE</span></div>

                <section class="modavo-section modavo-categories" id="modavo-categorias">
                    <div class="modavo-section-heading"><span class="modavo-kicker">ENCONTRE SEU ESTILO</span><h2>Escolhas que falam por você.</h2><span class="modavo-heading-rule"></span></div>
                    <div class="modavo-category-grid">
                        <?php
                        $icons = array('correntes-e-colares' => '⌁', 'pulseiras' => '◌', 'aneis' => '◎', 'kits' => '✧', 'pingentes-e-escapularios' => '✦');
                        if ($categories) : foreach ($categories as $category) :
                            $icon = isset($icons[$category->slug]) ? $icons[$category->slug] : '✧'; ?>
                            <a class="modavo-category-tile" href="<?php echo esc_url(add_query_arg('categoria', $category->slug, home_url('/'))); ?>"><span><?php echo esc_html($icon); ?></span><strong><?php echo esc_html($category->name); ?></strong><small>EXPLORAR COLEÇÃO ↗</small></a>
                        <?php endforeach; else : ?>
                            <p class="modavo-empty">As coleções serão exibidas assim que as categorias do PAP estiverem disponíveis.</p>
                        <?php endif; ?>
                    </div>
                </section>

                <?php if ($featured->have_posts()) : ?>
                <section class="modavo-section modavo-featured-section" id="modavo-destaques">
                    <div class="modavo-section-heading"><span class="modavo-kicker">SELEÇÃO ESPECIAL</span><h2>Destaques MODAVO</h2><span class="modavo-heading-rule"></span><p>Peças selecionadas para elevar o essencial.</p></div>
                    <div class="modavo-product-grid">
                        <?php while ($featured->have_posts()) : $featured->the_post(); echo self::product_card(get_the_ID()); endwhile; wp_reset_postdata(); ?>
                    </div>
                </section>
                <?php endif; ?>

                <?php if ($best->have_posts()) : ?>
                <section class="modavo-section modavo-best-section" id="modavo-mais-vendidos">
                    <div class="modavo-section-heading"><span class="modavo-kicker">POPULARIDADE COMPROVADA</span><h2>Mais vendidos</h2><span class="modavo-heading-rule"></span><p>Produtos ordenados por volume de vendas informado e validado.</p></div>
                    <div class="modavo-product-grid">
                        <?php while ($best->have_posts()) : $best->the_post(); echo self::product_card(get_the_ID()); endwhile; wp_reset_postdata(); ?>
                    </div>
                </section>
                <?php endif; ?>

                <section class="modavo-section modavo-new-section">
                    <div class="modavo-section-heading"><span class="modavo-kicker">NOVIDADES NA CURADORIA</span><h2>Novas escolhas</h2><span class="modavo-heading-rule"></span></div>
                    <div class="modavo-product-grid">
                        <?php if ($latest->have_posts()) : while ($latest->have_posts()) : $latest->the_post(); echo self::product_card(get_the_ID()); endwhile; else : ?><p class="modavo-empty">Novas escolhas serão apresentadas em breve.</p><?php endif; wp_reset_postdata(); ?>
                    </div>
                </section>

                <section class="modavo-brand-story" id="modavo-sobre">
                    <div class="modavo-story-mark">M</div><div><span class="modavo-kicker">ESSÊNCIA MODAVO</span><h2>Não é sobre excesso.<br><em>É sobre presença.</em></h2><p>Uma curadoria de joias e acessórios masculinos para quem entende que estilo está nos detalhes — e que cada escolha deve fazer sentido.</p></div>
                </section>
                <section class="modavo-disclosure"><p><strong>Transparência:</strong> a MODAVO é uma vitrine de curadoria e participa de programas de afiliados. Ao clicar em uma oferta, você será direcionado ao Mercado Livre para consultar condições, preço e disponibilidade e concluir sua compra. Podemos receber comissão por compras qualificadas, sem custo adicional para você.</p></section>
            </main>
            <footer class="modavo-footer"><a href="<?php echo esc_url(home_url('/')); ?>">MODAVO</a><span>ESTILO COM IDENTIDADE.</span><small>© <?php echo esc_html(wp_date('Y')); ?> MODAVO. Todos os direitos reservados.</small></footer>
        </div>
        <?php return ob_get_clean();
    }
}
MODAVO_Dark_Gold_Storefront::init();
