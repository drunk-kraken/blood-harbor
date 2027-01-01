---
order: 13
version: v0.0.30
date: 2026-12-30
title: Count Words in a Text File with a Small Script
h1: Count words in a text file with a small script
description: Count the words and lines in any text file with a small script you can copy or ask an AI to write. Step by step for people new to the terminal.
keyword: count words in a text file
summary: Count the words and lines in any text file with a small script you can copy or ask an AI to write. Step by step for people new to the terminal.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: batch-rename-photos, random-dinner-generator, sum-by-category-csv, simple-shopping-list-terminal,split-a-text-file,remove-duplicate-lines
---

# Count words in a text file with a small script

Sometimes you need to know how long a text is: an essay, a draft, a pile of notes saved as a `.txt` file. A small script can count the words and lines in a second, without opening the file.

You can copy the script below, or paste the prompt on this page into an AI assistant and ask it to write one for you. The script here is written in Blood, a new programming language. It is unofficial, by The Drunk Kraken.

> **Heads up: Blood is pre-alpha.** The version used here is 0.0.30. Blood changes often and does not promise that old code keeps working before version 1.0. These scripts are small personal tools, so if an update breaks one, you lose nothing important. Check your version with `blood --version`.

This page is for people who have barely used a terminal. If you have never run a script, start with [your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/).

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
blood new word-count
cd word-count
~~~

`blood new` makes a folder called `word-count`, and `cd` takes you inside it. Inside there is `main.blood`, which holds the code, and `package.blood`, a small label with the project name.

## Step 3: paste the script

Open `main.blood` in any plain text editor, delete what is there, and paste this:

~~~blood
// 02 Word count: count the words and lines in a text file. Unofficial, by The Drunk Kraken.
namespace wordcount

pub fn count_words(text: str) -> u64 {
    text.split_whitespace().len()
}

pub fn count_lines(text: str) -> u64 {
    text.lines().len()
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let args = std.os.args()
    let path = if args.len() > 0 { args[0].clone() } else { "notes.txt" }
    try {
        let text = std.sys.Fs.read_text(path)?
        std.sys.Stdio.write_out("$path: ${count_words(text)} words, ${count_lines(text)} lines\n")?
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Could not read $path. Is the file name spelled right?")
            1
        }
    }
}

test "counts words and lines" {
    assert count_words("one two\nthree\n") == 3
    assert count_lines("one two\nthree\n") == 2
}
~~~

Save the file. Then check that `package.blood` looks like this:

~~~text
Package {
    name: "wordcount"
    version: "0.1.0"
    entry: "wordcount.main"
    toolchain: "0.0.30"
}
~~~

## Step 4: add a text file

Put a text file called `notes.txt` in the same folder as `main.blood`. If you do not have one handy, create it with any text editor. This is the sample file used below:

~~~text
Today I started learning Blood.
It is easier than I thought.
Tomorrow I will write my own script.
~~~

## Step 5: run it

~~~sh
blood run
~~~

Blood 0.0.30 prints:

~~~text
notes.txt: 18 words, 3 lines
~~~

To count another file, put it in the same folder and add its name after `blood run --`:

~~~text
$ blood run -- diary.txt
diary.txt: 5 words, 2 lines
$ blood run -- missing.txt
Could not read missing.txt. Is the file name spelled right?
~~~

If the file does not exist, the script says so in plain words instead of showing a long error.

## Change one thing

Find this line:

~~~blood
    let path = if args.len() > 0 { args[0].clone() } else { "notes.txt" }
~~~

Change `notes.txt` to the name of the file you count most often, save, and run `blood run` again. Now you do not have to type the name each time.

## Ask an AI to write it for you

Paste this into an AI coding assistant. If the assistant can read files, also give it the rules file that `blood new` writes into the project (`AGENTS.md`), because most AI models have seen little Blood and sometimes mix in code from other languages.

~~~text
Write a small script in the Blood programming language, version 0.0.30.
Task: count the words and lines in a text file.
Rules:
- If I run: blood run -- myfile.txt, count myfile.txt.
- If I give no file name, count notes.txt.
- Print one line like: notes.txt: 18 words, 3 lines
- If the file cannot be read, print a short friendly message and stop.
Follow the Blood 0.0.30 syntax in AGENTS.md. Do not use syntax from Rust or Go.
~~~

Compare what the AI gives you with the script on this page, and run it on a file whose length you already know.

## If something goes wrong

- `blood: command not found`: the terminal cannot find Blood. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- `no Blood workspace or package found`: you are not inside the script folder. Use `cd` to go in, and check with `ls` that you see `main.blood`.
- `Could not read ...`: the file name is misspelled, or the file is not in the same folder as `main.blood`. Run `ls` to see the files in the folder.
- Red error text after you edited the file: Blood points at the line and often suggests a fix. Undo your last change, save, and run again.
- A newer Blood refuses the code: run `blood toolchain install 0.0.30`, since `package.blood` asks for that version.

Still stuck? Paste the error message into the [Blood error decoder](https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/). It explains the likely cause and the fix in plain words.

## FAQ

**Does it count words the same way as my word processor?**
Not always. This script counts groups of characters separated by spaces or line breaks. A word processor may count hyphenated words or numbers differently, so small differences are normal.

**Can I count a file that is somewhere else on my computer?**
Yes. Give the path after blood run --, for example blood run -- ../Documents/essay.txt.

**What if the file name has spaces?**
Put quotes around it, like blood run -- "my essay.txt".

**Do I need to know how to program?**
No. Copy the script, run it, and change the file name. If you want to change how it counts, give the prompt on this page to an AI assistant.


## Get the free templates

The script on this page is free to copy. If you want ready-made project folders, the [free beginner templates](https://drunk-kraken.github.io/blood-harbor/downloads/blood-beginner-templates-v0.0.30.zip) have a hello script and a script that sorts a downloads folder, both tested with Blood 0.0.30.

If you liked this one, [Blood for the Curious: 10 Everyday Scripts](https://whop.com/checkout/ch_Dh0KlxyMve5whlX/) has this script and nine more, each with a step-by-step tutorial. It costs USD 5. Unofficial, by The Drunk Kraken.

## More beginner guides

New to all this? The [Start here](https://drunk-kraken.github.io/blood-harbor/start/) page explains what Blood is. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) walks through installing and running a tiny hello script. [Automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) sorts a downloads folder by file type.

More everyday tasks: [batch rename photos](https://drunk-kraken.github.io/blood-harbor/guides/batch-rename-photos/), [sum by category from a CSV](https://drunk-kraken.github.io/blood-harbor/guides/sum-by-category-csv/), [random dinner generator](https://drunk-kraken.github.io/blood-harbor/guides/random-dinner-generator/), [make a shopping list in the terminal](https://drunk-kraken.github.io/blood-harbor/guides/simple-shopping-list-terminal/), [split a big text file](https://drunk-kraken.github.io/blood-harbor/guides/split-a-text-file/), [remove duplicate lines](https://drunk-kraken.github.io/blood-harbor/guides/remove-duplicate-lines/).
