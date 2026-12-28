#!/usr/bin/env node
// blood-pkg-index: search an unofficial index of Blood packages and print the install command.
// Unofficial. Not affiliated with Anomaly or the Blood team. By The Drunk Kraken. MIT license.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const VERSION = "0.1.0";
const here = path.dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(fs.readFileSync(path.join(here, "..", "packages.json"), "utf8"));

const HELP = `blood-pkg-index ${VERSION} - find Blood packages and how to add them (unofficial)

Usage:
  blood-pkg-index search <words...>   Search names and descriptions
  blood-pkg-index info <name>         Show one package and its install command
  blood-pkg-index list [--first-party | --community]
  blood-pkg-index --json ...          Print JSON instead of text

Blood has no central package registry: first-party packages are added by name
(blood pkg add csv) and community packages from Git (blood pkg add github:owner/repo@tag).
`;

function fmt(p) {
  const lines = [`${p.name}  [${p.kind}]`, `  ${p.description}`, `  ${p.install}`, `  ${p.repo}`];
  if (p.kind === "community") lines.push(`  If the package needs capabilities or FFI, blood pkg prints the Dep and Grant lines to approve.`);
  return lines.join("\n");
}

const argv = process.argv.slice(2);
const json = argv.includes("--json");
const args = argv.filter(a => a !== "--json");
const cmd = args[0];

if (!cmd || cmd === "-h" || cmd === "--help") { process.stdout.write(HELP); process.exit(0); }
if (cmd === "-V" || cmd === "--version") { console.log(VERSION); process.exit(0); }

let result = [];
if (cmd === "list") {
  result = data.packages;
  if (args.includes("--first-party")) result = result.filter(p => p.kind === "first-party");
  if (args.includes("--community")) result = result.filter(p => p.kind === "community");
} else if (cmd === "search") {
  const words = args.slice(1).join(" ").toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) { process.stderr.write("blood-pkg-index: search needs a word\n"); process.exit(2); }
  result = data.packages.filter(p => {
    const hay = `${p.name} ${p.description}`.toLowerCase();
    return words.every(w => hay.includes(w));
  });
  result.sort((a, b) => (a.name.startsWith(words[0]) === b.name.startsWith(words[0]) ? a.name.localeCompare(b.name) : a.name.startsWith(words[0]) ? -1 : 1));
} else if (cmd === "info") {
  const name = (args[1] || "").toLowerCase();
  result = data.packages.filter(p => p.name.toLowerCase() === name);
  if (!result.length) { process.stderr.write(`blood-pkg-index: no package named ${args[1] || ""}\n`); process.exit(1); }
} else {
  process.stderr.write(`blood-pkg-index: unknown command ${cmd}\n`);
  process.exit(2);
}

if (json) {
  console.log(JSON.stringify(result, null, 2));
} else if (!result.length) {
  console.log("No packages matched.");
  process.exit(1);
} else if (cmd === "list" || cmd === "search") {
  for (const p of result) console.log(`${p.name.padEnd(16)} ${p.kind.padEnd(12)} ${p.description}`);
  if (cmd === "search") console.log(`\nRun: blood-pkg-index info <name>  to get the install command.`);
} else {
  for (const p of result) console.log(fmt(p));
}
