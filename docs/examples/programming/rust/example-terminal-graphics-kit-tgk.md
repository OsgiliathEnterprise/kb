---
title: 'Terminal Graphics Kit: Rust Application with Native Graphics Surfaces'
diataxis: Example
domain: programming
topic: rust
source: HackerNews
source_url: https://www.tgk.dev/
date: '2026-12-30'
keywords:
- knowledge-base
- rust
- programming
- examples
---
# Terminal Graphics Kit: Rust Application with Native Graphics Surfaces

Terminal Graphics Kit (tgk) is a Rust library for terminal applications that need native full-screen graphics as well as terminal text. It can use a Ladybird browser renderer for web content or a `wgpu` GPU canvas without leaving the terminal application. The repository is public and licensed under **MIT**.

![Terminal Graphics Kit architecture](tgk-rendering-architecture.svg)

## Minimal application shape

The library exposes an `App` event loop, input handling, and pluggable renderers. A surface can be full-screen or regional, and rendering updates changed pixels while restoring terminal text when necessary. Add the library with `cargo add tgk`.

```rust
use tgk::ladybird::{LadybirdOptions, LadybirdRenderer};
use tgk::{App, DisplayMode, Options, Step, SurfaceOptions};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    // Load a page in tgk's out-of-process Ladybird renderer.
    let renderer = LadybirdRenderer::new(&LadybirdOptions::new())?;
    renderer.page().navigate("http://localhost:5173")?;

    // Show it full screen and send mouse and keyboard input to the page.
    let mut app = App::open(Options::default())?;
    app.add_surface(
        DisplayMode::Fullscreen { chrome_rows: 1 },
        SurfaceOptions::default().interactive(true),
        Some(Box::new(renderer)),
    )?;

    while !matches!(app.next(None)?, Step::Exit(_)) {}
    app.close()?;
    Ok(())
}
```

This is the article's complete Ladybird example; it was not compiled in this research run. The source also includes a `tgk_wgpu::{Gpu, GpuCanvas}` example that renders behind terminal text and redraws only when needed.

## Terminal and plugin integration

The project documents support for Ghostty, kitty, iTerm2, Rex, cmux, and Herdr, with additional support over SSH, inside tmux, and in terminals implementing the Terminal Graphics Protocol. Compatibility depends on the terminal and transport.

The optional Claude Code plugin requires **Claude Code 2.1.339 or newer** and a graphics-capable terminal. The project website shows `/plugin install terminal-graphics/tgk-claude`; the plugin repository's install instructions use `/plugin install tgk --marketplace terminal-graphics/tgk-claude`. Prebuilt plugin packages target macOS Apple silicon 15+ and Linux x86-64; other platforms require building `tg` from source and configuring its path.

Each plugin view runs in an isolated Ladybird browser session without the user's regular browser cookies or logins. The plugin says it collects no telemetry. It asks permission before showing a view unless the user enables **Show without asking** or allows the relevant tools.

## References

- [Original article and project introduction](https://www.tgk.dev/)
- [Terminal Graphics Kit repository](https://github.com/terminal-graphics/tgk)
- [Terminal compatibility notes](https://github.com/terminal-graphics/tgk/blob/main/docs/compatibility.md)
- [Claude Code plugin repository and install instructions](https://github.com/terminal-graphics/tgk-claude)
