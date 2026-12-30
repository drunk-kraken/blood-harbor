---
order: -3
version: v0.0.28
title: Your First Blood Script: A Beginner Tutorial Step by Step · Blood Harbor
h1: Your first Blood script: a beginner tutorial, step by step
description: Write and run your first Blood script with no programming background. What a terminal is, how to install Blood 0.0.28, how to create a project, run it, and change one thing to make it yours.
keyword: your first blood script, blood tutorial for beginners, learn blood programming language
summary: A gentle first Blood script for curious beginners: install, run, and change one thing.
cta: Blood for the Curious
cta_text: Want 10 everyday scripts like this one, each with a step-by-step tutorial?
related: automate-a-boring-task-with-blood, install-blood, blood-hello-world
---

# Your first Blood script: a beginner tutorial, step by step

New to Blood? This tutorial is for curious people who have never programmed much. You will install Blood, run a tiny script that says hello, and change one line to make it yours. Every command and output below was checked with **Blood 0.0.28**.

New here? The [Start here page](../../start/) explains what Blood is and why a curious person might try it.

## What you need

- A computer with macOS or Linux. On Windows, Blood is experimental; the easiest path is WSL (Windows Subsystem for Linux).
- A **terminal**: a window where you type commands instead of clicking. On macOS press Cmd + Space, type Terminal and press Enter. On Linux open the Terminal app.

Type `pwd` and press Enter. The terminal prints the folder you are in. That is all a terminal is: you type, it answers.

## Step 1: install Blood

First check for Clang, a helper Blood uses:

~~~sh
clang --version
~~~

If it says "command not found", install it: on macOS run `xcode-select --install`, on Ubuntu run `sudo apt install clang`.

Then install Blood:

~~~sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh && sh install.sh
export PATH="$HOME/.blood/bin:$PATH"
blood --version
~~~

You should see `blood 0.0.28` (or newer). If you see `blood: command not found`, run the `export PATH` line again. More detail is in [how to install Blood](../install-blood/).

## Step 2: create a project

~~~sh
blood new hello
cd hello
~~~

`blood new` makes a folder named `hello`. `cd hello` takes you inside it. Inside there is `main.blood`, which holds the code, and `package.blood`, a small label with the project name.

## Step 3: paste the template

Open `main.blood` in any plain text editor, delete what is there, and paste this template:

~~~blood
// 01 Hello: your first Blood script. Unofficial, by The Drunk Kraken.
namespace hello

pub fn greeting(name: str) -> str {
    "Hello, $name! Welcome aboard.\n"
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Stdio } {
    let args = std.os.args()
    let name = if args.len() > 0 { args[0].clone() } else { "curious human" }
    std.sys.Stdio.write_out(greeting(name)) ?? ()
    0
}

test "greets by name" {
    assert greeting("Sam") == "Hello, Sam! Welcome aboard.\n"
}
~~~

Save the file. If your `package.blood` does not have a `toolchain` line, you can add `toolchain: "0.0.28"` so the project keeps using this version.

## Step 4: run it

~~~sh
blood run
~~~

~~~text
$ blood run
Hello, curious human! Welcome aboard.
$ blood run -- Sam
Hello, Sam! Welcome aboard.
~~~

You ran your first Blood script.

## Step 5: change one thing

Find the line with `Welcome aboard`. Change it to `Nice to meet you`, save, and run `blood run` again:

~~~text
Hello, curious human! Nice to meet you.
Hello, Sam! Nice to meet you.
~~~

Any text between quotes can be changed the same way.

## What the code means, in plain words

- `namespace hello` gives the script a name.
- `pub fn greeting(name: str) -> str` is a small recipe that takes a name and returns a sentence. `$name` inside the quotes is replaced by the name.
- `pub fn main()` is where the script starts.
- `let args = std.os.args()` collects the words you typed after `blood run --`.
- `std.sys.Stdio.write_out(...)` prints text on the screen.
- `test "greets by name"` is a small check. Run `blood test` to run it.

## If something goes wrong

- **`blood: command not found`**: run `export PATH="$HOME/.blood/bin:$PATH"`.
- **Red error text after editing**: Blood points at the line and often suggests a fix. Undo your last change and compare with the template. You can also paste the error into the [Blood error decoder](../../tools/blood-error-decoder/).

## Next steps

- [Automate a boring task with Blood](../automate-a-boring-task-with-blood/): sort a messy downloads folder.
- Get the free [AGENTS.md Lite download](../../free/).
- Want more? [Blood for the Curious: 10 Everyday Scripts](https://whop.com/blueprint-kits/blood-for-the-curious-10-everyday-scripts-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=beginners&utm_content=guide-first-script) (USD 5) has 10 templates like this one, each with a step-by-step tutorial.
