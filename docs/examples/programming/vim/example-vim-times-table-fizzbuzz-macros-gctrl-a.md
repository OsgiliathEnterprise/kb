---
title: A 9x9 Times Table and FizzBuzz From an Empty File — Vim Macros, Visual Blocks,
  and gCtrl-A
diataxis: Example
domain: programming
topic: vim
source: DEV.to Tech News
source_url: https://dev.to/hideyukimori/a-times-table-and-fizzbuzz-from-an-empty-file-in-a-few-vim-keystrokes-13f1
date: 2026-12-02
keywords:
- knowledge-base
- vim
- programming
- examples
---
# A 9x9 Times Table and FizzBuzz From an Empty File — Vim Macros, Visual Blocks, and gCtrl-A

Two complete programs built from a nearly empty file using only core Vim motions — no script, no plugin. The only numbers typed into the first file are zeros. Every sequence below also works in **Vim 9.1**. One catch: in gVim on Windows with `mswin.vim` loaded, `Ctrl-v` pastes and `Ctrl-a` selects all — use terminal Vim or `vim -u NONE`.

## Example 1 — a times table from zeros

Type a row of nine zeros, copy it, paste it eight times:

```vim
i0 0 0 0 0 0 0 0 0<Esc>yy8p
```

Now nine rows of zeros. For each column: move to it, select it down all nine rows with `Ctrl-v`, and add with a count. Start at the **rightmost** column and work left:

```vim
gg016l<C-v>8j9g<C-a>
gg014l<C-v>8j8g<C-a>
gg012l<C-v>8j7g<C-a>
gg010l<C-v>8j6g<C-a>
gg08l<C-v>8j5g<C-a>
gg06l<C-v>8j4g<C-a>
gg04l<C-v>8j3g<C-a>
gg02l<C-v>8j2g<C-a>
gg0<C-v>8jg<C-a>
```

Result:

```
1 2 3 4 5 6 7 8 9
2 4 6 8 10 12 14 16 18
3 6 9 12 15 18 21 24 27
...
9 18 27 36 45 54 63 72 81
```

**How it works.** `gg0` goes to the top-left; `16l` moves to the 9th zero (each "number + space" is two characters, so the count before `l` drops by 2 per column to the left). The key trick is **`g Ctrl-a`**: inside a visual-block selection it adds a *growing* amount down the selection — 1 to the first line, 2 to the second, and so on. A count sets the step: `9g<C-a>` adds 9, 18, 27… (the 9 column); a plain `g<C-a>` gives 1..9 (the first column).

**Why right-to-left?** A number that grows to two digits pushes everything to its *right*. Working from the right, the columns still waiting on the left haven't moved, so the counts 16, 14, 12… still land on them.

## Example 2 — FizzBuzz without dividing

Start from an empty file and a single `1`.

**1 to 100** — record a macro that copies the line and adds 1, play it 98 times:

```vim
i1<Esc>
qayyp<C-a>q
98@a
```

The first line plus the recording itself make two lines, so 98 more runs give 100.

**Fizz on every third line** — go to line 3, record "append Fizz, move down 3 lines", play it **exactly 32** times:

```vim
3GqbA Fizz<Esc>3jq
32@b
```

The recording handles line 3; the 32 runs handle 6, 9, …, 99. Use exactly 32: from line 99, `3j` stops on line 100 instead of failing, so a 33rd run would put a Fizz on 100.

**Buzz on every fifth line** — same idea from line 5; recording plus 19 runs covers 5, 10, …, 100:

```vim
5GqcA Buzz<Esc>5jq
19@c
```

**Clean up** — lines like 15 now read `15 Fizz Buzz`. Join the two words, then delete the number on every line that has a word after it:

```vim
:%s/z B/zB/
:%s/^[0-9]\+ //
```

The second substitute only matches a number *followed by a space*, so lines with just a number keep it. The rest become `Fizz`, `Buzz`, or `FizzBuzz` — all 100 lines correct, and nothing ever checks whether a number divides by 3 or 5. The macros just step through the lines at that interval.

## Takeaways

- **`g<C-a>` in a visual block** is an underused primitive: it turns "add an arithmetic sequence down a column" into one keystroke, which is exactly what a times table is.
- **Macro + count playback** (`32@b`) replaces loops; the exact count matters because Vim motions clamp at buffer end rather than failing — off-by-one in the repeat count corrupts the output silently.
- **Column order is a data-layout decision**: right-to-left editing avoids re-targeting coordinates as widths change — the same reasoning applies to any in-place column transformation.

## References

- [A Times Table and FizzBuzz From an Empty File, in a Few Vim Keystrokes (Hideyuki Mori, DEV.to)](https://dev.to/hideyukimori/a-times-table-and-fizzbuzz-from-an-empty-file-in-a-few-vim-keystrokes-13f1)
- [NeNe Nib — the Windows 11 editor used in the companion video](https://github.com/hideyukiMORI/nene-nib)
