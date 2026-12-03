---
title: Building Zero-Login Printable Utilities in WordPress With Conditional Asset
  Loading and @media print
diataxis: Example
domain: developer-tools-practices
topic: browser-internals
source: DEV.to Tech News
source_url: https://dev.to/zhen_lin_48fd767bafcac458/how-i-built-4-zero-login-printable-utilities-using-native-media-print-css-4jeg
date: 2026-12-02
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- examples
---
# Building Zero-Login Printable Utilities in WordPress With Conditional Asset Loading and @media print

Working example of four browser utilities (meeting icebreaker generator, party-game finder + timeline, copier paper/packet calculator, escape-room cipher maker) shipped as **one WordPress plugin file** (`kitflow-free-tools.php`) with vanilla JavaScript and native CSS `@media print` — no server-side PDF pipeline, no framework, no build step, no login. The four engineering patterns below are the load-bearing parts.

## Pattern 1 — Conditional asset loading by shortcode

Tool CSS is only enqueued on pages that actually embed a tool. The `wp_enqueue_scripts` hook inspects `$post->post_content` with `has_shortcode()` against the registered shortcodes before registering the inline stylesheet:

```php
add_action('wp_enqueue_scripts', function () {
    if (!is_singular()) {
        return;
    }
    global $post;
    if (!$post || empty($post->post_content)) {
        return;
    }
    $tags = [
        'kitflow_tool_icebreaker_generator',
        'kitflow_tool_game_picker',
        'kitflow_tool_print_calculator',
        'kitflow_tool_cipher_maker',
    ];
    $active = false;
    foreach ($tags as $t) {
        if (has_shortcode($post->post_content, $t)) {
            $active = true;
            break;
        }
    }
    if (!$active) {
        return;
    }

    wp_register_style('kitflow-free-tools', false, [], '1.0.0');
    wp_enqueue_style('kitflow-free-tools');
    wp_add_inline_style('kitflow-free-tools', kfs_free_tools_css());
});
```

Each shortcode outputs self-contained HTML plus a small scoped IIFE `<script>` block — zero external API calls, zero cookies.

## Pattern 2 — Stripping screen chrome and ink-heavy fills with `@media print`

On screen the widgets use warm paper cards (`#f7f5f0`), navy headings (`#1b365d`), terracotta buttons (`#c86d51`), and soft drop shadows. On paper every one of those choices hurts readability or wastes toner. The exact print block:

```css
@media print {
  header, footer, nav, .site-header, .site-footer,
  .kfs-tool-actions, .kfs-tool-controls, .kfs-tool-no-print {
    display: none !important;
  }
  .kfs-tool-wrap {
    border: 1.5px solid #222 !important;
    box-shadow: none !important;
    background: #ffffff !important;
    padding: 14px !important;
  }
  .kfs-tool-card, .kfs-tool-stat, .kfs-tool-codebox, .kfs-tool-table th {
    background: #ffffff !important;
    border-color: #666 !important;
    color: #000000 !important;
  }
  .kfs-tool-title, .kfs-tool-cipher-out, .kfs-tool-stat-num {
    color: #000000 !important;
  }
}
```

Three print-room lessons from real deployment:

- **Hide controls and buttons together**: the dropdowns/inputs (`.kfs-tool-controls`) and action buttons (`.kfs-tool-actions`) disappear when `window.print()` fires, leaving only the output sheet.
- **Force `#ffffff` fills and `#000000` ink**: even light off-whites like `#f7f5f0` get dithered into halftone dots by monochrome laser printers. Pure white keeps card edges and cipher cells crisp.
- **Drop `box-shadow`**: print engines rasterize CSS shadows into grainy gray borders. A solid `1.5px solid #222` outer frame avoids that entirely.

## Pattern 3 — Hiding the host answer key automatically on print

The classic DIY puzzle-maker bug: printing the answer key on the same sheet you hand to players. Tag the answer card with a `.kfs-tool-no-print` utility class — visible while configuring on screen, gone the moment Print fires:

```html
<div class="kfs-tool-card kfs-tool-no-print" style="margin-top:14px;">
  <span class="kfs-tool-badge">HOST ANSWER KEY (DO NOT HAND TO PLAYERS)</span>
  <p class="kfs-tool-prompt" id="kfs-cp-key">Solution: KEYVAULT (Caesar +3)</p>
</div>
```

The same class hides live status helper lines (e.g. "Showing 6 work-safe cards...") in other tools, so the printed sheet contains only the header and content grid.

## Pattern 4 — Practical client-side logic without framework overhead

All interactive logic is plain ES5/ES6 JavaScript with instant DOM updates:

- **Copier calculator**: total player packets (auto-adds 1 spare once you hit ≥ 4 teams), physical sheets for single-sided vs duplex, copier minutes by PPM (20/40/65), pen counts.
- **Cipher maker**: strips non-letters (`/[^A-Z ]/g`), clamps Caesar shifts to `1–25`, computes Atbash via `25 - idx` (the A↔Z mirror), maps `idx + 1` for A1Z26, and rebuilds the horizontal 26-column lookup strip on every `input`/`change` event.

## Reusable checklist for printable web tools

1. Load tool assets only where a shortcode is present (`has_shortcode()` guard in `wp_enqueue_scripts`).
2. Keep each tool self-contained: scoped IIFE, no external calls, no cookies, no build step.
3. In `@media print`: hide nav/controls/actions, force pure `#ffffff` + `#000`, replace shadows with solid borders.
4. Use a `.no-print` utility class for anything that must never reach paper (answer keys, status lines).
5. Trigger printing with plain `window.print()` — the browser's built-in Save-as-PDF is the PDF pipeline.

## References

- [DEV.to: How I Built 4 Zero-Login Printable Utilities Using Native @media print CSS (source article)](https://dev.to/zhen_lin_48fd767bafcac458/how-i-built-4-zero-login-printable-utilities-using-native-media-print-css-4jeg)
- [KitFlow Studio Free Resources — the live tools](https://kitflowstudio.com/free-resources/)
- Related: [Generate PDFs With window.print() and a Print Stylesheet Instead of a PDF Library](../../../how-to/developertoolspractices/browserinternals/howto-generate-pdf-without-server-side-library.md)
