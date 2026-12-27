---
title: Try JetBrains intellij-lsp.nvim for Java and Kotlin
diataxis: How-to Guide
domain: programming
topic: vim
source: Developpez
source_url: https://jetbrains.developpez.com/actu/390461/Un-cadeau-de-Noel-avant-l-heure-JetBrains-annonce-un-nouveau-plugin-Neovim-qui-offre-une-prise-en-charge-de-Java-et-Kotlin-notamment-les-fonctionnalites-intelligentes-de-l-EDI-JetBrains-IntelliJ-IDEA/
date: '2026-12-24'
keywords:
- knowledge-base
- vim
- programming
- how-to
---
# Try JetBrains intellij-lsp.nvim for Java and Kotlin

JetBrains announced `intellij-lsp.nvim`, an early-stage Neovim plugin providing Java and Kotlin language support through LSP, with optional DAP debugging. It requires Neovim 0.11 or later and a Java or Kotlin project.

The reported lazy.nvim configuration is:

```lua
{
  'JetBrains/intellij-lsp.nvim',
  dependencies = { 'mfussenegger/nvim-dap' }, -- optional: run and debug
  opts = {
    accept_eula = true, -- read EULA.txt in the downloaded bundle first
  },
}
```

Open a Java or Kotlin file and run:

```vim
:checkhealth intellij-lsp
```

Disable `jdtls` or `kotlin_lsp` for the same file types while testing, so two language servers do not compete. Maven, Gradle, and Bazel are detected automatically. The plugin provides completion, diagnostics, navigation, references, quick fixes, refactoring, type/call hierarchies, formatting, Git status/diff/log, and optional execution/debugging through `nvim-dap`.

Licensing needs separate attention: the plugin itself is Apache 2.0, but the downloaded JetBrains language server is a distinct product with its own license. The article reports a 30-day free trial followed by an IntelliJ IDEA Ultimate subscription requirement. Because the project is new, treat it as an experiment rather than a production dependency.

## Operational caveats

The repository describes the plugin as pre-alpha. The server bundle needs about 2 GB of free memory, more during Maven or Gradle imports. Load the plugin at startup rather than lazy-loading it for Java or Kotlin file types, because project import begins when Neovim starts in a project directory. First start asks for EULA acceptance, region, and data sharing; headless setups need `accept_eula = true`, and `:IntellijLspLicense` manages trial, account, activation-code, and license-server setup. Without a valid license, the server starts but answers no language requests. The consent options also accept a region (`africa`, `americas`, `apac`, `china`, `europe`, or `middle_east`) and a data-sharing mode (`full`, `anonymous`, or `none`).

## References

- [Developpez: JetBrains announces the Neovim plugin](https://jetbrains.developpez.com/actu/390461/Un-cadeau-de-Noel-avant-l-heure-JetBrains-annonce-un-nouveau-plugin-Neovim-qui-offre-une-prise-en-charge-de-Java-et-Kotlin-notamment-les-fonctionnalites-intelligentes-de-l-EDI-JetBrains-IntelliJ-IDEA/)
- [JetBrains repository and setup documentation](https://github.com/JetBrains/intellij-lsp.nvim)
