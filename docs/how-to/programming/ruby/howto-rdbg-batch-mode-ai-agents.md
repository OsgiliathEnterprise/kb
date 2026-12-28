---
title: Debug Ruby with rdbg batch mode for AI agents
diataxis: How-to Guide
domain: programming
topic: ruby
source: TheNewStack
source_url: https://thenewstack.io/ruby-ai-agent-debugger/
date: '2026-12-28'
keywords:
- knowledge-base
- ruby
- programming
- how-to
---
# Debug Ruby with rdbg batch mode for AI agents

## Goal

Run Ruby code under `rdbg` without a TTY or interactive console, so an AI agent or CI script can inspect breakpoints and log values without hanging.

## Requirements

- Install the `debug` gem 1.12.0 or newer; the gem supports MRI Ruby 2.7 and later. Ruby 4.1.0 also includes these debugger options.
- Check the installed options with `rdbg --help` and `rdbg --version`.

```shell
gem install debug
rdbg --version
```

## Procedure

1. **Log values without editing the source.** Use `--break` with a `log:` message. `{expr}` is replaced by the Ruby value, and the program runs to its end.

   ```shell
   rdbg --batch --break "target.rb:2 log: sum={sum} x={x}" target.rb
   ```

   Debugger output is prefixed with `DEBUGGER`, making it distinguishable from program output.

2. **Stop at a breakpoint, inspect state, then quit.** `pre:` supplies commands to run at the stop.

   ```shell
   rdbg --batch --break "target.rb:2 pre: info locals" target.rb
   ```

   To stop when an exception is raised, use `--catch`:

   ```shell
   rdbg --batch --catch "RuntimeError pre: bt 3" target.rb
   ```

3. **Debug a test file directly.** `rake test` starts tests in a child process, so `rdbg -c -- rake test` can leave breakpoints pending and produce no log output. Run the test file under `rdbg` instead:

   ```shell
   bundle exec rdbg --batch --break "lib/foo.rb:10 log: x={x}" -- -Ilib -Itest test/foo_test.rb
   ```

4. **Use the same options without the `rdbg` wrapper.** For a program that loads `debug`, set `RUBY_DEBUG_OPT`:

   ```shell
   RUBY_DEBUG_OPT="--batch --break 'target.rb:2 log: x={x}'" ruby -rdebug target.rb
   ```

## Caveats

- `--batch` never waits for console input. Where the debugger would wait, it consumes the next `-e` command and quits when none remain; confirmation questions take their default answers.
- If the debugger quits at a stop, a plain script can exit with status 0 even though the requested code never ran. Check debugger output as well as the process exit status.
- `(pending)` means the breakpoint's file or method has not been loaded yet. Relative breakpoint files are looked up from the current directory and then `$LOAD_PATH`.
- Batch mode applies to the local console. With a remote console (`rdbg -O`), `--batch` is ignored with a warning.

## References

- [The New Stack: AI agent debugging and Ruby 4.1](https://thenewstack.io/ruby-ai-agent-debugger/) — RSS source article
- [Ruby 4.1.0 release announcement](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/) — official release and debugger summary
- [ruby/debug v1.12.0 README: batch mode](https://github.com/ruby/debug/tree/v1.12.0#batch-mode-especially-for-ai-agents) — authoritative command syntax and exit-status behavior
- [ruby/debug PR #1230](https://github.com/ruby/debug/pull/1230) — introduction of `--break`, `--catch`, and `--batch`
- [Related Ruby 4.1 overview](../../../explanations/programming/ruby/explanation-ruby-4-1-zjit-ractors-core-apis.md)
