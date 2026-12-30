---
order: 8
title: Common Blood Errors and How to Fix Them (v0.0.26) · Blood Harbor
h1: Common Blood errors and how to fix them
description: Common Blood compiler errors and runtime traps explained with the exact messages from Blood v0.0.26: let mut, Some, :: paths, string concatenation, as casts, missing needs, unhandled failures, overflow, bounds and UTF-8 slices.
keyword: blood compiler error, blood language errors, blood trap, blood error messages
summary: The errors newcomers hit in Blood, the exact compiler message, and the fix.
cta: AGENTS.md Lite
cta_text: Want these rules in a file your coding agent reads?
packages: thrombin, core
tools: blood-docs-mcp
related: blood-hello-world, blood-vs-rust, blood-cheatsheet
---

# Common Blood errors and how to fix them

Blood's compiler usually names the fix in the error message. This page collects the errors people hit first, mostly habits carried over from Rust, Go or TypeScript, with the **exact message printed by Blood 0.0.26** and the fix.

## Compiler errors

| You wrote | Blood 0.0.26 says | Fix |
|---|---|---|
| `let mut n = 0` | `let mut` was removed; write `let` instead (locals are mutable until borrowed) | `let n = 0` |
| `Some(1)` | unbound_name: Some. Hint: `Some(x)` is `.Some(x)` | `.Some(1)` |
| `std::text::join(...)` | a path uses dots: `std.text.join` | Use dots |
| `import std.text` | Blood has no `import`: write a name's full path where you use it | `std.text.trim(s)` |
| `"a" + "b"` | `str` has no `+`: interpolate, `"${a}${b}"`, or append to an owned copy | Interpolate or `push` |
| `x as u8` | Blood has no `as` cast operator; use `.to_u8()` instead | `x.to_u8()` |
| `/* comment */` | Blood has no `/*` block comments; write each line as a `//` comment | `// comment` |
| `-> String` | `String` is `str` | `str` |
| `fn region()` | `region` is a keyword; use `r#region` to name it | Rename |
| `test "c"` next to `fn c` | duplicate_definition | Give the test a different name |

### Moving out of a borrowed parameter

~~~blood
pub fn k(v: Vec<u64>) -> Vec<u64> {
    let w = v
    w.push(1)
    w
}
~~~

~~~text
[access] rejected moved_read_param: cannot move out of read parameter `v`; parameter 1 is a read borrow
  hint: change parameter `v` to `move v: T` (and pass `move` at call sites), or pass `v.clone()` here
~~~

Parameters borrow by default. If the function needs to own the value, declare `move v: Vec<u64>`.

### Missing needs

~~~blood
pub fn m() -> str fails { std.sys.IoError } {
    std.sys.Fs.read_text("x.txt")
}
~~~

~~~text
[check] rejected service_wiring: this call needs `std.sys.Fs`, which the enclosing definition does not hold
  hint: add `needs { std.sys.Fs }` after the return type
~~~

Host access is declared. Add `needs { std.sys.Fs }` after the return type, or `provide` an implementation.

### Unhandled failures

~~~blood
pub fn n() -> u64 {
    let x = std.num.parse_u64("3")?
    x
}
~~~

~~~text
[check] rejected unhandled_failure: `std.Overflow` is not handled here — add `std.Overflow` to this function's `fails { ... }` clause
~~~

Either add `fails { std.Overflow, std.Malformed }` to the signature, handle it with `try/catch`, or use `?? fallback`. Inside a `test` block no `fails` clause is needed.

### Untyped literals

Sometimes a literal has no type from context:

~~~text
[check] rejected untyped_literal: the literal has no type from its slot: annotate the binding (`let n: u64 = 0`), suffix it (`1u64`), or type the field or parameter it fills
~~~

We hit this inside a string interpolation, `"${1 + 2}"`. Writing `"${1u64 + 2}"` fixed it.

### No project found

~~~text
error: no Blood workspace or package found in /tmp (no workspace.blood or package.blood)
~~~

`blood check`, `blood test` and `blood build` must run inside a project. Create one with `blood new`.

## Runtime traps

Native `blood test` prints `blood trap: <code>` and exits 1. Built programs exit 101 on traps.

| Trap | Cause | Fix |
|---|---|---|
| `integer_overflow` | `+`, `-` or `*` overflowed | Use a wider type, check first, or `@overflow(wrap)` where wrapping is intended |
| `division_by_zero` | Divisor is 0 | Check the divisor |
| `bounds_check` | `v[i]` past the end, e.g. index 5 for length 2 | Use `v.get(i)?` or check `i < v.len()` |
| `utf8_boundary` | `s[a..b]` cuts a multi-byte character, e.g. `"héllo"[0..2]` | Slice at a character boundary: `s.floor_char_boundary`, `s.chars()` |
| `assertion_failed` | An `assert` in a test was false | Read the printed values |

Integer conversions never trap: a value that does not fit wraps. Limit it first with `std.num.clamp` or `std.num.max`.

## Things Blood does not have yet

From `blood guide traps`:

- No imports: only prelude names are bare.
- No `dyn`, associated types or generic trait methods.
- No `String` or `Substring`: use `str` or `std.bytes.Bytes`.
- No `Map.iter()` or `Vec.iter()`: use `for`, `for_each`, `map`, `filter` or `fold`.

## See also

- [Blood error decoder](../../tools/blood-error-decoder/): paste an error and get the fix
- [Blood cheatsheet](../blood-cheatsheet/)
- [Blood vs Rust](../blood-vs-rust/)
- [Blood and AI coding agents](../blood-ai-coding-agents/)
- [thrombin](../../packages/thrombin/), a community package for structured error handling
