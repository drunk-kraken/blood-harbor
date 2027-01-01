---
order: 16
version: v0.0.30
date: 2026-12-31
title: Split a Big Text File into Smaller Files with a Small Script
h1: Split a big text file into smaller files with a small script
description: Split a big text file into smaller files by number of lines. Copy a free script or ask an AI to write one, without changing your original file.
keyword: split a text file
summary: Split a big text file into smaller files by number of lines. Copy a free script or ask an AI to write one, without changing your original file.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: count-words-in-a-text-file, sum-by-category-csv, batch-rename-photos, simple-shopping-list-terminal
---

# Split a big text file into smaller files with a small script

Got a long text file that's a pain to read or share? Copying chunks into new files gets old fast. This script splits a text file into smaller files, with the number of lines you choose in each part. Try it on notes, a diary, or a long list. No need to swab the whole deck by hand.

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
blood new splitter
cd splitter
~~~

The first command creates a folder called `splitter`. The second takes you inside it.

## Step 3: paste the script

Open `main.blood` in a plain text editor, delete what's there, and paste this:

~~~blood
// Split a text file into smaller files. Unofficial, by The Drunk Kraken.
// Usage: blood run -- notes.txt 4
namespace splitter

pub fn chunk_count(total: u64, size: u64) -> u64 {
    if size == 0 { return 0 }
    (total + size - 1) / size
}

pub fn chunk(input: str, start: u64, size: u64) -> str {
    let result = ""
    let index: u64 = 0
    for line in input.lines() {
        if index >= start && index < start + size {
            result.push("$line\n")
        }
        index += 1
    }
    result
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let args = std.os.args()
    if args.len() > 2 {
        std.sys.Stdio.eprintln("Use: blood run -- notes.txt 4 (file name, then lines per part).")
        return 1
    }
    let filename = if args.len() > 0 { args[0].clone() } else { "notes.txt" }
    let size = if args.len() == 2 { std.num.parse_u64(args[1]) ?? 0 } else { 4 }
    if size == 0 || size > 100000 {
        std.sys.Stdio.eprintln("Choose a whole number of lines from 1 to 100000. Example: blood run -- notes.txt 4")
        return 1
    }

    try {
        let input = std.sys.Fs.read_text(filename)?
        let total = input.lines().len()
        if total == 0 {
            std.sys.Stdio.write_out("$filename is empty. Nothing to split.\n")?
            return 0
        }
        let parts = chunk_count(total, size)

        // Check every destination before writing anything.
        for i in 0..parts {
            let number = i + 1
            let output = "$filename.part-$number.txt"
            if std.sys.Fs.exists(output)? {
                std.sys.Stdio.eprintln("$output already exists. Move or delete the old parts, or use another input file. Nothing was written.")
                return 1
            }
        }

        for i in 0..parts {
            let number = i + 1
            let output = "$filename.part-$number.txt"
            std.sys.write_text(output, chunk(input, i * size, size))?
            std.sys.Stdio.write_out("Created $output\n")?
        }
        std.sys.Stdio.write_out("Done. The original $filename is unchanged.\n")?
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Could not split $filename. Check that the file is a plain text file next to main.blood and that you can save files in this folder.")
            1
        }
    }
}

test "counts the parts" {
    assert chunk_count(10, 4) == 3
    assert chunk_count(8, 4) == 2
}

test "keeps blank lines" {
    assert chunk("one\n\ntwo\nthree\n", 0, 2) == "one\n\n"
    assert chunk("one\n\ntwo\nthree\n", 2, 2) == "two\nthree\n"
}
~~~

Save the file. Then open `package.blood` in the same folder and make it match this:

~~~text
Package {
    name: "splitter"
    version: "0.1.0"
    entry: "splitter.main"
    toolchain: "0.0.30"
}
~~~

## Step 4: create your text file

In the same folder, create `notes.txt` and paste this:

~~~text
Monday: water the plants
Monday: call the plumber
Tuesday: buy cat food

Wednesday: fix the bike
Wednesday: send the postcard
Thursday: clean the kitchen
Thursday: return library books
Friday: visit the market
Saturday: bake bread
~~~

That's 10 lines, counting the blank one. Use a plain text editor. Word documents won't work unless you save them as plain text first.

## Step 5: run it

~~~sh
blood run
~~~

Blood 0.0.30 writes four lines into each new file:

~~~text
Created notes.txt.part-1.txt
Created notes.txt.part-2.txt
Created notes.txt.part-3.txt
Done. The original notes.txt is unchanged.
~~~

Open the new files in the same folder. The first file has the first four lines, the second has the next four, and the last one has the two leftover lines. Your original file stays as it was.

## Change one thing

Put the file name and the number of lines per part after `blood run --`:

~~~sh
blood run -- notes.txt 3
~~~

With the example file, that makes four parts: three with three lines and one with a single line. Before running it again, move or delete the parts from the previous run. The script stops if a part it wants to create already exists, so it won't write over your files.

To split your own file, copy it into the project folder and use its name. If the name has spaces, put quotes around it, like `blood run -- "my diary.txt" 100`.

## Ask an AI to write it for you

Give an AI coding assistant this prompt. If it can read files, point it to `AGENTS.md`, the rules file that `blood new` puts in the project. AI models have seen little Blood and sometimes write code from other languages.

~~~text
Write a small script in the Blood programming language, version 0.0.30.
Task: split a plain text file into smaller text files by number of lines.
Rules:
- With no arguments, read notes.txt and put 4 lines in each part.
- With blood run -- diary.txt 100, read diary.txt and put 100 lines in each part.
- Name the new files after the input file: notes.txt.part-1.txt, notes.txt.part-2.txt, and so on.
- Keep blank lines and put any leftover lines in the last part.
- Never change the original file.
- Before writing anything, check that none of the output files already exist. If one exists, stop and tell me.
- Accept only a whole number from 1 to 100000 for the number of lines.
- If the file is empty or missing, print a short friendly message.
Follow the Blood 0.0.30 syntax in AGENTS.md. Do not use syntax from Rust or Go.
~~~

Try any script an AI gives you on the small example above first, so you know what the answer should be.

## If something goes wrong

- `blood: command not found`: the terminal cannot find Blood. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- `no Blood workspace or package found`: you are not inside the script folder. Use `cd` to go in, and check with `ls` that you see `main.blood`.
- `... already exists`: the script found parts from an earlier run. Move or delete those parts, then try again. Nothing new was written.
- `Could not split ...`: check the file name with `ls`, and make sure it's a plain text file saved as UTF-8. Also check that you can save files in that folder. If saving failed halfway through, some parts may already exist; remove those parts before trying again.
- `Choose a whole number of lines ...`: use a whole number from 1 to 100000, like 4 or 100.
- Red error text after you edited the file: Blood points at the line and often suggests a fix. Undo your last change, save, and run again.
- A newer Blood refuses the code: run `blood toolchain install 0.0.30`, since `package.blood` asks for that version.

Still stuck? Paste the error message into the [Blood error decoder](https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/). It explains the likely cause and the fix in plain words.

## FAQ

**Does splitting change my original file?**
No. The script reads the original file and writes the smaller parts into new files.

**Does the script keep blank lines?**
Yes. Blank lines between other lines are kept and count toward the number of lines in each part. Each part ends with a newline, and Windows line endings become the line endings used on Linux and macOS.

**Can I split a PDF or a Word document?**
No. This script only splits plain text files, such as .txt files. Save or export your document as plain text first.

**What happens if I run the script twice?**
If any of the files it wants to create already exists, the script stops before writing anything. Move or delete the old parts to run it again.

**Do I need to know Blood?**
No. Copy the script and change the text file or the number of lines. You can ask an AI assistant for changes using the prompt on this page.

## Get the free templates

The script on this page is free to copy. You can also get the [ready-made text splitter on GitHub](https://github.com/drunk-kraken/everyday-scripts-for-beginners/tree/main/split-a-text-file), with the example file included.

The [free beginner templates](https://drunk-kraken.github.io/blood-harbor/downloads/blood-beginner-templates-v0.0.30.zip) have a hello script and a script that sorts a downloads folder, both tested with Blood 0.0.30.

## Want more scripts?

- [Blood for the Curious: 10 Everyday Scripts](https://whop.com/blueprint-kits/blood-for-the-curious-10-everyday-scripts-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=split-text-curious) is a separate collection of scripts, each with a step-by-step tutorial. It costs USD 5.
- Prefer to write your own scripts with an AI assistant? [AI Prompts for Everyday Blood Scripts](https://whop.com/blueprint-kits/ai-prompts-for-everyday-blood-scripts-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=split-text-prompts) costs USD 9.

Use code **BLOODLAUNCH** for 20% off Blood for the Curious (USD 4 instead of USD 5) until January 11, 2027, 23:59 (UTC-3). The code does not apply to AI Prompts for Everyday Blood Scripts.

Next stop, if you want the whole treasure chest: the Everything Bundle is on [Gumroad](https://blueprintkits.gumroad.com/l/yiztwj?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=split-text-bundle). You can also look for it in the [Blueprint Kits store on Whop](https://whop.com/blueprint-kits/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=split-text-bundle).

All of these are unofficial and made by The Drunk Kraken.

## More beginner guides

New to all this? The [Start here](https://drunk-kraken.github.io/blood-harbor/start/) page explains what Blood is. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) walks through installing and running a tiny hello script. [Automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) sorts a downloads folder by file type.

More everyday tasks: [batch rename photos](https://drunk-kraken.github.io/blood-harbor/guides/batch-rename-photos/), [count words in a text file](https://drunk-kraken.github.io/blood-harbor/guides/count-words-in-a-text-file/), [random dinner generator](https://drunk-kraken.github.io/blood-harbor/guides/random-dinner-generator/), [sum by category from a CSV](https://drunk-kraken.github.io/blood-harbor/guides/sum-by-category-csv/), [make a shopping list in the terminal](https://drunk-kraken.github.io/blood-harbor/guides/simple-shopping-list-terminal/).
