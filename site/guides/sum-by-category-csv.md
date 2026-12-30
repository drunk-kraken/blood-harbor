---
order: 14
version: v0.0.28
date: 2026-12-30
title: Sum by Category in a CSV File with a Small Script
h1: Sum by category from a CSV file with a small script
description: Sum values by category from a simple two-column CSV file. Copy a small script or ask an AI to write one, then run it step by step.
keyword: sum by category
summary: Sum values by category from a simple two-column CSV file. Copy a small script or ask an AI to write one, then run it step by step.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: batch-rename-photos, count-words-in-a-text-file, random-dinner-generator, simple-shopping-list-terminal
---

# Sum by category from a CSV file with a small script

You have a list, and the same categories keep coming up. Food, 120. Transport, 45. Food again, 80. To sum by category, you could go through every row with a calculator, or let a small script do it. It also works for sales, items in a pantry, or hours spent on different activities.

Copy the script below, or paste the prompt further down into an AI assistant and ask it to write one. The script is written in Blood. Unofficial, by The Drunk Kraken.

> **Heads up: Blood is pre-alpha.** The version used here is 0.0.28. Blood changes often and does not promise that old code keeps working before version 1.0. These scripts are small personal tools, so if an update breaks one, you lose nothing important. Check your version with `blood --version`.

This page assumes you've barely used a terminal. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) shows you how to open one and run a very small script.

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
blood new categories
cd categories
~~~

The first command creates a folder called `categories`. The second takes you inside it.

## Step 3: paste the script

Open `main.blood` in a plain text editor, delete what's there, and paste this:

~~~blood
// Sum whole numbers by category from a two-column CSV. Unofficial, by The Drunk Kraken.
// data.csv looks like:
// category,value
// Food,120
namespace categories

pub fn summarize(input: str) -> str {
    let groups: Map<str, u64> = Map.new()
    let warnings = ""
    let line_number: u64 = 0

    for raw in input.lines() {
        line_number += 1
        let row = raw.trim()
        if row.is_empty() { continue }
        if line_number == 1 && std.text.ascii_lower_str(row.replace(" ", "")) == "category,value" { continue }

        let fields = row.split(",")
        if fields.len() != 2 {
            warnings.push("Line $line_number ignored: use two columns, category,value.\n")
            continue
        }
        let label = std.text.ascii_lower_str(fields[0].trim())
        let value = std.num.parse_u64(fields[1].trim()) ?? 1000000001
        if label.is_empty() || value > 1000000000 {
            warnings.push("Line $line_number ignored: use a category and a whole number from 0 to 1000000000.\n")
            continue
        }
        let previous = groups.lookup(label) ?? 0
        if previous + value > 1000000000000 {
            warnings.push("Line $line_number ignored: category total is too large.\n")
            continue
        }
        groups.insert(label, previous + value)
    }

    let labels: Vec<str> = []
    for key in groups.keys_view() {
        labels.push(key.clone())
    }
    labels.sort()

    let report = warnings.clone()
    if labels.is_empty() {
        report.push("No valid rows found in the file.\n")
    } else {
        for label in labels {
            let sum = groups.lookup(label) ?? 0
            report.push("$label -> $sum\n")
        }
    }
    report
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let options = std.os.args()
    let filename = if options.is_empty() { "data.csv" } else { options[0].clone() }
    try {
        let input = std.sys.Fs.read_text(filename)?
        std.sys.Stdio.write_out(summarize(input))?
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Could not open $filename. Put the file next to main.blood and check its name.")
            1
        }
    }
}

test "combines and sorts categories" {
    let sample = "category,value\nFood,120\nTransport,45\nfood,30\n"
    assert summarize(sample) == "food -> 150\ntransport -> 45\n"
}

test "reports invalid values" {
    assert summarize("Food,$$12\n") == "Line 1 ignored: use a category and a whole number from 0 to 1000000000.\nNo valid rows found in the file.\n"
    assert summarize("") == "No valid rows found in the file.\n"
}
~~~

Save the file. Then open `package.blood` in the same folder and make it match this:

~~~text
Package {
    name: "categories"
    version: "0.1.0"
    entry: "categories.main"
    toolchain: "0.0.28"
}
~~~

## Step 4: create your CSV file

In the same folder, create `data.csv` with two columns: the category, then a whole number.

~~~text
category,value
Food,120
Transport,45
Food,80
Transport,15
Books,25
~~~

The first line is the header. You can leave it out; the script only skips it if it says `category,value`.

## Step 5: run it

~~~sh
blood run
~~~

Blood 0.0.28 prints the categories in alphabetical order:

~~~text
books -> 25
food -> 200
transport -> 60
~~~

Capital letters don't matter for English category names: Food and food are added together.

To use another file, add its name after `blood run --`. For example, with a `sales.csv` containing `Books,4`, `Games,2` and `books,3` on separate lines:

~~~text
$ blood run -- sales.csv
books -> 7
games -> 2
~~~

## Change one thing

Replace the rows in `data.csv` with your own data, save, and run `blood run`. You don't need to edit the script.

## Ask an AI to write it for you

Give an AI coding assistant this prompt. If it can read files, point it to `AGENTS.md`, the rules file that `blood new` puts in the project. AI models have seen little Blood and sometimes write code from other languages.

~~~text
Write a small script in the Blood programming language, version 0.0.28.
Task: read a CSV with two columns, category and value, and print the total for each category.
Example input:
category,value
Food,120
Transport,45
Food,80
Rules:
- Read data.csv, or another file if I run: blood run -- sales.csv
- The header category,value is optional.
- Accept whole numbers only.
- Treat uppercase and lowercase English category names as the same.
- Sort the categories alphabetically.
- Ignore invalid rows and print the line number of each one.
- If the file is missing, print a short friendly message.
Follow the Blood 0.0.28 syntax in AGENTS.md. Do not use syntax from Rust or Go.
~~~

Try any script an AI gives you on the small example above first, so you know what the answer should be.

## If something goes wrong

- `blood: command not found`: the terminal cannot find Blood. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- `no Blood workspace or package found`: you are not inside the script folder. Use `cd` to go in, and check with `ls` that you see `main.blood`.
- `Line ... ignored`: the script skipped that row. Check that the row has exactly two columns and that the value is a whole number, like `Food,120`.
- `Could not open data.csv. Put the file next to main.blood and check its name.`: the file is missing or has another name. Run `ls` to see the files in the folder.
- Red error text after you edited the file: Blood points at the line and often suggests a fix. Undo your last change, save, and run again.
- A newer Blood refuses the code: run `blood toolchain install 0.0.28`, since `package.blood` asks for that version.

Still stuck? Paste the error message into the [Blood error decoder](https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/). It explains the likely cause and the fix in plain words.

## FAQ

**Can I use decimals or currency symbols?**
No. This script accepts whole numbers from 0 to 1000000000. It ignores rows with values like 4.5 or $12 and tells you which line it ignored.

**Will it work if a category contains a comma?**
No. The script splits each row at commas and expects exactly two columns, even if the comma is inside quotes. Rename the category or remove the comma first.

**Does the script change my CSV file?**
No. It reads the file and prints the totals on the screen.

**Can I save the totals to a file?**
Yes. On macOS or Linux, run blood run > totals.txt in the project folder. The terminal writes what the script prints into totals.txt. Check the run without > first if you want to see the output.

**Do I need to know Blood?**
No. Copy the script and change the data file. You can ask an AI assistant for changes using the prompt on this page.

## Get the free templates

The script on this page is free to copy. If you want ready-made project folders, the [free beginner templates](https://drunk-kraken.github.io/blood-harbor/downloads/blood-beginner-templates-v0.0.28.zip) have a hello script and a script that sorts a downloads folder, both tested with Blood 0.0.28.

If you want 10 more ready-made scripts, [Blood for the Curious: 10 Everyday Scripts](https://whop.com/checkout/ch_Dh0KlxyMve5whlX/) is a separate collection, and each script comes with a step-by-step tutorial. It costs USD 5. Unofficial, by The Drunk Kraken.

## More beginner guides

New to all this? The [Start here](https://drunk-kraken.github.io/blood-harbor/start/) page explains what Blood is. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) walks through installing and running a tiny hello script. [Automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) sorts a downloads folder by file type.

More everyday tasks: [batch rename photos](https://drunk-kraken.github.io/blood-harbor/guides/batch-rename-photos/), [count words in a text file](https://drunk-kraken.github.io/blood-harbor/guides/count-words-in-a-text-file/), [random dinner generator](https://drunk-kraken.github.io/blood-harbor/guides/random-dinner-generator/), [make a shopping list in the terminal](https://drunk-kraken.github.io/blood-harbor/guides/simple-shopping-list-terminal/).
