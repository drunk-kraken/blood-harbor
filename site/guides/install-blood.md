---
order: 1
version: v0.0.30
title: How to Install Blood (macOS, Linux, Windows) · Blood Harbor
h1: How to install Blood on macOS, Linux and Windows
description: Install the Blood programming language v0.0.30 with the official installer on macOS, Linux or Windows, check it works, pin a compiler version per project, update, and fix common install problems.
keyword: install blood programming language, blood language install, blood windows
summary: Get the Blood compiler running on macOS, Linux or Windows, check it, and pin versions per project.
cta: Starter Templates
cta_text: Skip the setup and start from a ready project
packages: core
tools: blood-deploy-templates
related: blood-hello-world, blood-package-manager, blood-editor-lsp-setup
---

# How to install Blood on macOS, Linux and Windows

Blood is a new systems programming language from Anomaly, the team behind opencode. It is pre-alpha: the current release is **v0.0.30**, and there is no backward compatibility promised before 1.0. This guide installs the official compiler, checks that it works, and shows how to pin a version so a project keeps building when the language changes.

This guide describes installing Blood, currently v0.0.30. The compiler version and project version pinning were checked on Linux x86-64 with Blood 0.0.30.

## What you need

| Platform | Requirements |
|---|---|
| macOS 15+ on Apple Silicon | Xcode Command Line Tools; upstream Clang 18+ or Apple Clang 17+ |
| Linux x86-64 | glibc 2.27+, Clang 16+, an Intel Haswell or AMD Zen CPU or newer |
| Linux arm64 | glibc 2.27+, Clang 18+, an AWS Graviton2 or Raspberry Pi 5 CPU or newer |
| Windows 10/11 x86-64 | Experimental. LLVM (Clang 16+ and lld-link) and Visual Studio Build Tools |

Blood compiles through Clang, so install Clang first if `clang --version` prints nothing. On older CPUs, set `BLOOD_CPU=generic` before building.

## Install on macOS and Linux

Run the official installer:

~~~sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh &&
  sh install.sh
export PATH="$HOME/.blood/bin:$PATH"
~~~

Add the `export PATH` line to your shell profile (`~/.zshrc`, `~/.bashrc`) so new terminals find `blood`. The installer checks the download's SHA-256, installs under `~/.blood`, and accepts `--version X.Y.Z` to install an exact release and `--root DIR` to choose another folder.

## Install on Windows

Windows support is experimental in 0.x. Download the official PowerShell installer and run it:

~~~powershell
irm https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.ps1 -OutFile install.ps1
pwsh -File install.ps1 -Version latest
~~~

It needs no administrator rights, installs into `%LOCALAPPDATA%\Programs\Blood\` and adds its `bin` folder to your user PATH. Open a new terminal afterwards. On Windows, `blood update` and automatic toolchain downloads are not available yet: run the installer again to upgrade.

## Check the install

~~~sh
blood --version
~~~

With Blood 0.0.30, our Linux box prints:

~~~text
blood 0.0.30 (#b47e811c, store vintage #0a10e4f8)
~~~

Then create and run a first project:

~~~sh
blood new hello && cd hello
blood test
blood run
~~~

`blood new` creates `package.blood`, `main.blood` and an `AGENTS.md`. `blood test` runs the starter test and `blood run` prints `hello from hello`. The next guide, [Blood hello world](../blood-hello-world/), walks through that project line by line.

## Useful commands after installing

| Command | What it does |
|---|---|
| `blood guide` | Prints the built-in language guide |
| `blood guide list` | Lists guide topics: ownership, effects, packages, traps, upgrading and more |
| `blood guide std` | Compact standard library signature card |
| `blood update --check` | Tells you whether a newer release exists |
| `blood update` | Installs the latest release (macOS and Linux) |
| `blood toolchain list` | Lists installed compiler versions |

Blood sends no usage data and never checks for updates by itself. Since v0.0.23 the compiler cache lives outside your projects, in `~/.cache/blood` (`%LOCALAPPDATA%\blood\cache` on Windows).

## Pin a compiler version per project

Because Blood is pre-alpha, code that builds on v0.0.30 may not build on the next release. Pin the version in `package.blood` (or `workspace.blood`):

~~~sh
blood toolchain use 0.0.30
~~~

This writes `toolchain: "0.0.30"` (no `v`). When you run `blood` in that folder, it switches to the pinned version and asks before downloading a missing one. In CI or under a coding agent there is no terminal to answer, so set `BLOOD_TOOLCHAIN_AUTO=1` to allow the download, or install the version ahead of time with `blood toolchain install 0.0.30`.

## Common install problems

- **`blood: command not found`.** The PATH line is missing or the terminal was not restarted. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- **Linking fails.** Blood needs Clang 16 or newer to link programs. Linux arm64 and macOS arm64 need upstream Clang 18 or newer, or Apple Clang 17 or newer on macOS. Check `clang --version`.
- **Illegal instruction or a failed smoke run on Linux.** The CPU may be older than Haswell or Zen. Set `BLOOD_CPU=generic`.
- **Outside a project, `blood check` exits with code 2.** That is expected: `check`, `test` and `build` need a `package.blood` or `workspace.blood` in the folder or a parent.
- **WebAssembly builds fail to link.** Install `wasm-ld` (from LLVM's lld).

## Where to go next

- Write your first program: [Blood hello world](../blood-hello-world/)
- Add libraries: [Blood package manager](../blood-package-manager/)
- Set up your editor: [Blood editor and LSP setup](../blood-editor-lsp-setup/)
- Browse libraries in the [package index](../../packages/)
