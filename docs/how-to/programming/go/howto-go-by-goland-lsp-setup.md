---
title: How to Configure Go by GoLand in a VS Code-Based Editor
diataxis: How-to Guide
domain: programming
topic: go
source: Developpez
source_url: https://jetbrains.developpez.com/actu/390542/L-intelligence-de-GoLand-l-EDI-JetBrains-concu-pour-Go-est-disponible-dans-Cursor-et-VS-Code-permettant-d-utiliser-des-fonctionnalites-propres-au-langage-independamment-de-l-EDI/
date: 2026-12-28
keywords:
- knowledge-base
- go
- programming
- how-to
---
# How to Configure Go by GoLand in a VS Code-Based Editor

The Developpez article announces Go by GoLand for VS Code-based editors. JetBrains' official documentation confirms the architecture: an LSP server runs in the background, builds a model of imported Go modules, and provides navigation, inspections, refactoring, formatting, and test integration. The current About page also says that users of an older preview should install a newer preview build, so installation instructions should be checked rather than copied from a version-bump announcement.

## Setup procedure

1. Install the current Go by GoLand preview extension in the editor and open a repository containing `go.mod` or `go.work` files.
2. Ensure the Go toolchain is available. By default the language server tries `go` on `PATH`; if that fails it checks `GOROOT` and standard SDK locations. To select an SDK explicitly, set `go.goroot` in the workspace settings and restart the language server:

```json
{
  "go.goroot": "/usr/local/go"
}
```

   Use the absolute SDK root on the machine where the language server runs. The Status Bar shows the selected SDK and any build error.
3. Download dependencies when needed with `go mod download`. Import uses the Go toolchain and does not intentionally modify `go.mod` or `go.sum`; the documented default build-list command is `go list -m -json -e -mod=readonly all`.
4. For a `go.work` workspace, add a missing module with `go work use ./path/to/module`. The documentation notes that workspace detection looks for `go.work` files directly and does not take the `GOWORK` environment variable into account; do not assume `GOWORK=off` disables this detection.
5. Check the `Go by GoLand — Build output` channel if modules are skipped. A module error can make the whole workspace model incomplete even though import reports success.
6. Run tests from the editor or Testing view. Test debugging requires Delve; a launch configuration can be saved in `.vscode/launch.json` with `type: "go"`, `request: "launch"`, and `mode: "test"`.

[Excalidraw diagram: editor, LSP, Go workspace, and SDK](howto-go-by-goland-lsp-setup.svg)

## References

- [Go by GoLand in Cursor and VS Code (Developpez, original article; French)](https://jetbrains.developpez.com/actu/390542/L-intelligence-de-GoLand-l-EDI-JetBrains-concu-pour-Go-est-disponible-dans-Cursor-et-VS-Code-permettant-d-utiliser-des-fonctionnalites-propres-au-langage-independamment-de-l-EDI/)
- [JetBrains: About Go by GoLand](https://www.jetbrains.com/help/go-lsp/About-go-by-goland.html)
- [JetBrains: Go module import and SDK configuration](https://www.jetbrains.com/help/go-lsp/Go-project-import.html)
- [JetBrains: Go test integration](https://www.jetbrains.com/help/go-lsp/Go-run-tests.html)

The editor extension and Go toolchain were not installed or exercised in this research run.
