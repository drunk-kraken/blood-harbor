# blood-pkg-index (unofficial)

**by The Drunk Kraken**

A searchable index of [Blood](https://github.com/anomalyco/blood) packages, with the exact `blood pkg add` command for each one.

Blood has **no central package registry**. First-party packages ship with the compiler and are added by name (`blood pkg add csv`). Community packages are added straight from Git (`blood pkg add github:owner/repo@v1.0.0`). This index lists both, so you can find a package and copy the command. People have asked for a package index or a crates.io-style registry for Blood ([example on X](https://x.com/gubatron/status/2137368515581735139)).

> **Unofficial. Not affiliated with Anomaly or the Blood team.** Checked with Blood v0.0.25 on Linux x86-64 on Dec 28, 2026. Listing a package is not an audit or an endorsement.

## Use the CLI

Needs Node.js 18+.

```sh
git clone https://github.com/drunk-kraken/blood-harbor
cd blood-pkg-index

node bin/blood-pkg-index.mjs search sql
node bin/blood-pkg-index.mjs info bsoup
node bin/blood-pkg-index.mjs list --community
node bin/blood-pkg-index.mjs search json --json
```

```
$ node bin/blood-pkg-index.mjs info bsoup
bsoup  [community]
  Beautiful Soup port: parse, search and edit HTML and XML.
  blood pkg add github:dallas-ng/bsoup@v0.3.1 --path pkg/bsoup
  https://github.com/dallas-ng/bsoup
```

The machine-readable index is [`packages.json`](packages.json).

## How a Git dependency works

- Pin a tag (`@v0.1.3`) or a full commit (`@<40-hex sha>`). Blood refuses an unpinned Git dependency.
- If the repository name differs from the package name, pass `--name`, for example `--name humanize` for `humanize.blood`.
- If the package lives in a subfolder, pass `--path`, for example `--path pkg/bsoup`.
- If the package needs capabilities or FFI, `blood pkg add` prints the `Dep { ... }` and `Grant { ... }` lines to approve. Then run `blood pkg lock`.

See the official [packages guide](https://github.com/anomalyco/blood/blob/v0.0.25/docs/guide/packages.md).

## Community packages

Each install command below was run with `blood pkg add ... --dry-run` on Blood v0.0.25 and resolved to the listed package. Packages that need capabilities or FFI stop at the approval step, which is expected.

| Package | What it does | Install | Pin |
|---|---|---|---|
| [humanize](https://github.com/infinitytmbots/humanize.blood) | Numbers, byte sizes, durations and times as readable text. | `blood pkg add github:infinitytmbots/humanize.blood@v0.1.3 --name humanize` | v0.1.3 |
| [amqp](https://github.com/infinitytmbots/amqp.blood) | RabbitMQ and AMQP 0-9-1 client. | `blood pkg add github:infinitytmbots/amqp.blood@v0.1.2 --name amqp` | v0.1.2 |
| [aorte](https://github.com/elcoosp/aorte) | CLI layer: man pages, completions, config provenance and argv scanning. | `blood pkg add github:elcoosp/aorte@v0.1.1 --path aorte` | v0.1.1 |
| [batatui](https://github.com/orhun/batatui) | Terminal UI library, a rewrite of Ratatui. | `blood pkg add github:orhun/batatui@v0.1.0` | v0.1.0 |
| [mail](https://github.com/simciudev/blood-mail) | Email over SMTP or 11 provider APIs, with HTML templates. | `blood pkg add github:simciudev/blood-mail@v0.2.0 --name mail --path mail` | v0.2.0 |
| [bsoup](https://github.com/dallas-ng/bsoup) | Beautiful Soup port: parse, search and edit HTML and XML. | `blood pkg add github:dallas-ng/bsoup@v0.3.1 --path pkg/bsoup` | v0.3.1 |
| [clot](https://github.com/elcoosp/clot) | Struct-first ORM with typed SQLite entities and migrations. | `blood pkg add github:elcoosp/clot@v0.15.0 --path pkg/clot` | v0.15.0 |
| [spatter](https://github.com/rvcas/spatter) | Drizzle-like type-safe SQL query builder. | `blood pkg add github:rvcas/spatter@7e1a68dfb01dbce2779e3299ffa947d6d9a753db` | 7e1a68dfb01d |
| [progress_bar](https://github.com/satyakwok/progress_bar) | Progress bars and spinners for the terminal. | `blood pkg add github:satyakwok/progress_bar@v0.1.0` | v0.1.0 |
| [thrombin](https://github.com/elcoosp/thrombin) | Structured error handling with terminal, JSON and CI renderers. | `blood pkg add github:elcoosp/thrombin@v0.1.0 --path thrombin` | v0.1.0 |
| [tofu](https://github.com/immannino/tofu) | Database-agnostic SQL schema migrations. | `blood pkg add github:immannino/tofu@v0.1.1` | v0.1.1 |
| [phonenumber](https://github.com/distortriver/libphonenumber.blood) | Parse, validate and format phone numbers (libphonenumber port). | `blood pkg add github:distortriver/libphonenumber.blood@v0.1.0 --name phonenumber` | v0.1.0 |
| [partial_json](https://github.com/satyakwok/partial_json) | Read JSON while it is still arriving. | `blood pkg add github:satyakwok/partial_json@v0.1.0` | v0.1.0 |
| [procnet](https://github.com/ebastos/blood-procnet) | Process and TCP socket introspection on macOS and Linux. | `blood pkg add github:ebastos/blood-procnet@v0.2.1 --name procnet` | v0.2.1 |
| [kardio](https://github.com/dzmitrys-dev/kardio) | Pre-alpha web framework with scaffolding and contract checks. | `blood pkg add github:dzmitrys-dev/kardio@c572361cd84c224e9ec0f18545fe91e33c7ca1a5` | c572361cd84c |
| [heme](https://github.com/carlosxfelipe/heme) | FastAPI-inspired HTTP API framework with OpenAPI schemas. | `blood pkg add github:carlosxfelipe/heme@e44a0cf277fa41cd30fbd1f6fbdedbb4501f314d` | e44a0cf277fa |

Not listed: `Logan9312/Bloodcord` v0.7.1, which failed to resolve on v0.0.25 (`cannot grant 'http' capability .Fs: exceeds own caps ceiling`).

More community projects: [HOL's Awesome Blood](https://github.com/hashgraph-online/awesome-blood).

## First-party packages

| Package | What it does | Install | Version |
|---|---|---|---|
| [abi](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/abi) | Layout calculation and header generation for C11, Metal, WGSL and HLSL. | `blood pkg add abi` | v0.0.25 |
| [ansi](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/ansi) | Terminal control sequence scanner shared by renderers and the TTY host. | `blood pkg add ansi` | v0.0.25 |
| [arrow](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/arrow) | Apache Arrow columnar arrays, validity bitmaps and zero-copy slicing. | `blood pkg add arrow` | v0.0.25 |
| [audio](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/audio) | Zero-allocation studio DSP, synthesizer racks and a score DSL. | `blood pkg add audio` | v0.0.25 |
| [binfmt](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/binfmt) | Readers and writers for native toolchain binary formats. | `blood pkg add binfmt` | v0.0.25 |
| [bitmap](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/bitmap) | Dense and Roaring bitmaps with SIMD set operations. | `blood pkg add bitmap` | v0.0.25 |
| [blas](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/blas) | BLAS level 1, 2 and 3 linear algebra. | `blood pkg add blas` | v0.0.25 |
| [bls](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/bls) | BLS signatures (cryptography, unaudited). | `blood pkg add bls` | v0.0.25 |
| [brotli](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/brotli) | RFC 7932 Brotli decoder. | `blood pkg add brotli` | v0.0.25 |
| [bsqlite](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/bsqlite) | SQLite 3 reader, transaction engine and WAL writer. | `blood pkg add bsqlite` | v0.0.25 |
| [cache](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/cache) | Bounded generic caches: LRU, sharded LRU and loading caches. | `blood pkg add cache` | v0.0.25 |
| [cbor](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/cbor) | RFC 8949 CBOR encoder and bounded decoder. | `blood pkg add cbor` | v0.0.25 |
| [color](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/color) | Color science: spaces, conversions and parsing. | `blood pkg add color` | v0.0.25 |
| [config](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/config) | .env and TOML configuration with provenance and layered merging. | `blood pkg add config` | v0.0.25 |
| [core](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/core) | Shared value types and content-addressed helpers. | `blood pkg add core` | v0.0.25 |
| [csv](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/csv) | Byte-oriented CSV and TSV reader and writer. | `blood pkg add csv` | v0.0.25 |
| [decimal](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/decimal) | Exact base-10 decimal arithmetic for money. | `blood pkg add decimal` | v0.0.25 |
| [diff](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/diff) | Compare bytes, write and apply unified patches. | `blood pkg add diff` | v0.0.25 |
| [ffv1](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/ffv1) | Encode or decode one lossless FFV1 video frame in memory. | `blood pkg add ffv1` | v0.0.25 |
| [flac](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/flac) | Read and write native FLAC streams in memory. | `blood pkg add flac` | v0.0.25 |
| [fuzzy](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/fuzzy) | Scored Smith-Waterman fuzzy matcher and ranker for pickers. | `blood pkg add fuzzy` | v0.0.25 |
| [gguf](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/gguf) | GGUF v2/v3 header, metadata and tensor-table reader. | `blood pkg add gguf` | v0.0.25 |
| [git](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/git) | Read-only local Git library. | `blood pkg add git` | v0.0.25 |
| [gpu](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/gpu) | Core primitives for GPU hosts. | `blood pkg add gpu` | v0.0.25 |
| [grammar](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/grammar) | Constrained decoding with JSON Schema, regex and EBNF grammars. | `blood pkg add grammar` | v0.0.25 |
| [graph](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/graph) | Directed and undirected graphs and core graph algorithms. | `blood pkg add graph` | v0.0.25 |
| [grpc](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/grpc) | gRPC support. | `blood pkg add grpc` | v0.0.25 |
| [html](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/html) | HTML character references and sealed Html, Css, Js and Url types. | `blood pkg add html` | v0.0.25 |
| [http](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/http) | HTTP client and server, routing, SSE and WebSocket. | `blood pkg add http` | v0.0.25 |
| [image](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/image) | Image decoding to RGBA. | `blood pkg add image` | v0.0.25 |
| [jni](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/jni) | JNI 1.6 bindings. | `blood pkg add jni` | v0.0.25 |
| [jsonrpc](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/jsonrpc) | Transport-independent JSON-RPC 2.0. | `blood pkg add jsonrpc` | v0.0.25 |
| [jwt](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/jwt) | JSON Web Tokens (cryptography, unaudited). | `blood pkg add jwt` | v0.0.25 |
| [kmeans](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/kmeans) | k-means clustering over f32 or f64 samples. | `blood pkg add kmeans` | v0.0.25 |
| [kv](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/kv) | LSM key/value engine with WAL and sorted tables. | `blood pkg add kv` | v0.0.25 |
| [kzg](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/kzg) | KZG commitments (cryptography, unaudited). | `blood pkg add kzg` | v0.0.25 |
| [log](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/log) | Structured logging sinks and combinators. | `blood pkg add log` | v0.0.25 |
| [lua](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/lua) | Sandboxed Lua 5.1 interpreter (early). | `blood pkg add lua` | v0.0.25 |
| [lz4](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/lz4) | LZ4 block and frame compression. | `blood pkg add lz4` | v0.0.25 |
| [materials](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/materials) | OpenPBR material catalog. | `blood pkg add materials` | v0.0.25 |
| [math](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/math) | 2D/3D vectors, matrices, quaternions and geometry. | `blood pkg add math` | v0.0.25 |
| [mcp](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/mcp) | Model Context Protocol server core. | `blood pkg add mcp` | v0.0.25 |
| [md](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/md) | Markdown renderer to HTML or a terminal. | `blood pkg add md` | v0.0.25 |
| [merkle](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/merkle) | Merkle trees. | `blood pkg add merkle` | v0.0.25 |
| [mermaid](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/mermaid) | Mermaid diagram parser, layout and SVG export. | `blood pkg add mermaid` | v0.0.25 |
| [metrics](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/metrics) | Prometheus-compatible metrics. | `blood pkg add metrics` | v0.0.25 |
| [motion](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/motion) | Motion primitives for UI, terminal apps and games. | `blood pkg add motion` | v0.0.25 |
| [msgpack](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/msgpack) | MessagePack encoder, decoder and streaming cursor. | `blood pkg add msgpack` | v0.0.25 |
| [noise](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/noise) | Seeded procedural noise. | `blood pkg add noise` | v0.0.25 |
| [objc](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/objc) | Objective-C interop. | `blood pkg add objc` | v0.0.25 |
| [otel](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/otel) | OpenTelemetry tracing and OTLP/HTTP exporter. | `blood pkg add otel` | v0.0.25 |
| [parquet](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/parquet) | Apache Parquet columnar reader. | `blood pkg add parquet` | v0.0.25 |
| [pdf](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/pdf) | PDF 1.4-1.7 parsing and text extraction. | `blood pkg add pdf` | v0.0.25 |
| [pg](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/pg) | PostgreSQL client. | `blood pkg add pg` | v0.0.25 |
| [pool](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/pool) | Bounded resource pools. | `blood pkg add pool` | v0.0.25 |
| [proto](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/proto) | Protobuf wire codecs. | `blood pkg add proto` | v0.0.25 |
| [pty](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/pty) | Pseudo-terminals for interactive child processes. | `blood pkg add pty` | v0.0.25 |
| [quic](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/quic) | QUIC v1 transport. | `blood pkg add quic` | v0.0.25 |
| [ratelimit](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/ratelimit) | Token-bucket and GCRA rate limiting. | `blood pkg add ratelimit` | v0.0.25 |
| [rational](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/rational) | Exact signed fractions. | `blood pkg add rational` | v0.0.25 |
| [redis](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/redis) | RESP2/RESP3 codec and Redis client. | `blood pkg add redis` | v0.0.25 |
| [regex](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/regex) | Regular expression engine. | `blood pkg add regex` | v0.0.25 |
| [schedule](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/schedule) | Composable retry and repeat schedules. | `blood pkg add schedule` | v0.0.25 |
| [secp256k1](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/secp256k1) | secp256k1 (cryptography, unaudited). | `blood pkg add secp256k1` | v0.0.25 |
| [semver](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/semver) | SemVer 2.0.0 parsing and ordering. | `blood pkg add semver` | v0.0.25 |
| [shader](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/shader) | WGSL fragment shaders as data. | `blood pkg add shader` | v0.0.25 |
| [sketch](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/sketch) | Probabilistic data structures and sketches. | `blood pkg add sketch` | v0.0.25 |
| [snappy](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/snappy) | Snappy compression. | `blood pkg add snappy` | v0.0.25 |
| [sql](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/sql) | SQL database interface for SQLite and PostgreSQL. | `blood pkg add sql` | v0.0.25 |
| [svg](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/svg) | SVG 1.1 parser and CPU renderer. | `blood pkg add svg` | v0.0.25 |
| [syntax](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/syntax) | Line-oriented syntax lexer for 13 languages. | `blood pkg add syntax` | v0.0.25 |
| [tar](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/tar) | USTAR, GNU and PAX tar reader and writer. | `blood pkg add tar` | v0.0.25 |
| [terminal](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/terminal) | Terminal cell model, frame encoder and input decoder. | `blood pkg add terminal` | v0.0.25 |
| [time](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/time) | TZif reader, POSIX TZ and named time zones. | `blood pkg add time` | v0.0.25 |
| [timeline](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/timeline) | Deterministic nanosecond timebase. | `blood pkg add timeline` | v0.0.25 |
| [tls](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/tls) | TLS (unaudited). | `blood pkg add tls` | v0.0.25 |
| [toml](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/toml) | TOML 1.1 parser, editor and formatter. | `blood pkg add toml` | v0.0.25 |
| [tree_sitter](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/tree_sitter) | Tree-sitter parser runtime. | `blood pkg add tree_sitter` | v0.0.25 |
| [trie](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/trie) | Radix tries and CIDR routing tables. | `blood pkg add trie` | v0.0.25 |
| [tui](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/tui) | Retained-frame terminal UI toolkit. | `blood pkg add tui` | v0.0.25 |
| [ui](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/ui) | Native GPU desktop UI. | `blood pkg add ui` | v0.0.25 |
| [uint](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/uint) | U128, U256 and U512 integers. | `blood pkg add uint` | v0.0.25 |
| [verify](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/verify) | Property testing, simulation and model checking. | `blood pkg add verify` | v0.0.25 |
| [vt](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/vt) | VT500/xterm terminal emulator. | `blood pkg add vt` | v0.0.25 |
| [walk](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/walk) | Directory walking. | `blood pkg add walk` | v0.0.25 |
| [watch](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/watch) | Recursive filesystem watcher. | `blood pkg add watch` | v0.0.25 |
| [xml](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/xml) | Incremental XML 1.0 token scanner. | `blood pkg add xml` | v0.0.25 |
| [xz](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/xz) | XZ stream codec. | `blood pkg add xz` | v0.0.25 |
| [yaml](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/yaml) | YAML 1.2 parser and emitter. | `blood pkg add yaml` | v0.0.25 |
| [zip](https://github.com/anomalyco/blood/tree/v0.0.25/pkg/zip) | ZIP reader and writer. | `blood pkg add zip` | v0.0.25 |

## Add a package

Open an issue or pull request with the repository, the package name, a tag or commit, and the subfolder if any.

## More Blood loot

- [Awesome Blood (unofficial)](https://github.com/drunk-kraken/awesome-blood): curated Blood resources, free tested examples, AGENTS.md Lite and a docs MCP server.
- [blood-docs](https://github.com/drunk-kraken/blood-docs): generate API docs for your Blood package.
- [Blood by Example](https://drunk-kraken.github.io/blood-by-example/): tested examples and tutorials.
- Ready-made projects: [Blood Starter Templates](https://whop.com/checkout/plan_LVd5EaOacVzd5?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene) (unofficial, paid).

## License

MIT, copyright The Drunk Kraken. Package names, descriptions and code belong to their authors.

**Unofficial. Not affiliated with Anomaly or the Blood team.**

## Blood Harbor website

This repository also hosts **Blood Harbor**, the unofficial Hugging Face-style hub for Blood: https://drunk-kraken.github.io/blood-harbor/ . The website source lives in [`site/`](site/), and the built site is published from the `gh-pages` branch. The package index above (`packages.json` and the CLI) is unchanged.

## Affiliate links

The "Deploy & host your Blood app" block is driven by [`site/affiliates.json`](site/affiliates.json). It can appear on the home page, `/tools/` and `/spaces/`, as listed in each block's `pages`. Only entries with `"active": true` are rendered, at most 3 per block, in file order. A block with no active entries is not rendered at all.

To activate a partner:

1. Put the partner's affiliate link in that entry's `"url"`.
2. Set `"affiliate": true` if the link earns a commission. The link is then rendered with `rel="sponsored noopener"`, tagged "affiliate", and the block shows the disclosure "Some links are sponsored/affiliate; they support this free index." A plain link keeps `"affiliate": false`.
3. Set `"active": true`.
4. Rebuild and publish: `cd site && python3 scripts/build.py`, then push `site/_site/` to the `gh-pages` branch.

Only `https://` URLs are rendered. Keep links as plain text: the site's Content-Security-Policy blocks third-party scripts, pixels and banners.
