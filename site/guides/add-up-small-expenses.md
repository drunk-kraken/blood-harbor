---
order: 17
version: v0.0.30
date: 2026-12-31
title: Add up a List of Small Expenses with Blood
h1: Add up a list of small expenses with Blood
description: This beginner guide builds a small Blood calculator.
keyword: add up expenses
summary: This beginner guide builds a small Blood calculator.
cta: Blood for the Curious
cta_text: Want more everyday scripts, each with a step-by-step tutorial?
related: sum-by-category-csv, simple-shopping-list-terminal, your-first-blood-script, install-blood
---

# Add up a list of small expenses with Blood

This beginner guide builds a small Blood calculator. It adds whole numbers, one per line, like the number of dollars you spent on each thing today.

Install Blood using the free guide if you haven't already: https://drunk-kraken.github.io/blood-harbor/guides/install-blood/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=b-w1-01

Create a project with blood new app, open the app folder, and replace the contents of main.blood with this program:

~~~blood
namespace app

pub fn total(text: str) -> u64 fails { std.Malformed, std.Overflow } {
    let sum: u64 = 0
    for line in text.lines() {
        let l = line.trim()
        if !l.is_empty() {
            sum += std.num.parse_u64(l)?
        }
    }
    sum
}

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError, std.Malformed, std.Overflow } {
    let sum = total("4\n7\n9")?
    std.sys.Stdio.write_out("Total: $sum\n")?
}

test "adds expenses" {
    assert total("4\n7\n9")? == 20
    assert total("")? == 0
}
~~~

## How the calculator works

main gives total some sample text and prints Total: 20.

The total function starts with sum at zero. For each line that isn't empty, std.num.parse_u64 turns the text into a number, and += adds that number to sum.

## What happens with a typo?

Replace 7 with seven and run blood run. The program stops with an error because seven isn't a number. Put 7 back and try again.

The fails part of total says which errors can happen. The ? passes an error along instead of continuing with a wrong calculation.

This example only handles whole, non-negative numbers.

Start here: https://drunk-kraken.github.io/blood-harbor/start/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=b-w1-01

If you get an error, paste it into the free decoder: https://drunk-kraken.github.io/blood-harbor/tools/blood-error-decoder/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=b-w1-01

Our unofficial USD 5 beginner pack has 10 everyday scripts with step-by-step tutorials: https://whop.com/checkout/ch_Dh0KlxyMve5whlX/?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=b-w1-01

Unofficial, by The Drunk Kraken. Not affiliated with Anomaly or the Blood team.
