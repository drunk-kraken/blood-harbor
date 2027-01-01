---
order: 15
version: v0.0.30
date: 2026-12-30
title: Make a Simple Shopping List in the Terminal
h1: Make a simple shopping list in the terminal
description: Create a simple shopping list saved in a text file. Add items, mark them as bought, and clear the list with a script you can copy.
keyword: python shopping list
summary: Create a simple shopping list saved in a text file. Add items, mark them as bought, and clear the list with a script you can copy.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: batch-rename-photos, count-words-in-a-text-file, random-dinner-generator, sum-by-category-csv
---

# Make a simple shopping list in the terminal

You're out of milk. Then you remember you need brown rice. Write it down before you forget, and cross it off when it goes into your basket. This small script keeps a simple shopping list in a text file, and you manage it by typing short commands in the terminal.

Copy the script below, or paste the prompt further down into an AI assistant and ask it to write one. The script is written in Blood. Unofficial, by The Drunk Kraken.

> **Heads up: Blood is pre-alpha.** The version used here is 0.0.30. Blood changes often and does not promise that old code keeps working before version 1.0. These scripts are small personal tools, so if an update breaks one, you lose nothing important. Check your version with `blood --version`.

If you've never used a terminal, start with [your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/).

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
blood new shopping
cd shopping
~~~

`blood new shopping` creates the project folder, and `cd shopping` takes you inside it.

## Step 3: paste the script

Open `main.blood` in a plain text editor, delete what's there, and paste this:

~~~blood
// A shopping list kept in shopping.txt. Unofficial, by The Drunk Kraken.
// Commands: add <item>, bought <number>, clear
namespace shopping

pub struct Entry {
    item: str
    purchased: bool
}

pub fn decode(saved: str) -> Vec<Entry> {
    let entries: Vec<Entry> = []
    for raw in saved.lines() {
        let line = raw.trim()
        if line.starts_with("BOUGHT | ") {
            entries.push(Entry { item: line[9..line.len()].clone(), purchased: true })
        } else if line.starts_with("NEED | ") {
            entries.push(Entry { item: line[7..line.len()].clone(), purchased: false })
        } else if !line.is_empty() {
            entries.push(Entry { item: line, purchased: false })
        }
    }
    entries
}

pub fn encode(entries: Vec<Entry>) -> str {
    let saved = ""
    for e in entries {
        let label = if e.purchased { "BOUGHT" } else { "NEED" }
        let name = e.item.clone()
        saved.push("$label | $name\n")
    }
    saved
}

pub fn describe(entries: Vec<Entry>) -> str {
    if entries.is_empty() { return "Your shopping list is empty.\n" }
    let screen = ""
    for i in 0..entries.len() {
        let number = i + 1
        let name = entries[i].item.clone()
        let state = if entries[i].purchased { "bought" } else { "need to buy" }
        screen.push("$number) $name ($state)\n")
    }
    screen
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let file = "shopping.txt"
    let words = std.os.args()
    try {
        let saved = if std.sys.Fs.exists(file)? { std.sys.Fs.read_text(file)? } else { "" }
        let entries = decode(saved)
        if words.is_empty() {
            std.sys.Stdio.write_out(describe(entries))?
            return 0
        }

        match words[0] {
            "add" => {
                let item = std.text.join(words.slice(1, words.len()), " ").trim()
                if item.is_empty() {
                    std.sys.Stdio.eprintln("Say what to buy. Example: blood run -- add brown rice")
                    return 1
                }
                entries.push(Entry { item: item, purchased: false })
            },
            "bought" => {
                let number = if words.len() == 2 { std.num.parse_u64(words[1]) ?? 0 } else { 0 }
                if number == 0 || number > entries.len() {
                    std.sys.Stdio.eprintln("Choose an item number from your list. See the list with: blood run")
                    return 1
                }
                entries[number - 1].purchased = true
            },
            "clear" => {
                if words.len() != 2 || words[1] != "yes" {
                    std.sys.Stdio.write_out("This empties the whole shopping list. To confirm, run: blood run -- clear yes\n")?
                    return 0
                }
                entries.clear()
            },
            _ => {
                std.sys.Stdio.eprintln("Use add <item>, bought <number>, or clear. With no words, the command shows your list.")
                return 1
            }
        }
        std.sys.write_text(file, encode(entries))?
        std.sys.Stdio.write_out(describe(entries))?
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Could not open or update shopping.txt.")
            1
        }
    }
}

test "saved list keeps purchased items" {
    let saved = "BOUGHT | brown rice\nNEED | milk\n"
    let entries = decode(saved)
    assert entries.len() == 2
    assert entries[0].purchased
    assert encode(entries) == saved
}
~~~

Save the file. Check that `package.blood`, in the same folder, looks like this:

~~~text
Package {
    name: "shopping"
    version: "0.1.0"
    entry: "shopping.main"
    toolchain: "0.0.30"
}
~~~

## Step 4: add items

~~~sh
blood run -- add brown rice
blood run -- add milk
~~~

The first command saves the item in `shopping.txt`, which the script creates for you. After the second command, Blood 0.0.30 prints:

~~~text
1) brown rice (need to buy)
2) milk (need to buy)
~~~

To see the list later, run `blood run` from the same folder.

## Step 5: mark items as bought

Use the number shown next to the item:

~~~text
$ blood run -- bought 1
1) brown rice (bought)
2) milk (need to buy)
~~~

## Step 6: clear the list after shopping

~~~text
$ blood run -- clear
This empties the whole shopping list. To confirm, run: blood run -- clear yes
$ blood run -- clear yes
Your shopping list is empty.
~~~

The first command only asks you to confirm. The second empties the whole list, including anything you hadn't bought yet. There's no undo, so check the list first.

## Change one thing

You can open `shopping.txt` in a text editor. Before clearing, the list above looks like this:

~~~text
BOUGHT | brown rice
NEED | milk
~~~

Change the name of an item, keep the `NEED | ` or `BOUGHT | ` part at the beginning of the line, save, and run `blood run`.

## Ask an AI to write it for you

Give an AI coding assistant this prompt. If it can read files, point it to `AGENTS.md`, the rules file that `blood new` puts in the project. AI models have seen little Blood and sometimes write code from other languages.

~~~text
Write a small script in the Blood programming language, version 0.0.30.
Task: keep a shopping list in a text file called shopping.txt.
Rules:
- blood run shows a numbered list and says which items I still need and which I bought.
- blood run -- add brown rice adds an item, even if it has several words.
- blood run -- bought 1 marks item 1 as bought. If the number doesn't exist, show a message and leave the list unchanged.
- blood run -- clear asks for confirmation.
- blood run -- clear yes empties the whole list.
- Save the list after every change.
Follow the Blood 0.0.30 syntax in AGENTS.md. Do not use syntax from Rust or Go.
~~~

## If something goes wrong

- `blood: command not found`: the terminal cannot find Blood. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- `no Blood workspace or package found`: you are not inside the script folder. Use `cd` to go in, and check with `ls` that you see `main.blood`.
- `Choose an item number from your list. See the list with: blood run`: that item doesn't exist. Run `blood run` and check the numbers.
- `Say what to buy. Example: blood run -- add brown rice`: you typed `add` without an item.
- `Could not open or update shopping.txt.`: the script couldn't read or write the file. Check that you're in the project folder and that you can save files there.
- Red error text after you edited the file: Blood points at the line and often suggests a fix. Undo your last change, save, and run again.
- A newer Blood refuses the code: run `blood toolchain install 0.0.30`, since `package.blood` asks for that version.

Still stuck? Paste the error message into the [Blood error decoder](https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/). It explains the likely cause and the fix in plain words.

## FAQ

**Where is the shopping list saved?**
In shopping.txt, in the same folder as main.blood. It's a plain text file on your computer.

**Can I use it on my phone at the store?**
The script itself runs on your computer. You can copy the contents of shopping.txt into a note on your phone before you go.

**What happens if I type a number that isn't in the list?**
The script asks you to choose a number from your list and leaves the list as it was.

**Can I undo clearing the list?**
No. Clearing empties the whole list. If you want to keep an old list, copy shopping.txt somewhere else before running blood run -- clear yes.

**Does clearing leave the shopping.txt file in the folder?**
Yes. The file stays, but it becomes empty. You can start a new list right away with blood run -- add.

## Get the free templates

The script on this page is free to copy. If you want ready-made project folders, the [free beginner templates](https://drunk-kraken.github.io/blood-harbor/downloads/blood-beginner-templates-v0.0.30.zip) have a hello script and a script that sorts a downloads folder, both tested with Blood 0.0.30.

If you want 10 more ready-made scripts, [Blood for the Curious: 10 Everyday Scripts](https://whop.com/checkout/ch_Dh0KlxyMve5whlX/) is a separate collection, and each script comes with a step-by-step tutorial. It costs USD 5. Unofficial, by The Drunk Kraken.

## More beginner guides

New to all this? The [Start here](https://drunk-kraken.github.io/blood-harbor/start/) page explains what Blood is. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) walks through installing and running a tiny hello script. [Automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) sorts a downloads folder by file type.

More everyday tasks: [batch rename photos](https://drunk-kraken.github.io/blood-harbor/guides/batch-rename-photos/), [count words in a text file](https://drunk-kraken.github.io/blood-harbor/guides/count-words-in-a-text-file/), [random dinner generator](https://drunk-kraken.github.io/blood-harbor/guides/random-dinner-generator/), [sum by category from a CSV](https://drunk-kraken.github.io/blood-harbor/guides/sum-by-category-csv/).
