---
title: Add Custom Columns to the WordPress Posts List with Four Hooks
diataxis: How-to Guide
domain: programming
topic: php
source: DEV.to Tech News
source_url: https://dev.to/didurroy/add-custom-columns-to-the-wordpress-posts-list-with-four-hooks-41d
date: 2026-12-22
keywords:
- knowledge-base
- php
- programming
- how-to
---
# Add Custom Columns to the WordPress Posts List with Four Hooks

The WordPress Posts list can show a post ID and a computed word count without a database migration. Four hooks are enough: one to register the columns, one to render each cell, one to make a column sortable, and one to set its width. The source article reports testing with PHP 8.5; verify the hooks and escaping behavior on your target WordPress and PHP versions.

## 1. Register the columns

Save the following as `wp-content/mu-plugins/editorial-columns.php`, or place it in a small plugin. The array returned by `manage_post_posts_columns` controls both the keys and their display order.

```php
add_filter('manage_post_posts_columns', function ($columns) {
    unset($columns['tags'], $columns['comments']);

    $new = array();
    foreach ($columns as $key => $label) {
        if ($key === 'date') {
            $new['post_id'] = 'ID';
            $new['word_count'] = 'Words';
        }
        $new[$key] = $label;
    }
    return $new;
});
```

## 2. Render each cell

Use `manage_post_posts_custom_column` with accepted argument count `2`. The callback must **echo** the value; returning it leaves the cell empty.

```php
add_action('manage_post_posts_custom_column', function ($column, $post_id) {
    if ($column === 'post_id') {
        echo (int) $post_id;
    }
    if ($column === 'word_count') {
        $text = wp_strip_all_tags(get_post_field('post_content', $post_id));
        echo esc_html(number_format_i18n(str_word_count($text)));
    }
}, 10, 2);
```

The word count is calculated in PHP for every row. It is not a `wp_posts` column. PHP's `str_word_count()` uses locale-dependent alphabetic characters and **does not support multibyte locales**; for international content, use a Unicode-aware tokenizer. Cache counts or move the calculation off the request path if large lists make the per-row work noticeable.

## 3. Make only the ID column sortable

```php
add_filter('manage_edit-post_sortable_columns', function ($columns) {
    $columns['post_id'] = 'ID';
    return $columns;
});
```

`ID` exists in `wp_posts`, so `WP_Query` can order by it. Sorting by word count requires persisting the count, for example in post meta on `save_post`, and then configuring `meta_key` and `orderby` in `pre_get_posts`.

Notice the `edit-` prefix in `manage_edit-post_sortable_columns`; the other hooks use different screen names. This prefix mismatch is a common reason a visible column does not sort.

## 4. Set the widths

```php
add_action('admin_head-edit.php', function () {
    echo '<style>.column-post_id{width:6%}.column-word_count{width:8%}</style>';
});
```

WordPress adds a `column-{key}` class to each cell, so the CSS can target the new columns directly.

## Custom post types and operational cautions

For a custom post type, replace `post` in the hook names with the post type: for example, `manage_book_posts_columns`, `manage_book_posts_custom_column`, and `manage_edit-book_sortable_columns`.

This approach is reasonable for one or two fixed columns. It becomes harder to maintain when editors frequently reorder or configure columns; a settings screen plus stored preferences is then a better fit. Test on a staging site before enabling the must-use plugin on production.

**Source disclosure:** the original author discloses that they write with the team behind WP Adminify and promotes its Admin Columns module. Treat the tutorial as vendor-associated; the hook mechanics still need independent testing on your target WordPress and PHP versions.

## References

- [Original DEV.to article: Add custom columns to the WordPress Posts list with four hooks](https://dev.to/didurroy/add-custom-columns-to-the-wordpress-posts-list-with-four-hooks-41d)
- [WordPress: `manage_{$post_type}_posts_columns`](https://developer.wordpress.org/reference/hooks/manage_post_type_posts_columns/)
- [PHP: `str_word_count`](https://www.php.net/manual/en/function.str-word-count.php) — locale and multibyte limitations.
