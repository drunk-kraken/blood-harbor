---
order: -1
version: v0.0.28
date: 2026-12-30
title: Blood 0.0.28 upgrade guide: Grant.source, TLS capabilities and OpenSSL → AWS-LC
h1: Blood 0.0.28 upgrade guide: Grant.source, TLS capabilities and OpenSSL → AWS-LC
description: How to upgrade a Blood project from 0.0.26 or 0.0.27 to 0.0.28: add Grant.source, provide tls.Tls and crypto.Crypto, use tls.Disabled in tests, and replace OpenSSL with AWS-LC.
keyword: blood 0.0.28 upgrade, blood migration, Grant.source, tls.Tls, tls.Disabled, crypto.awslc, tls.awslc
summary: Move to Blood 0.0.28: add Grant.source, provide TLS and crypto capabilities, and replace OpenSSL with AWS-LC.
cta: Upgrade Kit
cta_text: Migrating a larger project? See the migration kits:
faq: true
packages: http, tls
related: blood-common-errors, blood-package-manager, install-blood, blood-0-0-26-upgrade-guide
---

# Blood 0.0.28 upgrade guide: Grant.source, TLS capabilities and OpenSSL → AWS-LC

Blood 0.0.27 and 0.0.28 both came out on December 30, 2026. To move a project from 0.0.26, fix every `Grant` in `package.blood` first, provide the new TLS and crypto capabilities, and replace any OpenSSL backend with AWS-LC. This unofficial guide is by The Drunk Kraken. Sources: the official [0.0.27 release notes](https://github.com/anomalyco/blood/releases/tag/v0.0.27), the [0.0.28 release notes](https://github.com/anomalyco/blood/releases/tag/v0.0.28) and the `UPGRADE.md` shipped with 0.0.28.

**Blood is pre-alpha**, and there is no backward compatibility before 1.0. Its crypto and TLS packages are unaudited; the official notes say not to use them in production.

## What changed in Blood 0.0.27

- **TLS and crypto are explicit capabilities.** HTTP, gRPC, PostgreSQL, Redis and JWT now declare `needs { tls.Tls }` or `needs { crypto.Crypto }`. You choose the implementation at `main` or in a `test`.
- **`http.ClientTls` was removed.** Use `tls.Tls` and provide a `tls.Tls` layer instead.
- **Every root `Grant` needs a `source` field**, in both `package.blood` and `workspace.blood`. The value is `.Blood` or `.Git { url, path? }`, matching the dependency's source. Without it, the compiler reports `Grant needs a field 'source'`.
- **Eight new MCP packages:** `pkg/mcp/client`, `pkg/mcp/http`, `pkg/mcp/oauth`, `pkg/mcp/process`, `pkg/mcp/skills`, `pkg/mcp/events`, `pkg/mcp/tasks` and `pkg/mcp/testing`. If you are building MCP servers in Blood, the [Blood MCP Server Kit 0.0.28](https://whop.com/checkout/plan_gh0AaouKjThRD?utm_source=harbor&utm_medium=article&utm_campaign=mcp-0028&utm_content=upgrade-guide) (USD 15, unofficial, by The Drunk Kraken) has five templates for stdio and Streamable HTTP servers, a client, offline OAuth metadata and tasks.
- Other 0.0.27 changes include stricter ownership checks and new restrictions on `provide` layers used with `fork`. Read the release notes if your project uses either.

## What changed in Blood 0.0.28

- **AWS-LC and Argon2 replace OpenSSL.** `crypto.openssl` and `tls.openssl` were removed. Their replacements, `crypto.awslc` and `tls.awslc`, are statically linked and cover eight targets: `linux-x64`, `linux-arm64`, `macos-arm64`, `macos-x64`, `windows-x64`, `ios-arm64`, `ios-sim-arm64` and `android-arm64`. `pkg/quic` still uses ngtcp2 and OpenSSL.
- **`otel` sends a default User-Agent**, `OTel-OTLP-Exporter-blood/0.0.28`, unless you supply your own. As a result, `otel.grpc.Config {}.call_options()?.metadata.len()` is now 1 instead of 0.
- **UI scrolling is smoother** for discrete mouse-wheel events. `ui.Input.Wheel`, `ui.engine.Ephemera` and `ui.engine.ScrollAt` gained fields with defaults; update exhaustive patterns that don't end in `..`.
- **Verification:** the API diff from 0.0.27 to 0.0.28 lists 4 removed, 3 changed and 46 added public symbols.

## Upgrade step by step

### 1. Install 0.0.28 and check your starting version

Run `blood --version` and note the version you are on. Commit your work, then update:

~~~sh
blood update
blood --version
~~~

`blood update` works on macOS and Linux. If you run the release binary directly, set `BLOOD_TOOLCHAIN=local`. See [how to install Blood](../install-blood/).

### 2. Fix package.blood before running the rewrite

On our HTTP template, running the rewrite first stopped with the missing `Grant.source` error. So edit the manifest first: add `source` to every `Grant`, replace OpenSSL dependencies and set `toolchain: "0.0.28"`. The before and after examples are below.

Then regenerate the lockfile:

~~~sh
rm package.lock
blood pkg lock
~~~

### 3. Preview and apply the rewrite

If you are coming from 0.0.27:

~~~sh
blood rewrite --to 0.0.28 --from 0.0.27
blood rewrite --to 0.0.28 --from 0.0.27 --apply
~~~

If you are coming from 0.0.26, use `--from 0.0.26` instead. The rewrite runs the bundled migrations after the starting version, up to the target. Pass `--from` whenever you already changed the `toolchain` pin. The first command only previews the changes.

`blood rewrite --apply` refuses a dirty Git tree, including untracked files, unless you pass `--allow-dirty`. Review your manifest and lockfile changes and commit them before applying, or use `--allow-dirty` after reviewing them.

### 4. Update other version pins

`blood rewrite --apply` updates an existing `toolchain` pin in the root manifest, but it does **not** update `.blood-version`. Set that file and any CI or other external pins to `0.0.28` by hand:

~~~sh
echo 0.0.28 > .blood-version
~~~

Only do this if your project uses `.blood-version`.

### 5. Check, lint and test

~~~sh
blood check && blood lint && blood test
~~~

Paste any remaining compiler message into the [Blood error decoder](../../tools/blood-error-decoder/).

## package.blood before and after

Before, on Blood 0.0.26:

~~~blood
Package {
    name: "todo"
    version: "0.1.0"
    toolchain: "0.0.26"
    deps: [
        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
    ]
    grants: [
        Grant { via: ["http", "schedule"], caps: [.Clock] }
        Grant { via: ["http", "tls"], caps: [.Fs] }
        Grant { via: ["http", "tls.io"], caps: [.Fs, .Net] }
    ]
}
~~~

After, on Blood 0.0.28:

~~~blood
Package {
    name: "todo"
    version: "0.1.0"
    toolchain: "0.0.28"
    deps: [
        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
    ]
    test_deps: [
        Dep { name: "tls", source: .Blood, caps: [.Fs] }
    ]
    grants: [
        Grant { via: ["http", "schedule"], source: .Blood, caps: [.Clock] }
        Grant { via: ["http", "tls"], source: .Blood, caps: [.Fs] }
        Grant { via: ["http", "tls.io"], source: .Blood, caps: [.Fs, .Net] }
    ]
}
~~~

The updated manifest also adds `tls` under `test_deps`, because only the tests refer to `tls.Disabled`. Using `test_deps` keeps all three original grants. Each HTTP test now includes `tls.Disabled`:

~~~blood
test "add then read back" {
    provide { Todos.Memory, Todos.Http.App, http.Call.Loopback, tls.Disabled } {
        let api = Todos.Http.Client { base: "http://local" }
        let made = api.add(Todo.Draft { title: "buy rum" })?
        assert made.id == 1 && !made.done
        assert api.get(made.id)? == made
        api.add(Todo.Draft { title: "fix sail" })?
        assert api.list()?.len() == 2
    }
}
~~~

With these changes, the HTTP template in our Starter Templates passes `blood check`, `blood lint` and `blood test` on the 0.0.28 compiler. Its `main` function serves plain HTTP only, so it needs no TLS layer.

In our initial compatibility run, 27 of 30 kit packages passed on 0.0.28 without changes. The three HTTP examples then passed with only the `Grant.source` fix, because their loopback tests don't need TLS; the final kits also provide `tls.Disabled` in those tests. The other two packages, the Blood Web examples, needed their workspace: inside it, both pass on 0.0.28 without changes. After the update, all 31 non-Web kit packages, including three new Upgrade Kit examples, pass `blood check` and `blood test`.

If a grant is for a community Git dependency, use the matching `.Git { url, path? }` source instead of `.Blood`.

## Provide TLS and crypto capabilities

A live HTTP client needs `tls.Tls`. Without it, `blood check` reports:

~~~text
[check] rejected missing_provider: layer `http.Client.Live` needs `tls.Tls`, which nothing provides here
~~~

A helper function can pass the capability up the call chain. Add `Dep { name: "tls", source: .Blood, caps: [.Fs] }` to any package that directly names `tls.Tls` or provides a `tls.Tls` layer (or add it under `test_deps` if only tests use it), then run `blood pkg lock`. If you make `tls` a direct dependency, remove any existing grant that gave `tls` authority through another path: the compiler reports a conflict when the same package is both direct and granted.

This manifest worked for our test:

~~~blood
Package {
    name: "todo"
    version: "0.1.0"
    toolchain: "0.0.28"
    deps: [
        Dep { name: "tls", source: .Blood, caps: [.Fs] }
        Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
    ]
    grants: [
        Grant { via: ["http", "schedule"], source: .Blood, caps: [.Clock] }
        Grant { via: ["http", "tls.io"], source: .Blood, caps: [.Fs, .Net] }
    ]
}
~~~

~~~blood
namespace todo

fn tls_available() -> bool needs { tls.Tls } {
    true
}

fn fetch_failed() -> bool needs { tls.Tls, std.sys.Net, std.sys.Clock, std.sys.Poll, std.sys.Random, std.sys.TlsRoots, http.HostLookup, std.tasks.Tasks } {
    provide { http.Client.Live } {
        let r = try http.Client.get("https://127.0.0.1:9")
        r.is_err()
    }
}

test "TLS disabled" {
    provide { tls.Disabled } {
        assert tls_available()
    }
}

test "HTTP client with TLS disabled" {
    provide { std.tasks.Tasks = std.tasks.Tasks.Deterministic, http.LiteralLookup, std.sys.Net.Live, std.sys.Poll.Live, std.sys.Clock.Live, std.sys.Random.Live, std.sys.TlsRoots.Empty, tls.Disabled } {
        assert fetch_failed()
    }
}
~~~

Both tests pass on Blood 0.0.28. `tls.Disabled` supplies `tls.Tls` without real TLS, which suits plaintext-only services and tests. A TLS connection attempted through it fails with `TlsErrorKind.Disabled`.

## Replace OpenSSL with AWS-LC

Replace the `Dep` entries and any matching root `Grant` `via` paths in `package.blood`:

| Blood 0.0.27 | Blood 0.0.28 |
| --- | --- |
| `crypto.openssl` | `crypto.awslc` |
| `tls.openssl` | `tls.awslc` |
| `crypto.openssl.Sys`, `crypto.openssl.Live` | `crypto.awslc.Sys`, `crypto.awslc.Live` |
| `tls.openssl.Sys`, `tls.openssl.Live` | `tls.awslc.Sys`, `tls.awslc.Live` |

Dependencies in `package.blood`:

~~~blood
deps: [
    Dep { name: "crypto", source: .Blood },
    Dep { name: "crypto.awslc", source: .Blood, allow_ffi: true },
    Dep { name: "tls", source: .Blood, caps: [.Fs] },
    Dep { name: "tls.awslc", source: .Blood, allow_ffi: true, caps: [.Fs, .Random] },
]
~~~

Provide the implementations at `main` or `test`:

~~~blood
provide { crypto.awslc.Sys, crypto.awslc.Live, tls.awslc.Sys, tls.awslc.Live } {
    // ...
}
~~~

Then run `blood pkg lock`. The first build or test for a target downloads its native archive. For an offline build, prefetch it with `blood pkg fetch` once `package.lock` exists.

Behavior to check after switching:

- `crypto.awslc.Live` supports Argon2 (Argon2d, Argon2i and Argon2id). Callers that previously expected `crypto.Error.Unsupported` now receive derived output.
- `tls.awslc.Live` supports both TLS 1.3 clients and servers.
- AWS-LC does not implement `RsaPssPssSha256`, `RsaPssPssSha384` or `RsaPssPssSha512`. Passing one of them explicitly fails.
- Targets without a published archive, such as `linux-*-musl`, `windows-arm64` and `wasm32-*`, fail when these packages are linked.

## Upgrade checklist

- ☐ Note the starting version and commit your work
- ☐ Install Blood 0.0.28
- ☐ Add `source` to every root `Grant` in `package.blood` and `workspace.blood`
- ☐ Replace `crypto.openssl` and `tls.openssl` with `crypto.awslc` and `tls.awslc`
- ☐ Replace `http.ClientTls` with `tls.Tls`
- ☐ Provide `tls.Tls` and `crypto.Crypto`, using `tls.Disabled` where tests need no real TLS (declare `tls` in `test_deps` if only tests use it)
- ☐ Regenerate `package.lock`
- ☐ Preview and apply `blood rewrite`, and read its migration notes
- ☐ Update `.blood-version` and other external version pins by hand
- ☐ Run `blood check && blood lint && blood test` and commit the results

## FAQ

### How do I fix "Grant needs a field 'source'"?

Add a `source` field to every root `Grant` in `package.blood` and `workspace.blood`. For a first-party package use `source: .Blood`; for a community Git package use `.Git { url, path? }`. Then run `blood pkg lock`.

### Can I upgrade directly from Blood 0.0.26 to 0.0.28?

Yes. Fix the manifest for both releases, regenerate the lockfile, and run `blood rewrite --to 0.0.28 --from 0.0.26`. The rewrite includes the migrations for 0.0.27 and 0.0.28.

### How do I test an HTTP client without real TLS?

Add `Dep { name: "tls", source: .Blood, caps: [.Fs] }` to `test_deps` in `package.blood`, run `blood pkg lock`, and provide `tls.Disabled` in the test. This provides `tls.Tls`, and TLS connections fail with `TlsErrorKind.Disabled`.

### Does blood rewrite update .blood-version?

No. Update `.blood-version` and any external pins manually to `0.0.28`.

### Do I need to install OpenSSL for Blood 0.0.28?

No, not for `crypto.awslc` and `tls.awslc`: they use statically linked AWS-LC and Argon2. `pkg/quic` is the exception and still uses ngtcp2 and OpenSSL.

## Kits for this upgrade

- [Blood Upgrade Kit](https://whop.com/blueprint-kits/blood-upgrade-kit-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0028&utm_content=upgrade-kit) (USD 9): migration checklists up to 0.0.28 and 18 verified upgrade errors with before/after code, including `16-grant-source`, `17-http-client-tls` and `18-openssl-to-awslc`.
- [AI Context Pack](https://whop.com/checkout/plan_5ZYZEAnVZLJKb?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0028&utm_content=ai-context) (USD 12): context files for coding agents that write Blood.
- [Starter Templates](https://whop.com/checkout/plan_LVd5EaOacVzd5?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0028&utm_content=starter-templates) (USD 12): ready-made Blood project templates, including an HTTP service.
- [Everything Bundle](https://whop.com/checkout/ch_rWDsFRbvG47HJlD/?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0028&utm_content=bundle) (USD 29): all eight kits, also on [Gumroad](https://blueprintkits.gumroad.com/l/yiztwj/BLOODLAUNCH?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0028&utm_content=bundle-gumroad).

Or download [AGENTS.md Lite](../../free/) for free, with no email. If the compiler prints an error, try the [Blood error decoder](../../tools/blood-error-decoder/). Coming from an earlier release? See the [Blood 0.0.26 upgrade guide](../blood-0-0-26-upgrade-guide/).

These kits are unofficial products by The Drunk Kraken. Not affiliated with Anomaly or the Blood team.
