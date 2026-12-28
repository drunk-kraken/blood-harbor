---
order: 4
title: Blood vs Go: Errors, Concurrency, Memory and Tooling · Blood Harbor
h1: Blood vs Go
description: Blood vs Go compared on memory management, types, error handling, effects, concurrency, packages and tooling, with Blood examples tested on Blood v0.0.25.
keyword: blood vs go, blood language vs go, blood programming language vs go
summary: How Blood differs from Go on memory, errors, effects, concurrency and tooling.
cta: Everything Bundle
cta_text: Coming from Go? The bundle includes the Blood guide for Go developers:
packages: http, core
tools: blood-deploy-templates
related: blood-vs-rust, blood-vs-zig, blood-package-manager
---

# Blood vs Go

Go and Blood aim at different points. Go is a mature, garbage-collected language built for servers and teams. Blood is a new pre-alpha systems language from Anomaly with ownership, no garbage collector, and explicit effects. This page compares them on the things you notice in the first hour.

The Blood examples here compile and pass their tests on Blood **v0.0.25**. The Go column describes current Go as commonly written.

## At a glance

| Topic | Go | Blood v0.0.25 |
|---|---|---|
| Memory | Garbage collector | Ownership and borrowing, no garbage collector |
| Compilation | Fast native builds, static binaries | Native builds through Clang, plus WebAssembly |
| Typing | Static, interfaces satisfied implicitly | Static, traits, enums with data, pattern matching |
| Errors | Returned `error` values, `if err != nil` | `fails { E }` in the signature, `fail`, `?`, `??`, `try/catch` |
| Missing value | Zero values, `nil`, comma-ok | `Option<T>` with `.Some(x)` and `.None` |
| Side effects | Implicit | Declared with `needs { ... }` |
| Concurrency | Goroutines and channels | Structured tasks, pools and channels |
| Dependencies | Go modules and the module proxy | `blood pkg`, straight from Git, no central registry |
| Tests | `go test` | `blood test` |
| Stability | Go 1 compatibility promise | Pre-alpha, no backward compatibility before 1.0 |

## Errors

In Go, a function returns an error value and the caller checks it:

~~~go
port, err := strconv.Atoi(text)
if err != nil {
    port = 8080
}
~~~

In Blood, the failure is part of the signature, and `??` supplies a fallback:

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

The compiler refuses to ignore a declared failure: using `?` without handling it or listing it in `fails` is an error.

## Optional values

Go often uses zero values or a second "ok" result. Blood uses `Option<T>`:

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

Note the leading dot: `.Some(x)`, not `Some(x)`.

## Effects and testing

Blood makes host access visible. A function that reads files declares `needs { std.sys.Fs }`, and a test can provide an in-memory file system instead:

~~~blood
test "files with memfs" {
    provide { std.sys.MemFs } {
        std.sys.write_text("notes.txt", "ahoy")?
        assert std.sys.Fs.read_text("notes.txt")? == "ahoy"
        assert std.sys.Fs.exists("notes.txt")?
    }
}
~~~

In Go, the usual approach is to define an interface and pass a fake implementation. In Blood, the swap happens at the service level.

Packages can also limit what dependencies may do. A dependency lists the capabilities it needs, such as `.Net` or `.Fs`, and `blood pkg add` asks you to approve them in `package.blood`. See the [Blood package manager guide](../blood-package-manager/).

## Concurrency

Go starts goroutines freely and coordinates them with channels. Blood's concurrency is structured: tasks started in a scope are joined before the scope ends, and the standard library provides task pools and channels. Run `blood guide concurrency` for the details of the installed version.

## Memory and performance model

- **Go** trades some runtime cost and garbage collection pauses for simplicity and fast builds.
- **Blood** tracks ownership at compile time, like Rust, so there is no garbage collector. Parameters borrow by default, and `mut` or `move` at the call site shows when a value is changed or handed over.

We did not benchmark the two languages for this page, so it makes no speed claims.

## Which one should you use?

- **Go** if you need a stable language, a large ecosystem and a proven choice for network services.
- **Blood** if you want to explore a young systems language with ownership, explicit effects and many first-party libraries, and you accept that pre-alpha releases can break code.

## See also

- [Blood vs Rust](../blood-vs-rust/)
- [Blood vs Zig](../blood-vs-zig/)
- [Deploy a Blood program](../deploy-blood-program/)
- [HTTP package](../../packages/http/)
