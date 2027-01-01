# Blood rules for coding agents (lite, v0.0.30)

**by The Drunk Kraken** · Blueprint Kits

> **Unofficial.** This pack is not affiliated with, endorsed by, or maintained by Anomaly or the Blood team.
> **Targets Blood v0.0.30** (released 2027-01-01 UTC). Blood is pre-alpha and changes often. Check `blood --version`; if it differs, trust `blood guide` and the compiler over this file.
> Free updates: buyers get updated versions of this pack at no extra cost.

Copy this file to the root of your Blood project as `AGENTS.md`.

Blood is not Rust. Do not guess. Verify every edit with `blood check` and `blood test`.
Look up APIs with `blood map --sig 'std.text.*'` and read `blood guide` for built-in docs.

## Rules
- Start files with `namespace app`. No imports. Use dotted paths such as `std.num.parse_u64(s)`, never `::`.
- No trailing semicolons. Comments are `//` or `///`.
- `let x: u64 = 0` is mutable. Never write `let mut`.
- Attributes: `@derive(Copy, Eq, Show)`. Methods: `fn Point.sum(p: Point) -> i64 { p.x + p.y }`.
- Enum values: `.Some(x)`, `.None`, `.Ok(v)`, `.Err(e)`. Test with `if x is .Some(v) { ... }`.
- Strings: `"hi $name"`, `"${user.name}"`. Append with `s.push(t)`.
- Lists: `let xs: Vec<u64> = [1, 2]`. Closures: `xs.map { x => x * 2 }`.
- Casts: `x.to_u64()`. Indices are `u64`. Length is `v.len()`.
- Params borrow by default. Use `mut x: T` or `move x: T` and repeat it at the call: `f(mut x)`, `f(move x)`.
- Signature: `fn f(x: T) -> U needs { S } fails { E }`. Raise with `fail .Missing`, propagate with `?`, default with `??`.
- Tests: `test "works" { assert f() == 1 }`. Fake services with `provide { std.sys.MemFs } { ... }`.

## Changes in Blood 0.0.26

- If you copy rules from an older project, update its compiler and dependency pins to the current release and run `blood pkg update`.
- `std.bytes.Writer` was removed: use `Vec<u8>`. `std.MmapAdvice` and `std.sys.FileAdvice` are now `std.sys.AccessAdvice`; `std.compress.gzip.Bits` is now `std.compress.deflate.Bits`.
- Shorthand `{ CONST }` patterns always bind a local. Write `{ CONST: CONST }` to match a constant or unit variant.
- Declare every package you reference in `package.blood`. Run both `blood check` and `blood test`: passing tests do not replace a full check.
- `blood daemon` and `BLOOD_DAEMON*` were removed.

## Changes in Blood 0.0.27 and 0.0.28

- Since 0.0.27, every root `Grant` in `package.blood` or `workspace.blood` needs `source`: `.Blood` or `.Git { url, path? }`. Write `Grant { via: ["http", "schedule"], source: .Blood, caps: [.Clock] }`. Without it, the compiler reports `Grant needs a field 'source'`.
- Since 0.0.27, TLS and cryptography are explicit capabilities: `needs { tls.Tls }` and `needs { crypto.Crypto }`. Provide a TLS layer at `main` or in a test. Use `provide { tls.Disabled } { ... }` in tests and plaintext-only services; it refuses TLS operations. Declare `tls` in `deps`, or in `test_deps` if only tests refer to it.
- `http.ClientTls` was removed in 0.0.27: use `tls.Tls` with a provided TLS layer.
- In 0.0.28, `crypto.openssl` and `tls.openssl` were replaced by `crypto.awslc` and `tls.awslc`. Change the dependencies to `crypto.awslc` and `tls.awslc` (with `allow_ffi: true`), update matching grants, and use `provide { crypto.awslc.Sys, crypto.awslc.Live, tls.awslc.Sys, tls.awslc.Live } { ... }`.
- When upgrading, update `toolchain` and `.blood-version` manually, then run `blood pkg lock`, `blood check` and `blood test`.

## Changes in Blood 0.0.29 and 0.0.30

- Since 0.0.29, `crypto.awslc` needs `caps: [.Random]` on its `Dep` or `Grant`: `Dep { name: "crypto.awslc", source: .Blood, allow_ffi: true, caps: [.Random] }`. Add it before running `blood pkg update` or `blood pkg lock`.
- Write bare `impl` blocks. `pub impl` and `pub` on `impl` methods or `layer` operations now give `syntax_error`. A `priv impl` whose trait, arguments and target are all public gives `privacy_violation`; omit `priv`.
- Several duplicate API variants were collapsed into functions with defaulted parameters. Run `blood rewrite --to 0.0.30 --from <your old version>` after updating dependencies.
- `mcp.http.Server` rejects requests without a `Host` header under `OriginPolicy.LoopbackOnly`.
- Since 0.0.30, do not rebind a lent local variable while an inline slot borrow derived from it is live. Returning or storing a `view buf<T>` formed from a lent local gives `view_escapes`. Bind the replacement to a fresh local, finish reading the borrow first, or clone the value.
- Upgrade order: use `BLOOD_TOOLCHAIN=local`, fix capabilities, run `blood pkg update`, then `blood rewrite --to 0.0.30 --from <your old version> --apply`. Update external `.blood-version` files to `0.0.30`, then run `blood check` and `blood test`.

## Example (compiled with Blood v0.0.30)
```blood
namespace kit

pub fn banner(name: str) -> str { "kit ready for $name\n" }

pub fn main() -> u8 needs { std.sys.Env, std.sys.Stdio } {
    let args = std.os.args()
    let who = if args.len() > 0 { args[0].clone() } else { "you" }
    try {
        std.sys.Stdio.write_out(banner(who))?
        0
    } catch {
        std.sys.IoError { .. } => 1,
    }
}

test "banner greets" {
    assert banner("Ada") == "kit ready for Ada\n"
}
```

Need the full stdlib reference, the complete list of common mistakes, Cursor, Claude Code and opencode files, and more compiled examples? See the Blood AI Context Pack (unofficial) from Blueprint Kits: https://whop.com/checkout/plan_5ZYZEAnVZLJKb
