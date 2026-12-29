---
order: 11
title: Blood and AI Coding Agents: AGENTS.md, the Blood Skill and a Fix Loop · Blood Harbor
h1: Using Blood with AI coding agents
description: How to get AI coding agents to write Blood that compiles (v0.0.26): why models produce Rust-flavored Blood, the AGENTS.md and skill that ship with Blood, and a compiler-driven loop that fixes the usual mistakes.
keyword: blood ai agents, blood AGENTS.md, blood claude code, blood opencode, blood coding agent
summary: Give coding agents the right Blood context and make them read compiler errors.
cta: AI Context Pack
cta_text: Want a fuller context pack for coding agents that write Blood?
packages: mcp, core
tools: blood-docs-mcp
related: blood-common-errors, blood-cheatsheet, install-blood
---

# Using Blood with AI coding agents

Blood went public in December 2026, so most coding models learned little or no Blood. Ask an agent for Blood code and it often writes something that looks like Rust or Go with Blood names: `let mut`, `Some(x)`, `std::...`. This guide shows how to give an agent the right context and how to use the compiler as the judge. The error messages quoted here come from Blood 0.0.26.

## Why agents get Blood wrong

| The agent writes | Blood 0.0.26 replies |
|---|---|
| `let mut n = 0` | `let mut` was removed; write `let` instead |
| `Some(1)` | unbound_name: Some. Hint: `Some(x)` is `.Some(x)` |
| `std::text::join(...)` | a path uses dots: `std.text.join` |
| `import std.text` | Blood has no `import`: write a name's full path where you use it |
| `"a" + "b"` | `str` has no `+`: interpolate, or append to an owned copy |
| `x as u8` | Blood has no `as` cast operator; use `.to_u8()` instead |

Almost every message says what to change. That is the lever: an agent that reads compiler output can fix its own Blood.

## What Blood installs for agents

- **`AGENTS.md`**: `blood new` writes an `AGENTS.md` into every new project. It tells agents to run `blood guide` for syntax, `blood guide std` for standard library signatures, and `blood check` and `blood test` after edits.
- **The Blood skill**: the release includes `share/skill/` with `SKILL.md`, references, examples and signature files. The official README even suggests this prompt: *"Set up Blood from https://github.com/anomalyco/blood and read its skill."*
- **`blood guide`**: 16 built-in topics, including ownership, effects, packages, traps and upgrading.

Point your agent at these before it writes code. Copying the skill into the folder your agent reads (for example as a project skill) keeps it available offline.

## A loop that works

1. Give the agent the task and tell it to read `AGENTS.md` and `blood guide`.
2. Let it write code.
3. Run `blood test`, then `blood check` and `blood lint`.
4. Paste the compiler output back and ask for the smallest fix.
5. Repeat until the tests pass, then run `blood check` once more for untested code.

The official skill describes a similar inner loop: edit, run `blood test`, and finish with `blood check` and `blood lint`.

## Pin the version

Blood is pre-alpha and syntax changes between releases. Pin the compiler so the agent and CI use the same one:

~~~sh
blood toolchain use 0.0.26
~~~

Tell the agent which version the project targets, and ask it to check `blood guide traps` when something looks like valid Rust but fails.

## Give agents searchable docs

[blood-docs-mcp](../../tools/#blood-docs-mcp) is a local MCP server that lets an agent search tested Blood examples and AGENTS.md Lite rules instead of guessing. Blood itself also ships an early [mcp](../../packages/mcp/) package for building MCP servers.

## Rules worth putting in AGENTS.md

- Write `let`, never `let mut`.
- Write `.Some(x)` and `.None`.
- Use dotted paths; there are no imports.
- No `+` on strings; interpolate.
- Use `x.to_u64()`, not `as`.
- Declare host access with `needs { ... }`.
- Handle failures with `?`, `??` or `try/catch`, and list them in `fails { ... }`.
- Run `blood test` after every change.

## See also

- [Common Blood errors](../blood-common-errors/)
- [Blood cheatsheet](../blood-cheatsheet/)
- [blood-docs-mcp](../../tools/#blood-docs-mcp)
