---
order: 14
version: v0.0.28
date: 2026-12-30
title: Random Dinner Generator: Pick Tonight's Meal from Your List
h1: Random dinner generator: let a small script pick tonight's meal
description: Can't decide what to eat tonight? A small script picks a random dinner from your own list. Copy it or ask an AI to write it. Step by step.
keyword: random dinner generator
summary: Can't decide what to eat tonight? A small script picks a random dinner from your own list. Copy it or ask an AI to write it. Step by step.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: batch-rename-photos, count-words-in-a-text-file, sum-by-category-csv, simple-shopping-list-terminal
---

# Random dinner generator: let a small script pick tonight's meal

"What should we eat tonight?" can take longer than cooking. If you keep a short list of meals you like, a small script can pick one at random and settle it.

You can copy the script below, or paste the prompt on this page into an AI assistant and ask it to write one for you. The script here is written in Blood, a new programming language. It is unofficial, by The Drunk Kraken.

> **Heads up: Blood is pre-alpha.** The version used here is 0.0.28. Blood changes often and does not promise that old code keeps working before version 1.0. These scripts are small personal tools, so if an update breaks one, you lose nothing important. Check your version with `blood --version`.

This page is for people who have barely used a terminal. If you have never run a script, start with [your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/).

Checked with Blood 0.0.28 on Linux.

## Step 1: install Blood

Skip this if Blood already runs on your computer.

First check for Clang, a helper program Blood uses to build your scripts:

~~~sh
clang --version
~~~

If it says "command not found", install it. On macOS run `xcode-select --install` and accept the popup. On Ubuntu or WSL run `sudo apt install clang`.

Then install Blood:

~~~sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh && sh install.sh
export PATH="$HOME/.blood/bin:$PATH"
blood --version
~~~

You should see `blood 0.0.28` or newer. If you see `blood: command not found`, run the `export PATH` line again. The longer version is in [how to install Blood](https://drunk-kraken.github.io/blood-harbor/guides/install-blood/).

On Windows, Blood is experimental. The easiest path is WSL (Windows Subsystem for Linux), using the Ubuntu terminal.

## Step 2: create the project

~~~sh
blood new dinner
cd dinner
~~~

`blood new` makes a folder called `dinner`, and `cd` takes you inside it. Inside there is `main.blood`, which holds the code, and `package.blood`, a small label with the project name.

## Step 3: paste the script

Open `main.blood` in any plain text editor, delete what is there, and paste this:

~~~blood
// 10 Dinner picker: let the computer pick tonight's dinner from your list. Unofficial, by The Drunk Kraken.
// blood run        picks one idea at random
// blood run -- 3   shows 3 different ideas
namespace dinner

pub fn pick(ideas: Vec<str>, count: u64, seed: u64) -> Vec<str> {
    let pool = ideas.clone()
    let rng = std.rand.Rng { state: seed | 1 }
    let out: Vec<str> = []
    let n = if count < pool.len() { count } else { pool.len() }
    for _ in 0..n {
        let i = rng.below(pool.len())
        out.push(pool[i].clone())
        // swap the chosen idea to the end and shrink the pool, so it is not picked twice
        let last = pool.len() - 1
        let tmp = pool[last].clone()
        pool[last] = pool[i].clone()
        pool[i] = tmp
        let _ = pool.pop() ?? ""
    }
    out
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio, std.sys.Clock } {
    let path = "ideas.txt"
    let args = std.os.args()
    let count = if args.len() > 0 { std.num.parse_u64(args[0]) ?? 1 } else { 1 }
    try {
        let ideas: Vec<str> = []
        for line in std.sys.Fs.read_text(path)?.lines() {
            if !line.trim().is_empty() { ideas.push(line.trim()) }
        }
        if ideas.is_empty() {
            std.sys.Stdio.write_out("Your ideas.txt is empty. Write one dinner idea per line.\n")?
            return 0
        }
        let seed = std.time.wall_ns().to_u64()
        let chosen = pick(ideas, count, seed)
        if chosen.len() == 1 {
            std.sys.Stdio.write_out("Tonight's dinner: ${chosen[0]}\n")?
        } else {
            std.sys.Stdio.write_out("Dinner ideas:\n")?
            for c in chosen { std.sys.Stdio.write_out("  - $c\n")? }
        }
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Could not read $path. Is it in the same folder as main.blood?")
            1
        }
    }
}

test "picks different ideas" {
    let ideas: Vec<str> = ["Pizza", "Soup", "Tacos", "Salad"]
    let three = pick(ideas, 3, 42)
    assert three.len() == 3
    assert three[0] != three[1] && three[1] != three[2] && three[0] != three[2]
    assert pick(ideas, 10, 7).len() == 4
}
~~~

Save the file. Then check that `package.blood` looks like this:

~~~text
Package {
    name: "dinner"
    version: "0.1.0"
    entry: "dinner.main"
    toolchain: "0.0.28"
}
~~~

## Step 4: write your dinner list

Create a file called `ideas.txt` in the same folder as `main.blood`, with one dinner idea per line. For example:

~~~text
Pizza
Lentil soup
Tacos
Veggie stir fry
Pasta with tomato sauce
Rice and beans
~~~

## Step 5: run it

~~~sh
blood run
~~~

One possible result with Blood 0.0.28 (yours will change from run to run):

~~~text
Tonight's dinner: Tacos
~~~

To see a few ideas instead of one, add a number after `blood run --`:

~~~text
$ blood run -- 3
Dinner ideas:
  - Pasta with tomato sauce
  - Veggie stir fry
  - Tacos
~~~

If `ideas.txt` is empty, the script tells you:

~~~text
Your ideas.txt is empty. Write one dinner idea per line.
~~~

## Change one thing

Open `ideas.txt`, delete the meals you don't like, add your favorites, save, and run `blood run` again. You don't need to touch the code.

## Ask an AI to write it for you

Paste this into an AI coding assistant. If the assistant can read files, also give it the rules file that `blood new` writes into the project (`AGENTS.md`), because most AI models have seen little Blood and sometimes mix in code from other languages.

~~~text
Write a small script in the Blood programming language, version 0.0.28.
Task: pick tonight's dinner at random from a list in a file called ideas.txt, one idea per line.
Rules:
- blood run picks one idea and prints: Tonight's dinner: Tacos
- blood run -- 3 shows 3 different ideas, never the same one twice.
- Skip empty lines.
- If ideas.txt is empty, print a short friendly message.
- If ideas.txt is missing, print a short friendly message instead of a crash.
Follow the Blood 0.0.28 syntax in AGENTS.md. Do not use syntax from Rust or Go.
~~~

Run the result a few times and check that it only prints meals from your list.

## If something goes wrong

- `blood: command not found`: the terminal cannot find Blood. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- `no Blood workspace or package found`: you are not inside the script folder. Use `cd` to go in, and check with `ls` that you see `main.blood`.
- `Could not read ideas.txt. Is it in the same folder as main.blood?`: the file is missing or has another name. Run `ls` to see the files in the folder.
- Red error text after you edited the file: Blood points at the line and often suggests a fix. Undo your last change, save, and run again.
- A newer Blood refuses the code: run `blood toolchain install 0.0.28`, since `package.blood` asks for that version.

Still stuck? Paste the error message into the [Blood error decoder](https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/). It explains the likely cause and the fix in plain words.

## FAQ

**Will it pick the same dinner twice in a row?**
It can. Each run picks at random, so repeats happen. Run it again if you don't like the answer.

**Can it suggest more than one idea?**
Yes. Run blood run -- 3 and it shows three different ideas from your list.

**Can I use it for lunch or for choosing a movie?**
Yes. The script just picks lines from ideas.txt, so you can put anything in that file, one option per line.

**Do I need to know how to program?**
No. Copy the script, write your own list in ideas.txt, and run it.


## Get the free templates

The script on this page is free to copy. If you want ready-made project folders, the [free beginner templates](https://drunk-kraken.github.io/blood-harbor/downloads/blood-beginner-templates-v0.0.28.zip) have a hello script and a script that sorts a downloads folder, both tested with Blood 0.0.28.

If you liked this one, [Blood for the Curious: 10 Everyday Scripts](https://whop.com/checkout/ch_Dh0KlxyMve5whlX/) has this script and nine more, each with a step-by-step tutorial. It costs USD 5. Unofficial, by The Drunk Kraken.

## More beginner guides

New to all this? The [Start here](https://drunk-kraken.github.io/blood-harbor/start/) page explains what Blood is. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) walks through installing and running a tiny hello script. [Automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) sorts a downloads folder by file type.

More everyday tasks: [batch rename photos](https://drunk-kraken.github.io/blood-harbor/guides/batch-rename-photos/), [count words in a text file](https://drunk-kraken.github.io/blood-harbor/guides/count-words-in-a-text-file/), [sum by category from a CSV](https://drunk-kraken.github.io/blood-harbor/guides/sum-by-category-csv/), [make a shopping list in the terminal](https://drunk-kraken.github.io/blood-harbor/guides/simple-shopping-list-terminal/).
