# Blood rules for coding agents (lite, v0.0.28)

**by The Drunk Kraken** · Blueprint Kits

> **Unofficial.** This pack is not affiliated with, endorsed by, or maintained by Anomaly or the Blood team.
> **Targets Blood v0.0.28** (released 2026-12-30). Blood is pre-alpha and changes often. Check `blood --version`; if it differs, trust `blood guide` and the compiler over this file.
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

- If you copy rules from an older project, update its compiler and dependency pins to 0.0.28 and run `blood pkg update`.
- `std.bytes.Writer` was removed: use `Vec<u8>`. `std.MmapAdvice` and `std.sys.FileAdvice` are now `std.sys.AccessAdvice`; `std.compress.gzip.Bits` is now `std.compress.deflate.Bits`.
- Shorthand `{ CONST }` patterns always bind a local. Write `{ CONST: CONST }` to match a constant or unit variant.
- Declare every package you reference in `package.blood`. Run both `blood check` and `blood test`: passing tests do not replace a full check.
- `blood daemon` and `BLOOD_DAEMON*` were removed.

## Changes in Blood 0.0.27 and 0.0.28

- Every root Grant in package.blood needs a source field. For first-party packages: Grant { via: ["http", "schedule"], source: .Blood, caps: [.Clock] }.
- TLS and crypto are explicit capabilities: tls.Tls and crypto.Crypto. http.ClientTls was removed; use tls.Tls.
- In tests that need no real TLS, provide tls.Disabled.
- crypto.openssl and tls.openssl were removed: use crypto.awslc and tls.awslc, and provide crypto.awslc.Sys, crypto.awslc.Live, tls.awslc.Sys, tls.awslc.Live.
- After editing deps or grants, run blood pkg lock. Update .blood-version manually when upgrading.

## Example (compiled with Blood v0.0.28)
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
