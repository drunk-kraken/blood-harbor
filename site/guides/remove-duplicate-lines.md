---
order: 18
version: v0.0.30
date: 2027-01-01
title: Remove Duplicate Lines from a Text File with a Small Script
h1: Remove duplicate lines from a text file with a small script
description: Remove duplicate lines from a list while keeping the original order. Copy a free script or ask an AI to write one, without changing your original file.
keyword: remove duplicate lines from a text file
summary: Remove duplicate lines from a list while keeping the original order. Copy a free script or ask an AI to write one, without changing your original file.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: split-a-text-file, count-words-in-a-text-file, simple-shopping-list-terminal, random-dinner-generator
---

# Remove duplicate lines from a text file with a small script

Put two lists together and you often end up with the same names or items twice. Checking every line by hand is a chore. This script reads a list with one item per line, keeps the first copy of each item, and saves the clean list as a new file. Try it on a guest list, a watchlist, or groceries. Every sailor counts once on this crew.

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
blood new dedup
cd dedup
~~~

The first command creates a folder called `dedup`. The second takes you inside it.

## Step 3: paste the script

Open `main.blood` in a plain text editor, delete what's there, and paste this:

~~~blood
// Remove duplicate lines from a list. Unofficial, by The Drunk Kraken.
// Usage: blood run -- list.txt
//        blood run -- list.txt ignore-case
namespace dedup

pub fn unique_lines(input: str, ignore_case: bool) -> Vec<str> {
    let result: Vec<str> = []
    let seen = Set.new<str>()
    for line in input.lines() {
        let item = line.trim()
        if !item.is_empty() {
            let key = if ignore_case { std.text.ascii_lower_str(item) } else { item.clone() }
            if !seen.contains(key) {
                seen.insert(key.clone())
                result.push(item.clone())
            }
        }
    }
    result
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let args = std.os.args()
    if args.len() > 2 || (args.len() == 2 && args[1] != "ignore-case") {
        std.sys.Stdio.eprintln("Use: blood run -- list.txt, or add ignore-case at the end.")
        return 1
    }
    let filename = if args.len() > 0 { args[0].clone() } else { "list.txt" }
    let ignore_case = args.len() == 2
    let output = "$filename.unique.txt"

    try {
        let input = std.sys.Fs.read_text(filename)?
        let items = unique_lines(input, ignore_case)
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
        let duplicates: u64 = 0
        for line in input.lines() {
            if !line.trim().is_empty() { duplicates += 1 }
        }
        duplicates -= items.len()
        std.sys.write_text(output, content)?
        std.sys.Stdio.write_out("Created $output\n")?
        std.sys.Stdio.write_out("Kept ${items.len()} items. Removed $duplicates duplicate lines.\n")?
        std.sys.Stdio.write_out("The original $filename is unchanged.\n")?
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Could not clean $filename. Check that the file is a plain text file next to main.blood and that you can save files in this folder.")
            1
        }
    }
}

test "keeps the first copy and the original order" {
    let items = unique_lines("Milk\nEggs\n  Milk  \n\nBread\n", false)
    assert std.text.join(items, ",") == "Milk,Eggs,Bread"
}

test "ignores English capital letters only when asked" {
    assert unique_lines("Milk\nmilk\nMILK\n", false).len() == 3
    assert unique_lines("Milk\nmilk\nMILK\n", true).len() == 1
}
~~~

Save the file. Then open `package.blood` in the same folder and make it match this:

~~~text
Package {
    name: "dedup"
    version: "0.1.0"
    entry: "dedup.main"
    toolchain: "0.0.30"
}
~~~

## Step 4: create your list

In the same folder, create `list.txt` and paste this:

~~~text
Milk
Eggs
Bread

Milk
  Eggs  
milk
Coffee
~~~

Use a plain text editor and write one item per line. Word documents won't work unless you save them as plain text first.

## Step 5: run it

~~~sh
blood run
~~~

Blood 0.0.30 prints:

~~~text
Created list.txt.unique.txt
Kept 5 items. Removed 2 duplicate lines.
The original list.txt is unchanged.
~~~

Open the new `list.txt.unique.txt` file in the same folder:

~~~text
Milk
Eggs
Bread
milk
Coffee
~~~

The items are still in the same order. The script removed the blank line and the spaces at the start and end of each line. `Milk` and `milk` count as different unless you tell it otherwise.

## Change one thing

Move or delete `list.txt.unique.txt`, then run:

~~~sh
blood run -- list.txt ignore-case
~~~

Now the script treats capital and lowercase English letters as the same. It prints:

~~~text
Created list.txt.unique.txt
Kept 4 items. Removed 3 duplicate lines.
The original list.txt is unchanged.
~~~

The new file has Milk, Eggs, Bread and Coffee, keeping the first spelling of each item.

To clean your own list, copy your file into the project folder and use its name. If the name has spaces, put quotes around it, like `blood run -- "my guests.txt"`.

## Ask an AI to write it for you

Give an AI coding assistant this prompt. If it can read files, point it to `AGENTS.md`, the rules file that `blood new` puts in the project. AI models have seen little Blood and sometimes write code from other languages.

~~~text
Write a small script in the Blood programming language, version 0.0.30.
Task: remove duplicate lines from a plain text list and keep the original order.
Rules:
- With no arguments, read list.txt.
- With blood run -- guests.txt, read guests.txt.
- With blood run -- guests.txt ignore-case, treat capital and lowercase English letters as the same.
- Keep the first copy of each item.
- Remove spaces at the beginning and end of each line, and skip blank lines.
- Save the result in a new file named after the input file plus .unique.txt, such as list.txt.unique.txt.
- Never change the original file.
- If the output file already exists, stop and tell me without overwriting it.
- Print how many items were kept and how many duplicate lines were removed.
- If the file is empty or missing, print a short friendly message.
Follow the Blood 0.0.30 syntax in AGENTS.md. Do not use syntax from Rust or Go.
~~~

Try any script an AI gives you on the small example above first, so you know what the answer should be.

## If something goes wrong

- `blood: command not found`: the terminal cannot find Blood. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- `no Blood workspace or package found`: you are not inside the script folder. Use `cd` to go in, and check with `ls` that you see `main.blood`.
- `... already exists`: the script found the cleaned file from an earlier run. Move or delete that file, then try again.
- `Could not clean ...`: check the file name with `ls`, and make sure it's a plain text file saved as UTF-8. Also check that you can save files in that folder.
- `Use: blood run -- list.txt ...`: the only option after the file name is `ignore-case`. Put quotes around file names with spaces.
- Red error text after you edited the file: Blood points at the line and often suggests a fix. Undo your last change, save, and run again.
- A newer Blood refuses the code: run `blood toolchain install 0.0.30`, since `package.blood` asks for that version.

Still stuck? Paste the error message into the [Blood error decoder](https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/). It explains the likely cause and the fix in plain words.

## FAQ

**Does removing duplicates change my original file?**
No. The script reads the original file and saves the clean list as a new file.

**Are Milk and milk treated as duplicates?**
Not by default. Add ignore-case after the file name to treat them as the same. This option only changes English letters from A to Z, so accented letters still need to match exactly.

**Does the script sort my list?**
No. Each item keeps the place where it first appeared in your file.

**Can I remove duplicates from a spreadsheet?**
You can copy one column into a plain text file, with one item per line, and run the script on that file. The script compares whole lines, so it does not remove duplicate values from just one column of a file with several columns.

**Do I need to know Blood?**
No. Copy the script and use your own text file. You can ask an AI assistant for changes using the prompt on this page.

## Get the free templates

The script on this page is free to copy. You can also get the [ready-made duplicate line remover on GitHub](https://github.com/drunk-kraken/everyday-scripts-for-beginners/tree/main/remove-duplicate-lines), with the example file included.

The [free beginner templates](https://drunk-kraken.github.io/blood-harbor/downloads/blood-beginner-templates-v0.0.30.zip) have a hello script and a script that sorts a downloads folder, both tested with Blood 0.0.30.

## Want more scripts?

- [Blood for the Curious: 10 Everyday Scripts](https://whop.com/blueprint-kits/blood-for-the-curious-10-everyday-scripts-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=remove-duplicates-curious) is a separate collection of scripts, each with a step-by-step tutorial. It costs USD 5.
- Prefer to write your own scripts with an AI assistant? [AI Prompts for Everyday Blood Scripts](https://whop.com/blueprint-kits/ai-prompts-for-everyday-blood-scripts-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=remove-duplicates-prompts) costs USD 9.

Use code **BLOODLAUNCH** for 20% off Blood for the Curious (USD 4 instead of USD 5) and the Everything Bundle until January 11, 2027, 23:59 (UTC-3). The code does not apply to AI Prompts for Everyday Blood Scripts, which stays at USD 9.

Next stop, if you want the whole treasure chest: the Everything Bundle is on [Gumroad](https://blueprintkits.gumroad.com/l/yiztwj?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=remove-duplicates-bundle). You can also look for it in the [Blueprint Kits store on Whop](https://whop.com/blueprint-kits/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=remove-duplicates-bundle).

All of these are unofficial and made by The Drunk Kraken.

## More beginner guides

New to all this? The [Start here](https://drunk-kraken.github.io/blood-harbor/start/) page explains what Blood is. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) walks through installing and running a tiny hello script. [Automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) sorts a downloads folder by file type.

More everyday tasks: [split a big text file](https://drunk-kraken.github.io/blood-harbor/guides/split-a-text-file/), [count words in a text file](https://drunk-kraken.github.io/blood-harbor/guides/count-words-in-a-text-file/), [batch rename photos](https://drunk-kraken.github.io/blood-harbor/guides/batch-rename-photos/), [random dinner generator](https://drunk-kraken.github.io/blood-harbor/guides/random-dinner-generator/), [make a shopping list in the terminal](https://drunk-kraken.github.io/blood-harbor/guides/simple-shopping-list-terminal/).
