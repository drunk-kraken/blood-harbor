---
order: 10
title: Blood Cheatsheet: Syntax, Types, Errors and CLI (v0.0.25) · Blood Harbor
h1: Blood cheatsheet
description: A Blood programming language cheatsheet for v0.0.25: project commands, syntax, strings, collections, options, errors, ownership, effects, loops and tests, with examples tested on Blood 0.0.25.
keyword: blood cheatsheet, blood language syntax, blood cheat sheet
summary: Blood syntax, standard library and CLI on one page, with tested snippets.
cta: Everything Bundle
cta_text: Want printable cheat sheets and guides for Rust, Go and TypeScript developers?
packages: core, csv
tools: blood-snippets
related: blood-hello-world, blood-common-errors, blood-package-manager
---

# Blood cheatsheet

A one-page reference for Blood **v0.0.25**, the pre-alpha systems language from Anomaly. Every Blood snippet on this page is part of a test file whose tests pass on Blood 0.0.25.

## Command line

| Command | What it does |
|---|---|
| `blood new app` | Create a project (`--lib`, `--workspace`) |
| `blood check` | Type and ownership checks |
| `blood test` | Run tests (`-k SUB` filters, `--list` lists) |
| `blood run [-- args]` | Build and run the entry |
| `blood build -o ./app --release` | Build a binary |
| `blood lint` | Soundness, style and dead-code lints |
| `blood pkg add csv` | Add a dependency |
| `blood guide list` | List built-in guide topics |
| `blood map --sig` | Outline with signatures |
| `blood show name --sig` | Inspect one symbol |

## Project layout

~~~text
app/
  package.blood   Package { name: "app", entry: "app.main", deps: [...] }
  main.blood      namespace app ...
  AGENTS.md       notes for coding agents
~~~

## Basics

~~~blood
namespace app

pub fn greet(name: str) -> str {
    "Hello, $name!"
}
~~~

- No semicolons; a line break ends a statement.
- The last expression is the return value.
- Top-level items are `pub` or `priv`.
- No imports: write full paths such as `std.text.join`.
- Comments are `//` and `///`. There are no block comments.
- `let` is mutable by default. There is no `let mut`.

## Types

| Kind | Examples |
|---|---|
| Integers | `i8` ... `i64`, `u8` ... `u64` |
| Text | `str`, `std.bytes.Bytes` |
| Collections | `Vec<T>`, `Map<K, V>`, `Set<T>` |
| Optional | `Option<T>`: `.Some(x)`, `.None` |
| Conversion | `x.to_u64()`, `x.to_u8()` (no `as`) |

## Strings

~~~blood
let name = "kraken"
let s = "hello $name, ${1u64 + 2}"   // "hello kraken, 3"
let parts = "a,b,c".split(",")
std.text.join(parts, "-")            // "a-b-c"
let t = "  pad  ".trim()
let owned = t.clone()
owned.push("!")                     // "pad!"
~~~

Strings have no `+`. Interpolate, or `push` onto an owned copy.

## Collections and closures

~~~blood
let xs: Vec<u64> = [5, 3, 9, 1]
let big = xs.filter { x => x > 4 }
let doubled = xs.map { x => x * 2 }
let sum = xs.fold(0, { acc, x => acc + x })
let m = Map.new<str, u64>()
m.insert("a", 1)
assert m.get("a")? == 1
assert (m.get("zz") ?? 0) == 0
~~~

Closures use `{ x => ... }`, not `|x|`.

## Structs, enums and match

~~~blood
@derive(Copy)
pub struct Point { x: i64, y: i64 }

pub enum Shape { Dot, Circle { r: i64 }, Rect { w: i64, h: i64 } }

pub fn size(s: Shape) -> i64 {
    match s {
        Shape.Dot => 0,
        Shape.Circle { r } => 3 * r * r,
        Shape.Rect { w, h } if w == h => w * h,
        Shape.Rect { w, h } => w * h,
    }
}
~~~

## Options

~~~blood
pub fn first_even(v: Vec<u64>) -> Option<u64> {
    for x in v {
        if x % 2 == 0 {
            return .Some(x)
        }
    }
    .None
}

test "option" {
    let v: Vec<u64> = [1, 3, 4]
    if first_even(v) is .Some(x) {
        assert x == 4
    }
    assert (first_even([1, 3]) ?? 0) == 0
}
~~~

## Errors

~~~blood
pub enum ConfigError { Missing, BadNumber }

pub fn port_of(text: str) -> u64 fails { ConfigError } {
    let t = text.trim()
    if t.is_empty() {
        fail ConfigError.Missing
    }
    std.num.parse_u64(t) catch { _ => fail ConfigError.BadNumber }
}

pub fn port_or_default(text: str) -> u64 {
    port_of(text) ?? 8080
}
~~~

| Operator | Meaning |
|---|---|
| `?` | Pass the failure to the caller |
| `?? fallback` | Use a default value |
| `try { ... } catch { E => ... }` | Handle failures by case |

## Ownership

~~~blood
// borrows v: the caller keeps it
pub fn total(v: Vec<u64>) -> u64 {
    let sum: u64 = 0
    for x in v {
        sum += x
    }
    sum
}

pub fn bump(mut n: u64) {                  // borrows n mutably
    n += 1
}

pub fn with_extra(move v: Vec<u64>, x: u64) -> Vec<u64> { // takes v
    v.push(x)
    v
}

test "ownership" {
    let nums: Vec<u64> = [1, 2, 3]
    assert total(nums) == 6
    let n: u64 = 1
    bump(mut n)
    assert n == 2
    let more = with_extra(move nums, 4)
    assert more.len() == 4
}
~~~

## Effects

~~~blood
pub fn main() needs { std.sys.Stdio, std.sys.Env } fails { std.sys.IoError } {
    std.sys.Stdio.write_out("hi\n")?
}

test "files with memfs" {
    provide { std.sys.MemFs } {
        std.sys.write_text("notes.txt", "ahoy")?
        assert std.sys.Fs.read_text("notes.txt")? == "ahoy"
    }
}
~~~

## Loops

~~~blood
let acc = loop (i: u64 = 0, acc: u64 = 0) {
    if i == 5 {
        break acc
    }
    continue(i + 1, acc + i)
}
// acc == 10

let s: u64 = 0
for k in 1..=4 {
    s += k
}
// s == 10

let n: u64 = 3
while n > 0 {
    n -= 1
}
~~~

`break value` is the value of the loop. Stateful loops pass all state through `continue(...)`.

## JSON

~~~blood
let v = std.json.decode<std.json.Value>("{\"port\": 8080}")?
let port = v.get("port")?.as_u64() ?? 0
~~~

## See also

- [Blood hello world](../blood-hello-world/)
- [Common Blood errors](../blood-common-errors/)
- [Examples](../../examples/)
