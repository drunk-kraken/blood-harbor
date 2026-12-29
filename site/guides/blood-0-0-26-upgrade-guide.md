---
order: 0
version: v0.0.26
date: 2026-12-29
title: Blood 0.0.26 Upgrade Guide: Rewrite, Manual Fixes and Warnings · Blood Harbor
h1: Blood 0.0.26 upgrade guide
description: How to upgrade a Blood project to v0.0.26: run the to-0.0.26 rewrite, then fix deps, caps and enum variants by hand, read the Writer.new and WyHash.new migration notes, and watch postfix catch. Checked on Blood 0.0.26.
keyword: blood 0.0.26 upgrade, blood migration, blood rewrite to-0.0.26, upgrade blood project
summary: Move a project to Blood 0.0.26: run the bundled rewrite, then fix manifests and enum variants by hand, and read two migration traps.
cta: Upgrade Kit
cta_text: Want the full checklist from 0.0.19 to 0.0.26, with 15 verified before/after errors?
packages: core
related: blood-common-errors, install-blood, blood-package-manager
---

# Blood 0.0.26 upgrade guide

Blood 0.0.26 came out on 2026-12-28. It is a breaking release: its `api-diff.txt` reports 544 removed, 197 changed and 807 added entries. This unofficial chart by The Drunk Kraken walks through the upgrade in the order the official `UPGRADE.md` gives, then covers the manual fixes and two traps we reproduced on the official 0.0.26 compiler (Linux x86-64, `#9278c48e`).

## 1. Before you start

- Run `blood --version`. Note the version you are on.
- Commit or stash your work. `blood rewrite --apply` refuses a dirty Git tree unless you pass `--allow-dirty`.
- Install Blood 0.0.26. If you run the release binary directly, set `BLOOD_TOOLCHAIN=local`.

## 2. Run the to-0.0.26 rewrite

The official order:

~~~sh
export BLOOD_TOOLCHAIN=local
blood pkg update
blood rewrite --to 0.0.26 --from 0.0.25
blood rewrite --to 0.0.26 --from 0.0.25 --apply
~~~

- The first `blood rewrite` only previews a diff. Nothing is written until `--apply`.
- `--from` is required when the project is not pinned. Use the version you are coming from.
- `--to 0.0.26` runs the bundled release migrations in `(from, 0.0.26]`, so a project older than 0.0.25 can be migrated in one run. It also updates an existing toolchain pin.
- Coming from before 0.0.25, also read the earlier sections of the release notes: 0.0.24 was a large breaking release.

Example preview, from our Upgrade Kit verification (example 12, 0.0.25 code):

~~~diff
-    let a = std.MmapAdvice.Normal
+    let a = std.sys.AccessAdvice.Normal
~~~

The rule behind this step is the bundled `to-0.0.26.blood` migration. The rewrite applies renames. It does not fix everything, so check the cargo before you sail on.

## 3. Manual fixes: deps, caps and enum variants

The official 0.0.26 notes say: "Edit `deps`/`caps` and enum variants by hand." The migration rules file explains why: `blood rewrite` does not edit `package.blood`, and enum variants and struct fields are recorded as notes rather than renames, because they are not top-level items.

**Manifests (`package.blood`).** Check these cases from the 0.0.26 migration notes:

- Code that calls `otel.http.*`: `otel.http` replaces `log.otlp` and the HTTP exporter. Add `Dep { name: "otel.http", source: .Blood, caps: [.Clock, .Env, .Fs, .Net, .Process, .Random, .Scheduler, .Stdio] }` and remove `log.otlp`. `blood pkg add otel.http` prints the required dependency and grant entries. Adding only the `Dep` entry was not enough in our test: `blood pkg lock` also asked for `Grant` entries for the transitive dependencies. Review the grants it prints, add the ones you approve to your manifest's `grants`, and then lock the project.
- `audio` and `audio.sfx` now declare `caps: []`: drop `caps: [.Fs]` from their `Dep` entries.
- `ui.inbox` and `ui.inbox.darwin` were removed with no replacement: remove their `Dep` entries.
- Then run `blood pkg lock`.

The compiler now also rejects references to packages that are not declared in `package.blood`.

**Enum variants.** Update leading-dot values and match arms by hand. From the 0.0.26 notes:

- Added variants that break exhaustive matches include `CertWriteError.BadUri`, `HostCap.QuadFrost`, `Action.Secondary`, `DragState.Overlay` and `image.{Format,Raster}.{Tga,Tiff}`.
- Removed: `bitmap.Error.UnsupportedVersion`, `otel.Error.Http`, `Facet.EmbeddedBody`.
- `otel.Compression.None` is now `otel.Compression.Identity`. In our test, the rewrite only reported a note for this change. With an `otel` dependency declared, the old line below failed `blood check`, and the new line passed:

```diff
-    let c: otel.Compression = otel.Compression.None
+    let c: otel.Compression = otel.Compression.Identity
```
- `http.RouteConflict` is an enum. Matching it as a struct fails on 0.0.26 with `unsupported_pattern`: "`http.RouteConflict` is an enum and cannot be matched with a struct pattern". Match its variants instead, for example `http.RouteConflict.Duplicate { .. } | http.RouteConflict.AmbiguousParam { .. }`.

**Other 0.0.26 changes to check:**

- `std.bytes.Writer` was removed: use `Vec<u8>`.
- `std.MmapAdvice` and `std.sys.FileAdvice` are now `std.sys.AccessAdvice`; `std.compress.gzip.Bits` is now `std.compress.deflate.Bits`.
- Silent change: `{ CONST }` in struct or variant patterns always binds a local. Write `{ CONST: CONST }` to match a constant or unit variant.
- An exported function that calls another exported function can be rejected with `service_wiring`.

## 4. Migration notes about Writer.new and WyHash.new (issue #10938)

Upstream issue [#10938](https://github.com/anomalyco/blood/issues/10938) reports that the 0.0.26 migration preview prints notes about `std.bytes.Writer.new` and `std.hash.WyHash.new` on a local service operation. We reproduced it on 0.0.26 with the issue's example:

~~~blood
namespace notes
service Counter { fn new(value: u64) -> u64 }
layer Local: Counter { fn new(value: u64) -> u64 { value } }
test "local service" { provide { Local } { assert Counter.new(1) == 1 } }
~~~

`blood check` and `blood test` pass. `blood rewrite --to 0.0.26 --from 0.0.25` still prints:

~~~text
notes (not edited automatically):
  main.blood:4:51: std.bytes.Writer.new: receiver dot call `.new(...)` may target `std.bytes.Writer.new`: removed; use Vec.new<u8>() (see std.bytes.Writer for changed methods: push_u8 -> push, put_u8 -> w[at] = v, put_bytes -> copy_from_slice, resize -> resize_u8, drop into_vec)
  main.blood:4:51: std.hash.WyHash.new: receiver dot call `.new(...)` may target `std.hash.WyHash.new`: streaming WyHash digests change on non-zero inputs (empty and all-zero inputs keep prior digests); update persisted digests or pinned test vectors

0 files would change, 2 notes.
~~~

What to do: a note is not an edit. Look at the call it points to. If it is your own `new` operation, as here, there is nothing to change. If it really calls `std.bytes.Writer` or `std.hash.WyHash`, follow the note. The issue is open.

## 5. Postfix catch also catches argument failures (issue #10929)

Upstream issue [#10929](https://github.com/anomalyco/blood/issues/10929) points out that a postfix `catch` covers the whole expression, including failures raised while evaluating the call's arguments, and that the guide does not say so. We reproduced the issue's example on 0.0.26:

~~~blood
fn inline(n: i64) -> str {
    let _ = parse(read(n)?) catch { _ => return "broken" }
    "ok"
}

fn first(n: i64) -> str fails { Missing } {
    let value = read(n)?
    let _ = parse(value) catch { _ => return "broken" }
    "ok"
}
~~~

With `n == 0`, `read` fails with `Missing` and `parse` fails with `Broken`. Running the program prints:

~~~text
broken
missing
~~~

In `inline`, the catch-all arm swallows the `Missing` failure from `read(n)?` and reports "broken". In `first`, the read happens before the call, so `Missing` propagates. If the two errors must be handled differently, bind the argument on its own line first. The issue is open.

## 6. Finish

~~~sh
blood check
blood test
blood lint
~~~

Run both `blood check` and `blood test`: tests alone can miss errors in code they do not reach. Build binaries with `blood build`, and commit `package.lock` with the source changes.

## Get the full checklist

The [Blood Upgrade Kit on Whop](https://whop.com/blueprint-kits/blood-upgrade-kit-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene) (USD 9) has a checklist for every starting release from 0.0.19 to 0.0.26, 15 upgrade errors with before/after code checked on the official compilers, an AGENTS.md snippet for coding agents, and the official release notes, API diffs and migration rules. Use code **BLOODLAUNCH** for 20% off until January 11, 2027.

## Take some loot from the crew

- **Free:** start with [AGENTS.md Lite](https://whop.com/checkout/plan_YLwKF7F8r0CVO?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene), no doubloons required.
- **Everything Bundle:** get it on [Gumroad](https://blueprintkits.gumroad.com/l/yiztwj?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene) or find it on [Whop](https://whop.com/blueprint-kits/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene). Use code **BLOODLAUNCH** for **20% off until January 11, 2027**.

These kits are unofficial products by The Drunk Kraken, not affiliated with Anomaly.

More guides: [common Blood errors](../blood-common-errors/), [install Blood](../install-blood/), [Blood package manager](../blood-package-manager/).
