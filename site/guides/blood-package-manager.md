---
order: 6
title: Blood Package Manager: blood pkg, Dependencies and Git Packages · Blood Harbor
h1: The Blood package manager: blood pkg explained
description: How the Blood package manager works in v0.0.26: blood pkg add, remove, update and lock, first-party vs community Git packages, capability approvals, workspaces, and publishing a library without a registry.
keyword: blood package manager, blood pkg add, blood packages, blood dependencies
summary: Add first-party and Git packages with blood pkg, approve capabilities, and publish a library without a registry.
cta: Starter Templates
cta_text: Start from a project that already wires its dependencies:
packages: csv, http, regex, progress_bar, batatui
tools: blood-pkg-index
related: install-blood, blood-ai-coding-agents, deploy-blood-program
---

# The Blood package manager: blood pkg explained

Blood has a package manager, `blood pkg`, but **no central registry**. Blood's own libraries ship with the compiler release, and community libraries are added straight from Git repositories. This guide shows both, including the capability approval that surprises most newcomers. This guide covers Blood 0.0.26.

## The commands

~~~sh
blood pkg add csv                      # one of Blood's own packages
blood pkg add github:owner/repo@v1.0.0 # a Git tag or 40-hex SHA
blood pkg add ../local-lib             # a workspace member
blood pkg remove NAME
blood pkg update [NAME]
blood pkg lock
blood pkg fetch
blood pkg why NAME
blood pkg info NAME
~~~

## Add a first-party package

Inside a project created with `blood new`:

~~~sh
blood pkg add csv
~~~

~~~text
pkg: added csv
  Dep { name: "csv", source: .Blood }
  + csv 0.1.0 (427981f4d5a5)
~~~

`package.blood` now lists the dependency, and `package.lock` pins the exact commit:

~~~blood
Package {
    name: "app"
    version: "0.1.0"
    entry: "app.main"
    deps: [Dep { name: "csv", source: .Blood }]
}
~~~

`.Blood` means "from Blood's own repository, at the tag matching my compiler version". That is why `csv@ref` or `--tag` are refused for first-party packages.

Use it in code by its full path; there are no imports:

~~~blood
test "csv rows" {
    let data = std.bytes.of_str("name,age\njack,3\n")
    assert csv.count_rows(data, csv.Options.rfc4180())? == 2
}
~~~

To see what a package offers:

~~~sh
blood map 'csv.*' --docs
blood pkg info csv
blood pkg why csv
~~~

## Add a community package from Git

Community packages need a revision: a tag or a full commit SHA. Some live in a subfolder, which needs `--path`:

~~~sh
blood pkg add github:elcoosp/aorte@v0.1.1 --path aorte
~~~

Without a revision, Blood refuses:

~~~text
pkg: Git dependency 'aorte' requires a revision selector (@ref, --tag, --branch, or --rev)
~~~

The [Blood Harbor package index](../../packages/) lists community packages with the exact install command for each, ready to copy. The [blood-pkg-index](../../tools/#blood-pkg-index) command-line tool searches the same list.

## Capability approvals

Some packages need access to the host, such as the network or the file system. Blood asks you to approve that access instead of granting it silently. Adding [http](../../packages/http/):

~~~text
pkg: authority approval required (no files modified)
  direct dependency 'http' requires caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler]
    manifest: Dep { name: "http", source: .Blood, caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler] }
    flags:    --caps Clock,Fs,Net,Process,Random,Scheduler
  transitive dependency 'schedule' (via http -> schedule) requires caps: [.Clock]
    grants:   Grant { via: ["http", "schedule"], caps: [.Clock] }
  transitive dependency 'tls' (via http -> tls) requires caps: [.Fs]
    grants:   Grant { via: ["http", "tls"], caps: [.Fs] }
  transitive dependency 'tls.io' (via http -> tls.io) requires caps: [.Fs, .Net]
    grants:   Grant { via: ["http", "tls.io"], caps: [.Fs, .Net] }
~~~

The output above was recorded on Blood 0.0.26. Since Blood 0.0.27, every Grant needs a `source` field. On Blood 0.0.28, these grants are:

~~~blood
Grant { via: ["http", "schedule"], source: .Blood, caps: [.Clock] }
Grant { via: ["http", "tls"], source: .Blood, caps: [.Fs] }
Grant { via: ["http", "tls.io"], source: .Blood, caps: [.Fs, .Net] }
~~~

Nothing was changed. Add the lines it prints to `package.blood`, including `source` on every Grant, then run `blood pkg lock`. Capabilities are `.Fs`, `.Net`, `.Process`, `.Env`, `.Stdio`, `.Tty`, `.Clock`, `.Random`, `.Db` and `.Scheduler`.

Packages that call C code ask for `allow_ffi`:

~~~text
  direct dependency 'batatui' requires allow_ffi: true (ffi (0 c_sources, 0 libs))
    flags:    --allow-ffi
~~~

## Workspaces

A `workspace.blood` groups several packages:

~~~blood
Workspace { members: ["app", "pkg/*"] }
~~~

Commands then cover every member unless you name what to check or test. `blood new --workspace` creates one, and `blood new mylib --lib` creates a library.

## Publish a library

There is no registry to publish to. Create a library, push it to Git and tag it:

~~~sh
blood new mylib --lib
git tag v0.1.0 && git push --tags
~~~

Others add it with `blood pkg add github:owner/mylib@v0.1.0`, plus `--path` if it lives in a subfolder. Keep example programs in a separate workspace member: a `main` inside the library package needs its host access granted wherever it is fetched.

## Upgrading packages with the compiler

First-party packages lock to the compiler's release tag. After changing the compiler version, run `blood pkg update` so they follow it.

## See also

- [Blood Harbor packages](../../packages/): first-party and community libraries with install commands
- [How to install Blood](../install-blood/)
- [Deploy a Blood program](../deploy-blood-program/)
