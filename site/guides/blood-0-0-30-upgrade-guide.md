---
order: -2
version: v0.0.30
date: 2027-01-01
title: Blood 0.0.30 upgrade guide: from 0.0.28, Clang 18 on arm64 and new ownership errors
h1: Blood 0.0.30 upgrade guide: from 0.0.28, Clang 18 on arm64 and new ownership errors
description: How to upgrade a Blood project directly from 0.0.28 to 0.0.30: install 0.0.30, add caps Random to crypto.awslc, apply the 0.0.29 rewrites, and fix the new ownership errors. Clang 18 is required on arm64.
keyword: blood 0.0.30 upgrade, blood migration, blood 0.0.28 to 0.0.30, clang 18 arm64, view_escapes, crypto.awslc caps
summary: Move straight from Blood 0.0.28 to 0.0.30: update crypto.awslc capabilities, apply the 0.0.29 rewrites, and fix the new ownership errors.
cta: Upgrade Kit
cta_text: Migrating a larger project? See the migration kits:
faq: true
related: blood-0-0-28-upgrade-guide, blood-common-errors, blood-package-manager, install-blood
---

# Blood 0.0.30 upgrade guide: from 0.0.28, Clang 18 on arm64 and new ownership errors

Blood 0.0.29 came out on December 31, 2026, and Blood 0.0.30 on January 1, 2027. You can move a project straight from 0.0.28 to 0.0.30: install 0.0.30, apply the changes from both releases, and run one rewrite with `--to 0.0.30 --from 0.0.28`. This unofficial guide is by The Drunk Kraken. Sources: the official [0.0.29 release notes](https://github.com/anomalyco/blood/releases/tag/v0.0.29), the [0.0.30 release notes](https://github.com/anomalyco/blood/releases/tag/v0.0.30), and the `UPGRADE.md` shipped with each release.

**Blood is pre-alpha**, and there is no backward compatibility before 1.0. Its crypto and TLS packages are unaudited; the official notes say not to use them in production.

If you are still on 0.0.26 or 0.0.27, do the [Blood 0.0.28 upgrade guide](../blood-0-0-28-upgrade-guide/) first, or include those steps before the ones below. The rewrite from an older version still runs the earlier migrations.

## What changed in Blood 0.0.29

The 0.0.29 API diff reports 193 removed, 182 changed and 545 added entries. Its migration file has 365 rules: 103 automatic renames and 262 notes. The changes most projects hit:

- **`crypto.awslc` now needs `caps: [.Random]`.** Add it to every `crypto.awslc` `Dep` or `Grant` before you update dependencies. `crypto.awslc.Live` does not add `std.sys.Random` to `needs`.
- **`pub` is no longer allowed on `impl`.** Remove `pub` from `impl` blocks, and remove `pub` or `priv` from `impl` methods and `layer` operations. `pub impl` is now a `syntax_error`.
- **A `priv impl` is a `privacy_violation`** when its trait, trait arguments, target type and generic bounds name only public declarations. Write a bare `impl`, or wrap the target in a `priv` newtype.
- **`@sealed` is reserved** for traits, ordinary services and structs. Qualify a custom attribute named `sealed`. Rename root-namespace tests whose titles start with `~impl:`.
- **`blood map --smells` was removed.** Use `blood lint --dead` for unused definitions.
- **Duplicate API variants were collapsed** into defaulted parameters. `blood rewrite` applies the automatic renames. Review function values whose arity changed.
- **MCP HTTP:** under `OriginPolicy.LoopbackOnly`, `mcp.http.Server` returns 403 to requests without a `Host` header.
- **Crypto:** a custom `crypto.Crypto` layer must implement the new RSA, P-256 and P-384 operations. Handle `crypto.Error.InvalidKey` in exhaustive matches.
- **JWT:** `jwt.Validation.audience` now uses `AudiencePolicy`, and `require_aud` was removed.
- **Behavior to recheck:** `yaml.EmitOptions.indent` set to `0` now clamps to 1; `zip.Options.validate_paths` defaults to true on read; the SQL helpers `and_all`, `or_all`, `where_all` and `where_any` wrap non-empty clauses in parentheses.

## What changed in Blood 0.0.30

The 0.0.30 API diff reports 0 removed, 0 changed and 0 added public symbols. The migration file has no automatic symbol rules; it updates the `toolchain` pin. The breaks are in the compiler and the toolchain:

- **New ownership errors.** Rebinding a lent local while an inline slot borrow derived from it is still live is now rejected, including across sibling call arguments. Returning or storing a `view buf<T>` formed from a lent local is rejected with `view_escapes`. Bind the replacement to a fresh local, finish reading the borrow before reassigning, or `.clone()` the value when it must outlive the rebind.
- **Clang 18 on arm64.** Targeting non-Windows AArch64, including Linux arm64 and macOS arm64, now requires upstream Clang 18 or newer, or Apple Clang 17 or newer. Windows arm64 and other architectures keep the Clang 16 floor. On Debian 12 arm64, install `clang-19` and `lld-19`, because `clang-18` is not in bookworm main. Elsewhere on Linux arm64, put Clang 18 or newer on `PATH`, or point `BLOOD_CC` at it.
- **Older toolchain pins are refused.** A `toolchain` pin older than 0.0.30 is no longer dispatched automatically. For a trusted checkout that is still pinned to an older release, set `BLOOD_TOOLCHAIN=local`, or name the older toolchain explicitly.
- **`pkg/grammar` limits.** Tag-dispatch compilation now stops at 65,536 states and 262,144 suffixes per grammar and returns `ERR_LIMIT`. Split or simplify oversized exclude patterns if you hit it.

## Upgrade step by step

### 1. Install 0.0.30 and check your starting version

Run `blood --version` and note the version you are on. Commit your work, then update:

~~~sh
blood update
blood --version
~~~

`blood update` works on macOS and Linux. Confirm the output says `0.0.30`. See [how to install Blood](../install-blood/).

### 2. Fix crypto.awslc before updating dependencies

If `package.blood` depends on `crypto.awslc`, directly or through a root `Grant`, add the capability first:

~~~blood
Dep { name: "crypto.awslc", source: .Blood, allow_ffi: true, caps: [.Random] }
~~~

Then update packages. Because a project still pinned to 0.0.28 is below the new pin floor, prefix the command:

~~~sh
export BLOOD_TOOLCHAIN=local
blood pkg update
~~~

### 3. Preview and apply the rewrite

~~~sh
blood rewrite --to 0.0.30 --from 0.0.28
blood rewrite --to 0.0.30 --from 0.0.28 --apply
~~~

The first command only previews the changes. The rewrite runs the bundled migrations after 0.0.28, through 0.0.30. Pass `--from 0.0.28` if you already changed the `toolchain` pin. If you start from 0.0.29, use `--from 0.0.29`.

`blood rewrite --apply` refuses a dirty Git tree, including untracked files, unless you pass `--allow-dirty`. Review the manifest and lockfile, and commit them before applying, or use `--allow-dirty` after reviewing them.

### 4. Update other version pins

`blood rewrite --apply` updates an existing `toolchain` pin in the root manifest, but it does not update `.blood-version`. Set that file and any CI or other external pins to `0.0.30` by hand:

~~~sh
echo 0.0.30 > .blood-version
~~~

Only do this if your project uses `.blood-version`.

### 5. Rebuild stores, then check, lint and test

~~~sh
blood load .
blood check && blood lint && blood test
~~~

If the compiler rejects a rebind of a lent local, or reports `view_escapes`, use a fresh local, finish the borrow before the rebind, or clone the value. Paste any other compiler message into the [Blood error decoder](../../tools/blood-error-decoder/).

On Linux arm64 or macOS arm64, a native build that fails on the Clang version needs Clang 18 or newer (Apple Clang 17 or newer on macOS).

## Upgrade checklist

- ☐ Note the starting version and commit your work
- ☐ Install Blood 0.0.30
- ☐ Add `caps: [.Random]` to every `crypto.awslc` dependency or grant
- ☐ Remove `pub` from `impl` blocks, and `pub` or `priv` from `impl` methods and `layer` operations
- ☐ Fix `priv impl` blocks that only name public declarations
- ☐ Run `blood pkg update`, then preview and apply `blood rewrite --to 0.0.30 --from 0.0.28`
- ☐ Update `.blood-version` and other external version pins by hand
- ☐ Fix new ownership errors: lent-local rebinds and `view_escapes`
- ☐ On arm64, confirm Clang 18 or newer, or Apple Clang 17 or newer on macOS
- ☐ Run `blood load .` and `blood check && blood lint && blood test`, then commit the results

## FAQ

### Can I upgrade directly from Blood 0.0.28 to 0.0.30?

Yes. Install 0.0.30, fix `crypto.awslc` if you use it, and run `blood rewrite --to 0.0.30 --from 0.0.28`. The rewrite includes the migrations for 0.0.29 and 0.0.30. You do not need to install 0.0.29 in between.

### Why does Blood 0.0.30 refuse my old toolchain pin?

The oldest pin that 0.0.30 dispatches automatically is 0.0.30. A checkout still pinned to 0.0.28 or 0.0.29 needs `BLOOD_TOOLCHAIN=local`, or an explicit older toolchain, until you update the pin.

### What is the new ownership error about?

0.0.30 keeps an inline slot borrow active while the lent local it came from is rebound, including across sibling call arguments. It also rejects returning or storing a `view buf<T>` formed from a lent local, with `view_escapes`. Use a fresh local, finish reading the borrow first, or clone the value.

### Do I need Clang 18?

Only when targeting non-Windows AArch64, such as Linux arm64 or macOS arm64. Those targets need upstream Clang 18 or newer, or Apple Clang 17 or newer. Other targets keep the earlier Clang 16 floor.

### Does blood rewrite update .blood-version?

No. Update `.blood-version` and any external pins manually to `0.0.30`.

## Kits for this upgrade

- [Blood Upgrade Kit](https://whop.com/blueprint-kits/blood-upgrade-kit-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0030&utm_content=upgrade-kit) (USD 9): migration checklists up to 0.0.30 and verified upgrade errors with before/after code.
- [AI Context Pack](https://whop.com/checkout/plan_5ZYZEAnVZLJKb?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0030&utm_content=ai-context) (USD 12): context files for coding agents that write Blood.
- [Starter Templates](https://whop.com/checkout/plan_LVd5EaOacVzd5?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0030&utm_content=starter-templates) (USD 12): ready-made Blood project templates.
- [Everything Bundle](https://whop.com/checkout/ch_rWDsFRbvG47HJlD/?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0030&utm_content=bundle) (USD 29): all eight kits, also on [Gumroad](https://blueprintkits.gumroad.com/l/yiztwj/BLOODLAUNCH?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0030&utm_content=bundle-gumroad).

Or download [AGENTS.md Lite](../../free/) for free, with no email. If the compiler prints an error, try the [Blood error decoder](../../tools/blood-error-decoder/). Coming from 0.0.26 or 0.0.27? See the [Blood 0.0.28 upgrade guide](../blood-0-0-28-upgrade-guide/).

These kits are unofficial products by The Drunk Kraken. Not affiliated with Anomaly or the Blood team.
