---
order: 12
version: v0.0.30
date: 2026-12-30
title: Batch Rename Photos with a Script Written by AI
h1: Batch rename photos with a script an AI writes for you
description: Rename a folder of photos to tidy numbered names like holiday-01.jpg with a small script an AI can write for you. Preview first, step by step.
keyword: batch rename photos
summary: Rename a folder of photos to tidy numbered names like holiday-01.jpg with a small script an AI can write for you. Preview first, step by step.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: count-words-in-a-text-file, random-dinner-generator, sum-by-category-csv, simple-shopping-list-terminal
---

# Batch rename photos with a script an AI writes for you

Photos straight from a phone or camera get names like `IMG_2931.JPG`. Renaming a whole folder by hand is slow and easy to get wrong. A short script can give every photo a tidy numbered name, like `holiday-01.jpg`, `holiday-02.png`, in one go.

You do not need to write the script yourself. You can copy the one below, or paste the prompt on this page into an AI assistant and ask it to write one. The script here is written in Blood, a new programming language. It is unofficial, by The Drunk Kraken.

> **Heads up: Blood is pre-alpha.** The version used here is 0.0.30. Blood changes often and does not promise that old code keeps working before version 1.0. These scripts are small personal tools, so if an update breaks one, you lose nothing important. Check your version with `blood --version`.

This page is for people who have barely used a terminal. If you have never run a script, [your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) is a gentler start. If what you want is to sort files into folders by type, see [automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) instead.

Checked with Blood 0.0.30 on Linux. The script uses the `mv` command, which comes with macOS and Linux.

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
blood new rename-photos
cd rename-photos
mkdir photos
~~~

`blood new` makes a folder called `rename-photos`, and `cd` takes you inside it. `mkdir photos` makes an empty folder called `photos` next to `main.blood`.

Copy a few photos into `photos` to try. Work on copies, not your only originals.

## Step 3: paste the script

Open `main.blood` in any plain text editor, delete what is there, and paste this:

~~~blood
// 03 Rename photos: give every photo in a folder a tidy numbered name. Unofficial, by The Drunk Kraken.
// Safe by default: it only shows the new names. Add "go" to really rename: blood run -- go
namespace rename

pub fn extension(name: str) -> str {
    let parts = name.split(".")
    if parts.len() < 2 { return "" }
    let ext = parts[parts.len() - 1].clone()
    ".${std.text.ascii_lower_str(ext)}"
}

pub fn new_name(prefix: str, number: u64, ext: str) -> str {
    if number < 10 { "${prefix}-0$number$ext" } else { "${prefix}-$number$ext" }
}

pub fn move_file(from: str, to: str) needs { std.sys.Process } fails { std.sys.IoError, std.sys.Nonzero } {
    let cmd = std.sys.command("mv")
    std.sys.arg(mut cmd, "-n")
    std.sys.arg(mut cmd, from)
    std.sys.arg(mut cmd, to)
    let _ = std.sys.Process.run(cmd)?
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio, std.sys.Process } {
    let folder = "photos"
    let prefix = "holiday"
    let args = std.os.args()
    let really = args.len() > 0 && args[0] == "go"
    try {
        let names: Vec<str> = []
        for e in std.sys.Fs.list(folder)? {
            if e.kind is .File && !e.name.starts_with(".") { names.push(e.name.clone()) }
        }
        names.sort()
        let n = 1
        for name in names {
            let target = new_name(prefix, n, extension(name))
            if really {
                move_file(std.path.join(folder, name), std.path.join(folder, target))?
                std.sys.Stdio.write_out("Renamed $name -> $target\n")?
            } else {
                std.sys.Stdio.write_out("Would rename $name -> $target\n")?
            }
            n += 1
        }
        if !really { std.sys.Stdio.write_out("Preview only. Run: blood run -- go\n")? }
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Something went wrong. Is there a folder called $folder next to main.blood?")
            1
        }
    }
}

test "numbered names keep the extension" {
    assert new_name("holiday", 3, ".jpg") == "holiday-03.jpg"
    assert new_name("holiday", 12, ".png") == "holiday-12.png"
    assert extension("IMG_2931.JPG") == ".jpg"
}
~~~

Save the file. Then check that `package.blood`, the small label file in the same folder, looks like this:

~~~text
Package {
    name: "rename"
    version: "0.1.0"
    entry: "rename.main"
    toolchain: "0.0.30"
}
~~~

## Step 4: preview the new names

~~~sh
blood run
~~~

With the three sample photos from the product, Blood 0.0.30 prints:

~~~text
Would rename IMG_2931.JPG -> holiday-01.jpg
Would rename beach.png -> holiday-02.png
Would rename sunset.jpg -> holiday-03.jpg
Preview only. Run: blood run -- go
~~~

Nothing has changed yet. The files are sorted by their current name, and each one keeps its extension, in lowercase.

## Step 5: rename for real

~~~sh
blood run -- go
~~~

~~~text
Renamed IMG_2931.JPG -> holiday-01.jpg
Renamed beach.png -> holiday-02.png
Renamed sunset.jpg -> holiday-03.jpg
~~~

The `mv -n` command the script uses will not overwrite a file that already exists, so a name that is already taken is left alone.

## Change one thing

Find this line:

~~~blood
    let prefix = "holiday"
~~~

Change `holiday` to your own word, for example `trip`, save, and run `blood run` to preview. The names become `trip-01.jpg`, `trip-02.png`.

## Ask an AI to write it for you

Paste this into an AI coding assistant. If the assistant can read files, also give it the rules file that `blood new` writes into the project (`AGENTS.md`), because most AI models have seen little Blood and sometimes mix in code from other languages.

~~~text
Write a small script in the Blood programming language, version 0.0.30.
Task: rename every file in a folder called "photos" to numbered names like trip-01.jpg, trip-02.png.
Rules:
- Sort the files by their current name before numbering.
- Keep each file's extension, in lowercase.
- Use two digits for numbers under 10.
- By default, only print what would change. Rename only when I run: blood run -- go
- Use mv -n so no existing file is overwritten.
- If the photos folder is missing, print a short friendly message instead of a crash.
Follow the Blood 0.0.30 syntax in AGENTS.md. Do not use syntax from Rust or Go.
~~~

Read the preview before you trust any script an AI wrote, and compare it with the one on this page.

## If something goes wrong

- `blood: command not found`: the terminal cannot find Blood. Run `export PATH="$HOME/.blood/bin:$PATH"` and try again.
- `no Blood workspace or package found`: you are not inside the script folder. Use `cd` to go in, and check with `ls` that you see `main.blood`.
- `Something went wrong. Is there a folder called photos next to main.blood?`: the `photos` folder is missing or has another name. Run `ls` to see what is in the project folder.
- Red error text after you edited the file: Blood points at the line and often suggests a fix. Undo your last change, save, and run again.
- A newer Blood refuses the code: run `blood toolchain install 0.0.30`, since `package.blood` asks for that version.

Still stuck? Paste the error message into the [Blood error decoder](https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/). It explains the likely cause and the fix in plain words.

## FAQ

**Can I undo the rename?**
The script does not keep a list of the old names. Copy the photos folder before you run blood run -- go, and you can always go back to the copy.

**Does it work with videos or other files?**
Yes. It renames every file in the folder, whatever the extension. If you only want photos, move the other files out first.

**Do I need to learn Blood to use this?**
No. You can copy the script below, run it, and change the word holiday to something else. If you want a different script, give the prompt on this page to an AI coding assistant and ask it to follow the Blood 0.0.30 rules.

**Why does the first run not rename anything?**
That is on purpose. The first run is a preview, so you can check the new names before anything changes.


## Get the free templates

The script on this page is free to copy. If you want ready-made project folders, the [free beginner templates](https://drunk-kraken.github.io/blood-harbor/downloads/blood-beginner-templates-v0.0.30.zip) have a hello script and a script that sorts a downloads folder, both tested with Blood 0.0.30.

If you liked this one, [Blood for the Curious: 10 Everyday Scripts](https://whop.com/checkout/ch_Dh0KlxyMve5whlX/) has this script and nine more, each with a step-by-step tutorial. It costs USD 5. Unofficial, by The Drunk Kraken.

## More beginner guides

New to all this? The [Start here](https://drunk-kraken.github.io/blood-harbor/start/) page explains what Blood is. [Your first Blood script](https://drunk-kraken.github.io/blood-harbor/guides/your-first-blood-script/) walks through installing and running a tiny hello script. [Automate a boring task](https://drunk-kraken.github.io/blood-harbor/guides/automate-a-boring-task-with-blood/) sorts a downloads folder by file type.

More everyday tasks: [count words in a text file](https://drunk-kraken.github.io/blood-harbor/guides/count-words-in-a-text-file/), [sum by category from a CSV](https://drunk-kraken.github.io/blood-harbor/guides/sum-by-category-csv/), [random dinner generator](https://drunk-kraken.github.io/blood-harbor/guides/random-dinner-generator/), [make a shopping list in the terminal](https://drunk-kraken.github.io/blood-harbor/guides/simple-shopping-list-terminal/).
