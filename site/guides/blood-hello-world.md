---
order: 2
title: Blood Hello World: Your First Blood Program Explained · Blood Harbor
h1: Blood hello world, explained line by line
description: Write and run a hello world program in the Blood programming language (v0.0.25): project layout, main, printing, command-line arguments, tests, and building a binary.
keyword: blood hello world, blood language hello world example, blood first program
summary: Create a project, understand every line of main.blood, take an argument, add a test and build a binary.
cta: Starter Templates
cta_text: Want more ready-made starting points?
packages: core
tools: blood-snippets
related: install-blood, blood-cheatsheet, blood-common-errors
---

# Blood hello world, explained line by line

This guide writes a hello world program in Blood, the new systems language from Anomaly, and explains each line. All code was run with Blood 0.0.25 on Linux x86-64. If Blood is not installed yet, start with [how to install Blood](../install-blood/).

## Create the project

~~~sh
blood new hello
cd hello
~~~

The folder contains:

~~~text
hello/
  AGENTS.md       notes for AI coding agents
  main.blood      your code
  package.blood   the package manifest
~~~

`package.blood` looks like this:

~~~blood
Package {
    name: "hello"
    version: "0.1.0"
    entry: "hello.main"
}
~~~

`entry` names the function that `blood run` starts: the `main` function in the `hello` namespace.

## The generated program

`blood new` writes a small program, not just an empty file:

~~~blood
namespace hello

pub fn greet() -> str {
    "hello from hello\n"
}

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    std.sys.Stdio.write_out(greet())?
}

test "greets" {
    assert greet() == "hello from hello\n"
}
~~~

Run it:

~~~sh
blood run
~~~

~~~text
hello from hello
~~~

Line by line:

- `namespace hello` puts everything in this file under the package name.
- `pub` makes a function visible outside its file. Top-level items say `pub` or `priv`.
- There are no semicolons. A line break ends a statement.
- The last expression in a function is its return value, so `greet` returns the string.
- `needs { std.sys.Stdio }` declares that `main` writes to standard output. Side effects are explicit in Blood.
- `fails { std.sys.IoError }` declares that writing can fail.
- `?` passes a failure up to the caller.
- `test "greets" { ... }` is a test. `blood test` runs it.

## A hello world that greets by name

Replace `main.blood` with this version, which reads the first command-line argument:

~~~blood
namespace hello

pub fn greet(name: str) -> str {
    "Hello, $name!"
}

pub fn main() needs { std.sys.Stdio, std.sys.Env } fails { std.sys.IoError } {
    let args = std.os.args()
    let name = if args.len() > 0 { args[0] } else { "Blood" }
    std.sys.Stdio.write_out("${greet(name)}\n")?
}

test "greets by name" {
    assert greet("Blood") == "Hello, Blood!"
}
~~~

~~~sh
blood test
blood run
blood run -- world
~~~

~~~text
ok listed=0 picked=1 executed=1 passed=1 failed=0 skipped=0 refused=0
Hello, Blood!
Hello, world!
~~~

What changed:

- `"$name"` inserts a variable into a string. Use `"${...}"` for expressions.
- `std.os.args()[0]` is the first argument, not the program name.
- Arguments after `--` go to your program.
- Reading arguments needs `std.sys.Env`, so it is listed in `needs`.
- `if` is an expression, so it can be the value of `let`.

## Build a binary

~~~sh
blood build -o ./hello --release
./hello
~~~

The release binary of the generated hello project was 106 KB on Linux x86-64, and 51 KB with `--opt z --lto full`. See [how to deploy a Blood program](../deploy-blood-program/) for smaller builds, WebAssembly and containers.

## Habits that trip up newcomers

Coming from Rust, Go or TypeScript, these are the usual first errors:

- `let mut` is rejected: locals are mutable with plain `let`.
- `Some(x)` must be `.Some(x)`.
- Paths use dots: `std.text.join`, never `std::text::join`.
- Strings have no `+`. Interpolate, or `push` onto an owned copy.

The full list with the compiler's own messages is in [common Blood errors](../blood-common-errors/).

## Next steps

- Keep the [Blood cheatsheet](../blood-cheatsheet/) nearby.
- Learn how libraries are added in the [Blood package manager guide](../blood-package-manager/).
- Read tested small programs on the [Examples page](../../examples/).
