---
order: 3
title: Blood vs Rust: Syntax, Ownership, Errors and Tooling Compared · Blood Harbor
h1: Blood vs Rust
description: Blood vs Rust compared on syntax, mutability, ownership, strings, errors, effects, testing and tooling, with Blood examples compiled and tested on Blood v0.0.26.
keyword: blood vs rust, blood programming language vs rust, blood language vs rust
summary: Where Blood looks like Rust, where Rust habits break, and what Blood does differently.
cta: Everything Bundle
cta_text: Moving from Rust? The bundle includes the Blood guide for Rust developers:
packages: core, verify
tools: blood-snippets
related: blood-vs-go, blood-vs-zig, blood-common-errors
---

# Blood vs Rust

"Blood vs Rust" is the comparison people search for most about the new Blood language, and Google suggests it directly. It makes sense: Blood is a systems language with ownership and no garbage collector, and its syntax looks close to Rust at first glance. This page compares the two on the points where that resemblance breaks down.

The Blood examples on this page compile and pass their tests on Blood **v0.0.26**. The Rust column describes stable Rust as commonly written. Blood is pre-alpha and changes between releases, so treat this as a snapshot.

## At a glance

| Topic | Rust | Blood v0.0.26 |
|---|---|---|
| Memory | Ownership and borrowing, checked by the compiler | Ownership and borrowing, checked by the compiler |
| Garbage collector | No | No |
| Mutable local | `let mut n = 0;` | `let n: u64 = 0` (locals are mutable by default) |
| Paths and imports | `use std::...`, `::` | No imports, dotted paths: `std.num.parse_u64` |
| Strings | `String` and `&str` | One `str`, plus `std.bytes.Bytes` for bytes |
| Concatenation | `format!`, `+`, `push_str` | No `+` on `str`: interpolate `"$a ${b}"` or `push` |
| Optional value | `Some(x)`, `None` | `.Some(x)`, `.None` |
| Errors | `Result<T, E>` returned, `?` | `fails { E }` in the signature, `fail`, `?`, `??` |
| Side effects | Implicit | Declared with `needs { ... }`, supplied with `provide` |
| Casts | `x as u64` | `x.to_u64()` |
| Statement end | `;` | Line break |
| Tests | `#[test]`, `cargo test` | `test "name" { ... }`, `blood test` |
| Packages | Cargo and crates.io | `blood pkg`, dependencies straight from Git, no central registry |

## Mutability

Rust makes you opt in to mutation:

~~~rust
let mut n: u64 = 0;
n += 1;
~~~

In Blood, `let mut` is rejected with *`let mut` was removed; write `let` instead (locals are mutable until borrowed)*:

~~~blood
let n: u64 = 0
n += 1
~~~

## Ownership at the call site

Both languages track ownership, but Blood writes the calling convention where the call happens. A parameter is borrowed by default. `mut` borrows it mutably and `move` takes ownership:

~~~blood
// borrows v: the caller keeps it
pub fn total(v: Vec<u64>) -> u64 {
    let sum: u64 = 0
    for x in v {
        sum += x
    }
    sum
}

// borrows n mutably
pub fn bump(mut n: u64) {
    n += 1
}

// takes ownership of v
pub fn with_extra(move v: Vec<u64>, x: u64) -> Vec<u64> {
    v.push(x)
    v
}

test "ownership" {
    let nums: Vec<u64> = [1, 2, 3]
    assert total(nums) == 6
    assert nums.len() == 3
    let n: u64 = 1
    bump(mut n)
    assert n == 2
    let more = with_extra(move nums, 4)
    assert more.len() == 4
}
~~~

Blood has no lifetime annotations. If you try to move out of a borrowed parameter, the compiler says so and suggests `move` or `.clone()`.

## Errors

Rust returns `Result` values. Blood declares failures in the signature and raises them with `fail`:

~~~blood
pub enum ConfigError { Missing, BadNumber }

pub fn port_of(text: str) -> u64 fails { ConfigError } {
    let t = text.trim()
    if t.is_empty() {
        fail ConfigError.Missing
    }
    let n = std.num.parse_u64(t) catch { _ => fail ConfigError.BadNumber }
    n
}

pub fn port_or_default(text: str) -> u64 {
    port_of(text) ?? 8080
}

test "errors" {
    assert port_of(" 3000 ")? == 3000
    assert port_or_default("") == 8080
    assert port_or_default("abc") == 8080
    let r = try { port_of("x")? } catch { ConfigError.BadNumber => 1, ConfigError.Missing => 2 }
    assert r == 1
}
~~~

`?` propagates, `??` gives a default, and `try { ... } catch { ... }` handles failures by case. Inside a `test` block, `?` simply fails the test.

## Effects: needs and provide

In Rust, any function can read a file. In Blood, a function that touches the host says so with `needs`, and tests can swap the implementation with `provide`:

~~~blood
test "files with memfs" {
    provide { std.sys.MemFs } {
        std.sys.write_text("notes.txt", "ahoy")?
        assert std.sys.Fs.read_text("notes.txt")? == "ahoy"
        assert std.sys.Fs.exists("notes.txt")?
    }
}
~~~

This test never touches the disk: `std.sys.MemFs` is an in-memory file system.

## Tooling

| Task | Rust | Blood |
|---|---|---|
| New project | `cargo new` | `blood new` |
| Check | `cargo check` | `blood check` |
| Test | `cargo test` | `blood test` |
| Lint | `cargo clippy` | `blood lint` (some fixes with `--fix`) |
| Format | `cargo fmt` | No formatter in the language server yet |
| Docs in the terminal | `cargo doc` | `blood guide`, `blood map --docs` |
| Language server | rust-analyzer | `blood lsp` (diagnostics, hover, go to definition; no completion yet) |

See [Blood editor and LSP setup](../blood-editor-lsp-setup/) for editor configuration.

## Which one should you use?

- **Rust** is mature, has a huge package ecosystem on crates.io, and is used in production everywhere.
- **Blood** is pre-alpha. Its pitch is fast compilation, explicit effects, and a large set of first-party libraries that ship with the compiler, from [HTTP](../../packages/http/) to [SQLite](../../packages/bsqlite/). Its own documentation warns that its cryptography and TLS packages are unaudited and not for production.

If you are exploring Blood from Rust, the practical risk is small syntax differences, not the ownership model. Keep [common Blood errors](../blood-common-errors/) open while you port code.

## See also

- [Blood vs Go](../blood-vs-go/)
- [Blood vs Zig](../blood-vs-zig/)
- [Blood cheatsheet](../blood-cheatsheet/)
