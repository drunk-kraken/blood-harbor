---
order: -2
version: v0.0.28
title: Automate a Boring Task with Blood: Sort Your Downloads Folder · Blood Harbor
h1: Automate a boring task with Blood: sort your downloads folder
description: A beginner Blood tutorial that sorts a messy downloads folder into Images, Documents, Music, Videos and more. Free copy-paste template, preview first, tested with Blood 0.0.28.
keyword: automate tasks with blood, blood script to organize files, blood beginner tutorial
summary: A free beginner template that sorts a messy folder by file type, with a safe preview before anything moves.
cta: Blood for the Curious
cta_text: Want more everyday scripts, like renaming photos, expense totals and reminders?
related: your-first-blood-script, install-blood, blood-hello-world
---

# Automate a boring task with Blood: sort your downloads folder

Sorting a downloads folder by hand is boring. A short Blood script can do it in a second: photos go to Images, PDFs to Documents, songs to Music, and so on. This tutorial is for beginners. If you have not run a Blood script yet, start with [your first Blood script](../your-first-blood-script/).

The script is **safe by default**: the first run only shows what it would do. Nothing moves until you say `go`.

Checked with **Blood 0.0.28** on Linux. It uses the `mv` command, which comes with macOS and Linux.

## Step 1: create the project

~~~sh
blood new organize
cd organize
mkdir downloads
~~~

`mkdir downloads` makes an empty folder named `downloads` next to `main.blood`. Put a few files of different types in it to try, for example a photo, a PDF and a song.

## Step 2: paste the template

Open `main.blood` in a plain text editor, delete what is there, and paste:

~~~blood
// 04 Organize downloads: sort the files in a messy folder into folders by type. Unofficial, by The Drunk Kraken.
// Safe by default: it only shows what it would do. Add "go" to really move files: blood run -- go
namespace organize

pub fn extension(name: str) -> str {
    let parts = name.split(".")
    if parts.len() < 2 { return "" }
    std.text.ascii_lower_str(parts[parts.len() - 1].clone())
}

pub fn folder_for(ext: str) -> str {
    if " jpg jpeg png gif webp heic ".contains(" $ext ") { return "Images" }
    if " pdf doc docx txt odt md ".contains(" $ext ") { return "Documents" }
    if " mp3 wav flac m4a ".contains(" $ext ") { return "Music" }
    if " mp4 mov mkv webm ".contains(" $ext ") { return "Videos" }
    if " zip tar gz rar 7z ".contains(" $ext ") { return "Archives" }
    if " csv xls xlsx ods ".contains(" $ext ") { return "Spreadsheets" }
    "Other"
}

pub fn move_file(from: str, to: str) needs { std.sys.Process } fails { std.sys.IoError, std.sys.Nonzero } {
    let cmd = std.sys.command("mv")
    std.sys.arg(mut cmd, "-n")
    std.sys.arg(mut cmd, from)
    std.sys.arg(mut cmd, to)
    let _ = std.sys.Process.run(cmd)?
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio, std.sys.Process } {
    let folder = "downloads"
    let args = std.os.args()
    let really = args.len() > 0 && args[0] == "go"
    try {
        let names: Vec<str> = []
        for e in std.sys.Fs.list(folder)? {
            if e.kind is .File && !e.name.starts_with(".") { names.push(e.name.clone()) }
        }
        names.sort()
        for name in names {
            let target_dir = folder_for(extension(name))
            if really {
                std.sys.Fs.make_dir_all(std.path.join(folder, target_dir))?
                move_file(std.path.join(folder, name), std.path.join(std.path.join(folder, target_dir), name))?
                std.sys.Stdio.write_out("Moved $name -> ${target_dir}/\n")?
            } else {
                std.sys.Stdio.write_out("Would move $name -> ${target_dir}/\n")?
            }
        }
        if names.is_empty() { std.sys.Stdio.write_out("Nothing to organize. The folder is tidy!\n")? }
        if !really && !names.is_empty() { std.sys.Stdio.write_out("Preview only. Run: blood run -- go\n")? }
        0
    } catch {
        _ => {
            std.sys.Stdio.eprintln("Something went wrong. Is there a folder called $folder next to main.blood?")
            1
        }
    }
}

test "files go to the right folder" {
    assert folder_for(extension("Beach.JPG")) == "Images"
    assert folder_for(extension("ticket.pdf")) == "Documents"
    assert folder_for(extension("song.mp3")) == "Music"
    assert folder_for(extension("backup.zip")) == "Archives"
    assert folder_for(extension("readme")) == "Other"
}
~~~

And make sure `package.blood` looks like this:

~~~text
Package {
    name: "organize"
    version: "0.1.0"
    entry: "organize.main"
    toolchain: "0.0.28"
}
~~~

## Step 3: preview

~~~sh
blood run
~~~

With a sample folder of 8 files, Blood 0.0.28 prints:

~~~text
Would move backup.zip -> Archives/
Would move beach.jpg -> Images/
Would move budget.csv -> Spreadsheets/
Would move clip.mp4 -> Videos/
Would move mystery.xyz -> Other/
Would move readme.txt -> Documents/
Would move song.mp3 -> Music/
Would move ticket.pdf -> Documents/
Preview only. Run: blood run -- go
~~~

## Step 4: do it for real

~~~sh
blood run -- go
~~~

~~~text
Moved backup.zip -> Archives/
Moved beach.jpg -> Images/
Moved budget.csv -> Spreadsheets/
Moved clip.mp4 -> Videos/
Moved mystery.xyz -> Other/
Moved readme.txt -> Documents/
Moved song.mp3 -> Music/
Moved ticket.pdf -> Documents/
~~~

Now `downloads` has folders like `Images`, `Documents` and `Music`, each with its files inside. Running it again says `Nothing to organize. The folder is tidy!`

## Step 5: change one thing

To also treat `.svg` files as images, find this line:

~~~blood
    if " jpg jpeg png gif webp heic ".contains(" $ext ") { return "Images" }
~~~

Add `svg` inside the quotes:

~~~blood
    if " jpg jpeg png gif webp heic svg ".contains(" $ext ") { return "Images" }
~~~

Save and run `blood run` to preview the change. You can add your own folder the same way, for example by copying a line and changing the names.

## Try it on your real Downloads folder

Copy this project folder somewhere safe first, and copy (not move) your files into its `downloads` folder. Always look at the preview before `blood run -- go`.

## Get the template

- Free template ZIP with this script and the hello script, ready to run: [beginner templates](../../downloads/blood-beginner-templates-v0.0.28.zip)
- Free [AGENTS.md Lite download](../../free/)
- Stuck on an error? Try the [Blood error decoder](../../tools/blood-error-decoder/)
- Want 10 everyday scripts like this, each with a step-by-step tutorial? [Blood for the Curious: 10 Everyday Scripts](https://whop.com/blueprint-kits/blood-for-the-curious-10-everyday-scripts-unofficial-by-the-drunk-kraken/?utm_source=harbor&utm_medium=article&utm_campaign=beginners&utm_content=guide-organize) (USD 5)
