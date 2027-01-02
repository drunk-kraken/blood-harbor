---
order: 19
version: v0.0.30
date: 2027-01-02
title: Turn a Plain Text List into a Checklist with a Small Script
h1: Turn a plain text list into a checklist with a small script
description: Turn a plain list into a checklist with boxes you can tick, or into numbered steps. Copy a free script or ask an AI to write one, without changing your original file.
keyword: turn a list into a checklist
summary: Turn a plain list into a checklist with boxes you can tick, or into numbered steps. Copy a free script or ask an AI to write one, without changing your original file.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: remove-duplicate-lines, split-a-text-file, simple-shopping-list-terminal, count-words-in-a-text-file
---

# Turn a plain text list into a checklist with a small script

Adding a checkbox to every line of a packing list gets old pretty fast. This script takes a list with one item per line and writes a new file with a checkbox in front of each item. It can also number the lines, which is handy for recipes or cleaning instructions. Write down what goes in the cargo hold and let the little script do the typing.

Copy the script below, or paste the prompt further down into an AI assistant and ask it to write one. The script is written in Blood. Unofficial, by The Drunk Kraken.

> **Heads up: Blood is pre-alpha.** The version used here is 0.0.30. Blood changes often and does not promise that old code keeps working before version 1.0. These scripts are small personal tools, so if an update breaks one, you lose nothing important. Check your version with `blood --version`.

This page assumes you've barely used a terminal. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) shows you how to open one and run a very small script.

Checked with Blood 0.0.30 on Linux.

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

You should see `blood 0.0.30` or newer. If you see `blood: command not found`, run the `export PATH` line again. The longer version is in [how to install Blood](https://drunk-kraken.github.io/blood-harbor/guides/install-blood/).

On Windows, Blood is experimental. The easiest path is WSL (Windows Subsystem for Linux), using the Ubuntu terminal.

## Step 2: create the project

~~~sh
blood new checklist
cd checklist
~~~

The first command creates a folder called `checklist`. The second takes you inside it.

## Step 3: paste the script

Open `main.blood` in a plain text editor, delete what's there, and paste this:

~~~blood
// Turn a plain list into a checklist. Unofficial, by The Drunk Kraken.
// Usage: blood run -- list.txt
//        blood run -- list.txt numbered
namespace checklist

pub fn make_checklist(input: str, numbered: bool) -> Vec<str> {
    let result: Vec<str> = []
    let number: u64 = 1
    for line in input.lines() {
        let item = line.trim()
        if !item.is_empty() {
            if numbered {
                result.push("$number. $item")
            } else {
                result.push("- [ ] $item")
            }
            number += 1
        }
    }
    result
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let args = std.os.args()
    if args.len() > 2 || (args.len() == 2 && args[1] != "numbered") {
        std.sys.Stdio.eprintln("Use: blood run -- list.txt, or add numbered at the end.")
        return 1
    }
    let filename = if args.len() > 0 { args[0].clone() } else { "list.txt" }
    let numbered = args.len() == 2
    let output = if numbered { "$filename.numbered.txt" } else { "$filename.checklist.md" }

    try {
        let input = std.sys.Fs.read_text(filename)?
        let items = make_checklist(input, numbered)
        if items.is_empty() {
            std.sys.Stdio.write_out("$filename has no items. Nothing was written.\n")?
            return 0
        }
        if std.sys.Fs.exists(output)? {
            std.sys.Stdio.eprintln("$output already exists. Move or delete it, or use another input file. Nothing was written.")
            return 1
        }

        let content = ""
        for item in items {
            content.push("$item\n")
        }
        std.sys.write_text(output, content)?
        std.sys.Stdio.write_out("Created $output\n")?
        std.sys.Stdio.write_out("Added ${items.len()} items.\n")?
        std.sys.Stdio.write_out("The original $filename is unchanged.\n")?
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Could not convert $filename. Check that the file is a plain text file in the project folder and that you can save files there.")
            1
        }
    }
}

test "makes a checklist and skips blank lines" {
    let items = make_checklist("Pack a hat\n\n  Fill water bottle  \nTake snacks\n", false)
    assert std.text.join(items, ",") == "- [ ] Pack a hat,- [ ] Fill water bottle,- [ ] Take snacks"
}

test "numbers only the lines with items" {
    let items = make_checklist("Wash hands\n\nCut apples\n", true)
    assert std.text.join(items, ",") == "1. Wash hands,2. Cut apples"
}
~~~

Save the file. Then open `package.blood` in the same folder and make it match this:

~~~text
Package {
    name: "checklist"
    version: "0.1.0"
    entry: "checklist.main"
    toolchain: "0.0.30"
}
~~~

## Step 4: create your list

In the same folder, create `list.txt` and paste this:

~~~text
Pack a hat
Fill a water bottle

  Take some snacks
Lock the door
~~~

Use a plain text editor and write one item per line. Word documents won't work unless you save them as plain text first.

## Step 5: run it

~~~sh
blood run
~~~

Blood 0.0.30 prints:

~~~text
Created list.txt.checklist.md
Added 4 items.
The original list.txt is unchanged.
~~~

Open the new `list.txt.checklist.md` file in the same folder:

~~~text
- [ ] Pack a hat
- [ ] Fill a water bottle
- [ ] Take some snacks
- [ ] Lock the door
~~~

The file uses Markdown, a simple way to format text. Apps like GitHub turn each `- [ ]` into a checkbox when they preview the file. In a plain text editor you'll just see the brackets and can type an `x` between them when you finish an item. The script skipped the blank line and removed extra spaces at the beginning and end of each item.

## Change one thing

To get numbered steps instead, run:

~~~sh
blood run -- list.txt numbered
~~~

This saves a separate file, `list.txt.numbered.txt`, so you can keep the checklist too:

~~~text
Created list.txt.numbered.txt
Added 4 items.
The original list.txt is unchanged.
~~~

The numbered file starts at 1 and numbers only the lines that have an item. Both versions keep your items in the original order.

To convert your own list, copy your file into the project folder and use its name. If the name has spaces, put quotes around it, like `blood run -- "my chores.txt"`.

## Ask an AI to write it for you

Give an AI coding assistant this prompt. If it can read files, point it to `AGENTS.md`, the rules file that `blood new` puts in the project. AI models have seen little Blood and sometimes write code from other languages.

~~~text
Write a small script in the Blood programming language, version 0.0.30.
Task: turn a plain text list with one item per line into a checklist.
Rules:
- With no arguments, read list.txt.
- With blood run -- chores.txt, read chores.txt.
- Put "- [ ] " in front of each item and save the result in a new file named after the input file plus .checklist.md, such as list.txt.checklist.md.
- With blood run -- chores.txt numbered, number the items starting at 1, like "1. Take out the trash", and save the result in a new file ending in .numbered.txt.
- Remove spaces at the beginning and end of each line, and skip blank lines.
- Keep all items in their original order, including repeated items.
- Never change the original file.
- If the output file already exists, stop and tell me without overwriting it.
- Print how many items were added.
- If the file is empty or missing, print a short friendly message.
Follow the Blood 0.0.30 syntax in AGENTS.md. Do not use syntax from Rust or Go.
~~~

Try any script an AI gives you on the small example above first, so you know what the answer should be.

## If something goes wrong

- `blood: command not found`: the terminal cannot find Blood. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- `no Blood workspace or package found`: you are not inside the script folder. Use `cd` to go in, and check with `ls` that you see `main.blood`.
- `... already exists`: the script found a file from an earlier run. Move or rename that file if you want to keep it, then try again.
- `Could not convert ...`: check the file name with `ls`, and make sure it's a plain text file saved as UTF-8. Also check that you can save files in that folder.
- `Use: blood run -- list.txt ...`: the only option after the file name is `numbered`. Put quotes around file names with spaces.
- Red error text after you edited the file: Blood points at the line and often suggests a fix. Undo your last change, save, and run again.
- A newer Blood refuses the code: run `blood toolchain install 0.0.30`, since `package.blood` asks for that version.

Still stuck? Paste the error message into the [Blood error decoder](https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/). It explains the likely cause and the fix in plain words.

## FAQ

**Does the script change my original list?**
No. It reads your list and saves the checklist as a separate file.

**How do I tick off an item?**
Open the .md file in an app that supports Markdown checklists, or preview it on GitHub. In a plain text editor, put an x between the brackets to mark an item as done.

**What happens to repeated items?**
The script keeps them, because you might want the same step twice in a recipe or a routine.

**Can I print the result?**
Yes. Open the new file and print it from your text editor, or copy the checklist into a document first.

**Do I need to know Blood?**
No. Copy the script and use your own text file. You can ask an AI assistant for changes using the prompt on this page.

## Get the free templates

The script on this page is free to copy. You can also get the [ready-made checklist maker on GitHub](https://github.com/drunk-kraken/everyday-scripts-for-beginners/tree/main/turn-a-list-into-a-checklist), with the example file included.

The [free beginner templates](https://drunk-kraken.github.io/blood-harbor/downloads/blood-beginner-templates-v0.0.30.zip) have a hello script and a script that sorts a downloads folder, both tested with Blood 0.0.30.

## Want more scripts?

- [Blood for the Curious: 10 Everyday Scripts](https://whop.com/blueprint-kits/blood-for-the-curious-10-everyday-scripts-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=checklist-curious) is a separate collection of scripts, each with a step-by-step tutorial. It costs USD 5.
- Prefer to write your own scripts with an AI assistant? [AI Prompts for Everyday Blood Scripts](https://whop.com/blueprint-kits/ai-prompts-for-everyday-blood-scripts-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=checklist-prompts) costs USD 9.

Use code **BLOODLAUNCH** for 20% off Blood for the Curious (USD 4 instead of USD 5) and the Everything Bundle until January 11, 2027, 23:59 (UTC-3). The code does not apply to AI Prompts for Everyday Blood Scripts, which stays at USD 9.

Next stop, if you want the whole treasure chest: the Everything Bundle is on [Gumroad](https://blueprintkits.gumroad.com/l/yiztwj?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=checklist-bundle). You can also look for it in the [Blueprint Kits store on Whop](https://whop.com/blueprint-kits/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=checklist-bundle).

All of these are unofficial and made by The Drunk Kraken.

## More beginner guides

New to all this? The [Start here](https://drunk-kraken.github.io/blood-harbor/start/) page explains what Blood is. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) walks through installing and running a tiny hello script. [Automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) sorts a downloads folder by file type.

More everyday tasks: [split a big text file](https://drunk-kraken.github.io/blood-harbor/guides/split-a-text-file/), [count words in a text file](https://drunk-kraken.github.io/blood-harbor/guides/count-words-in-a-text-file/), [batch rename photos](https://drunk-kraken.github.io/blood-harbor/guides/batch-rename-photos/), [random dinner generator](https://drunk-kraken.github.io/blood-harbor/guides/random-dinner-generator/), [remove duplicate lines](https://drunk-kraken.github.io/blood-harbor/guides/remove-duplicate-lines/), [make a shopping list in the terminal](https://drunk-kraken.github.io/blood-harbor/guides/simple-shopping-list-terminal/).
