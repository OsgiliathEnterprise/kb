---
title: Makefiles as a Project Command Index
diataxis: Tutorial
domain: data-engineering
topic: CommandLine-DataScience
source: DEV.to Tech News
source_url: https://dev.to/appexuk/makefiles-for-people-who-keep-forgetting-their-build-commands-4104
date: '2026-12-27'
keywords:
- knowledge-base
- CommandLine-DataScience
- data-engineering
- tutorials
---
# Makefiles as a Project Command Index

A Makefile records the commands a project actually needs, under short target names. Instead of remembering `npm run dev`, a long compiler invocation, or a test command, run `make run`, `make test`, or `make clean`.

## 1. Learn the rule shape

```make
target: prerequisites
	recipe line 1
	recipe line 2
```

- `target` is usually a file to produce or a named action such as `test`.
- `prerequisites` are files or other targets that must be built first.
- Each recipe line is shell commands and must begin with a real **Tab**, not spaces.

Make skips a file target when the output is newer than its prerequisites. Non-file actions such as `clean` and `test` should be declared phony:

```make
.PHONY: all run test lint clean
```

## 2. Use variables for compiler settings

GNU make provides three useful assignment forms:

```make
CC      ?= gcc
CFLAGS  := -Wall -Wextra -O2
SOURCES := main.c utils.c
```

- `=` is recursive expansion when the variable is used.
- `:=` is immediate expansion when the line is read.
- `?=` sets the value only if it is not already defined.

Override settings without editing the file:

```bash
make CC=clang CFLAGS="-g -O0"
```

A small C build can then be expressed as:

```make
app: main.o utils.o
	$(CC) $(CFLAGS) -o app main.o utils.o

main.o: main.c
	$(CC) $(CFLAGS) -c main.c

utils.o: utils.c
	$(CC) $(CFLAGS) -c utils.c

clean:
	rm -f app main.o utils.o

.PHONY: clean
```

## 3. Wrap language-specific commands

For a Node project, a reusable target layout might be:

```make
install:
	npm ci

dev: install
	npm run dev

build: install
	npm run build

test: install
	npm test

clean:
	rm -rf node_modules dist

.PHONY: install dev build test clean
```

For Python, a virtual-environment file target can install dependencies only when `requirements.txt` changes. Use `$(VENV)/bin/python` and `$(VENV)/bin/pip` rather than assuming the system interpreter.

## 4. Handle cross-platform differences

GNU make is available on Linux and can be installed as `gmake` on macOS. Windows users commonly use WSL, Git Bash/MinGW, or Microsoft `nmake`; `nmake` does not support all GNU features such as `:=`.

GNU make sets `OS` to `Windows_NT` on Windows. A portable cleanup rule can select the command and executable suffix:

```make
ifeq ($(OS),Windows_NT)
RM := del /Q
EXE := .exe
else
RM := rm -f
EXE :=
endif

clean:
	$(RM) app$(EXE) *.o

.PHONY: clean
```

## 5. Verify before running

Useful GNU make flags include:

```bash
make -n                 # print commands without executing them
make -C ./src           # read the Makefile in another directory
make -f tools.mk        # use another makefile
make --always-make      # ignore timestamp-based skipping
make -j$(nproc)         # parallel build on Linux
```

Additional gotchas:

- Every recipe line starts a new shell; export or chain variables explicitly, and use `$$` for shell variables such as `$$(pwd)`.
- Use order-only prerequisites (`| build_dir`) when a directory must exist without forcing rebuilds.
- `.DELETE_ON_ERROR:` removes a partially written target after a failed recipe.
- Keep recipes idempotent: `rm -f`, `mkdir -p`, and `npm ci` are safer than commands that assume a clean state.

Make is a poor fit for advanced scripting or complex data-dependent task graphs. Tools such as Just, Mage, Bazel, or Pants are better when the build needs those capabilities.

## References

- [Makefiles for People Who Keep Forgetting Their Build Commands](https://dev.to/appexuk/makefiles-for-people-who-keep-forgetting-their-build-commands-4104)
- [GNU make manual](https://www.gnu.org/software/make/manual/make.html)
