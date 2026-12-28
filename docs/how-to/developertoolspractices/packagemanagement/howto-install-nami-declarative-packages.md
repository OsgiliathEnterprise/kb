---
title: Install nami and declare packages in user.nami
diataxis: How-to Guide
domain: developer-tools-practices
topic: package-management
source: HackerNews
source_url: https://namios.dev/#
date: '2026-12-26'
keywords:
- knowledge-base
- package-management
- developer-tools-practices
- how-to
---
# Install nami and declare packages in user.nami

nami is an alpha package manager with declarative packages, user/project configuration, generations, history, and rollback. The site describes Linux and macOS 14+ support; the latest release endpoint reports v0.47.0.

## Install safely

The documented install command is:

```bash
curl -fsSL https://namios.dev/install | sh
```

For a CLI-only installation, use `curl -fsSL https://namios.dev/install | sh -s -- --no-app` (or set `NAMI_NO_APP=1`). Because this pipes a remote script into a shell, a safer alternative is to download the release tarball and `SHA256SUMS` from the project's releases, verify the expected checksum, inspect the installer, and then execute it. The install documentation says release checksums are signed.

## Declare packages

Create `~/.config/nami/user.nami`:

```text
from nixpkgs import {
    firefox    ripgrep
}

user ada {
    packages {
        firefox
        ripgrep
    }

    aliases {
        ll "ls -l"
    }

    environment {
        EDITOR "hx"
    }
}
```

Apply and inspect the resulting generation:

```bash
nami apply
nami history
nami diff
```

Each change gets a generation and rollback is a symlink switch. `nami undo` rolls back the previous generation. Project-level `project.nami` can define package sets and commands such as `nami shell`, `nami run test`, and `nami up`; lockfiles pin package versions.

Validate declarations before applying them with `nami check user.nami`. The official language documentation lists undefined names, unused imports, unknown keys, and type errors as static checks.

## Caveats

nami is alpha software and is not a drop-in replacement for every Nix workflow. Test package declarations in a disposable environment first, especially on ARM and macOS. This procedure was not executed locally.

## References

- [nami home page and configuration examples](https://namios.dev/#)
- [nami language reference](https://namios.dev/language)
- [nami installation documentation](https://namios.dev/docs/nami/install)
- [nami latest release](https://namios.dev/releases/latest)
