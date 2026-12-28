#!/usr/bin/env bash
set -u
HERE="$(cd "$(dirname "$0")/.." && pwd)"
CLI="node $HERE/bin/blood-pkg-index.mjs"
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
check "search finds sql packages" "$CLI search sql | grep -q spatter"
check "info prints install command" "$CLI info humanize | grep -qF 'blood pkg add github:infinitytmbots/humanize.blood@v0.1.3 --name humanize'"
check "list --community" "$CLI list --community | grep -q bsoup"
check "json output parses" "$CLI list --json | python3 -c 'import json,sys; json.load(sys.stdin)'"
check "unknown package exits 1" "! $CLI info nope"
check "every entry has an install command" "python3 -c 'import json; d=json.load(open(\"$HERE/packages.json\")); assert all(p[\"install\"].startswith(\"blood pkg add \") for p in d[\"packages\"])'"
check "community git deps are pinned" "python3 -c 'import json,re; d=json.load(open(\"$HERE/packages.json\")); assert all(re.search(r\"@[0-9A-Za-z.]\", p[\"install\"]) for p in d[\"packages\"] if p[\"kind\"]==\"community\")'"
exit $fail
