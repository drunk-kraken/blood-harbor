#!/usr/bin/env python3
"""Build Blood Harbor, a static Hugging Face-style hub for Blood. Standard library only."""
import html, json, os, re, shutil, sys, urllib.parse, urllib.request, urllib.error, datetime
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_site")
DATA = os.path.join(ROOT, "data")
SITE = "https://drunk-kraken.github.io/blood-harbor/"
REPO = "https://github.com/drunk-kraken/blood-harbor"
BLOOD_VERSION = "v0.0.28"
BEGINNER_BLOOD_VERSION = "v0.0.30"
BEGINNER_GUIDES = {
    "add-up-small-expenses", "automate-a-boring-task-with-blood", "batch-rename-photos",
    "count-words-in-a-text-file", "random-dinner-generator", "remove-duplicate-lines", "turn-a-list-into-a-checklist",
    "simple-shopping-list-terminal", "split-a-text-file", "sum-by-category-csv",
    "your-first-blood-script", "install-blood",
}
# The package index remains pinned to the release used to catalog its packages.
PACKAGE_BLOOD_VERSION = "v0.0.25"
FOOTER = "Unofficial · not affiliated with Anomaly · By The Drunk Kraken"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
OFFLINE = os.environ.get("BB_OFFLINE") == "1"

def fetch(url, timeout=25):
    if OFFLINE:
        raise RuntimeError("offline")
    req = urllib.request.Request(url, headers={"User-Agent": "blood-harbor-build"})
    if TOKEN and "api.github.com" in url:
        req.add_header("Authorization", "Bearer " + TOKEN)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")

def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)

# ---------------------------------------------------------------- markdown
SAFE_TAGS = {"br", "kbd", "sub", "sup", "details", "summary", "b", "i", "em", "strong"}

def slugify(text, seen):
    s = re.sub(r"<[^>]+>", "", text)
    s = html.unescape(s).lower().strip()
    s = re.sub(r"[^\w\- ]", "", s).replace(" ", "-")
    base = s or "section"
    n = seen.get(base, 0)
    seen[base] = n + 1
    return base if n == 0 else f"{base}-{n}"

def clean_tag(tag):
    m = re.match(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)", tag)
    if not m:
        return ""
    close, name = m.group(1), m.group(2).lower()
    align = ""
    if not close and name in ("p", "div"):
        a = re.search(r"\balign\s*=\s*[\x22\x27]?(left|center|right)", tag, re.I)
        if a:
            align = f' align="{a.group(1).lower()}"'
    return f"<{close}{name}{align}>"

class MD:
    def __init__(self, base_blob, base_raw, local=False):
        self.base_blob = base_blob
        self.base_raw = base_raw
        self.seen = {}
        self.local = local

    def url(self, u, image=False):
        u = u.strip()
        if self.local and not re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:", u) and not u.startswith("//"):
            return u  # guides: relative links point inside this site
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:", u) and not re.match(r"^(https?:|mailto:)", u, re.I):
            return "#"
        if re.match(r"^(https?:|mailto:|#)", u, re.I):
            return u
        if u.startswith("//"):
            return "https:" + u
        base = self.base_raw if image else self.base_blob
        if u.startswith("/"):
            return "https://github.com" + u
        frag = ""
        if "#" in u:
            u, frag = u.split("#", 1)
            frag = "#" + frag
        return urllib.parse.urljoin(base, u) + frag

    def inline(self, s):
        codes = []
        def keep(m):
            codes.append(m.group(2))
            return f"\x00{len(codes)-1}\x00"
        s = re.sub(r"(`+)(.+?)\1", keep, s)
        parts = re.split(r"(</?[a-zA-Z][^>]*>|<!--.*?-->)", s)
        out = []
        for p in parts:
            if p.startswith("<!--"):
                continue
            m = re.match(r"</?([a-zA-Z][a-zA-Z0-9]*)", p)
            if m and p.endswith(">"):
                if m.group(1).lower() in SAFE_TAGS:
                    out.append(clean_tag(p))
                continue
            out.append(html.escape(p, quote=False))
        s = "".join(out)
        s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)",
                   lambda m: f'<img src="{esc(self.url(html.unescape(m.group(2)), True))}" alt="{esc(m.group(1))}" loading="lazy">', s)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)",
                   lambda m: f'<a href="{esc(self.url(html.unescape(m.group(2))))}" rel="noopener noreferrer">{m.group(1)}</a>', s)
        s = re.sub(r"&lt;(https?://[^\s&]+)&gt;", lambda m: f'<a href="{m.group(1)}" rel="noopener noreferrer">{m.group(1)}</a>', s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"__(.+?)__", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
        s = re.sub(r"~~(.+?)~~", r"<del>\1</del>", s)
        def restore(m):
            return "<code>" + html.escape(codes[int(m.group(1))], quote=False) + "</code>"
        s = re.sub(r"\x00(\d+)\x00", restore, s)
        return s

    def blocks(self, lines):
        out = []
        i = 0
        n = len(lines)
        while i < n:
            line = lines[i]
            st = line.strip()
            if not st:
                i += 1
                continue
            m = re.match(r"^\s*(`{3,}|~{3,})\s*([\w+-]*)", line)
            if m:
                fence = m.group(1)[0] * 3
                lang = m.group(2)
                buf = []
                i += 1
                while i < n and not lines[i].strip().startswith(fence):
                    buf.append(lines[i])
                    i += 1
                i += 1
                cls = f' class="language-{esc(lang)}"' if lang else ""
                out.append(f"<pre><code{cls}>" + html.escape("\n".join(buf), quote=False) + "</code></pre>")
                continue
            m = re.match(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$", line)
            if m:
                lvl = len(m.group(1))
                txt = self.inline(m.group(2))
                sid = slugify(m.group(2), self.seen)
                out.append(f'<h{lvl} id="{sid}">{txt}</h{lvl}>')
                i += 1
                continue
            if re.match(r"^\s{0,3}((\*\s*){3,}|(-\s*){3,}|(_\s*){3,})$", line):
                out.append("<hr>")
                i += 1
                continue
            m = re.match(r"^\s*<h([1-6])[^>]*>(.*)</h\1>\s*$", line)
            if m:
                out.append(f"<h{m.group(1)}>{self.inline(m.group(2))}</h{m.group(1)}>")
                i += 1
                continue
            if re.match(r"^\s*</?(p|div|details|summary|picture|center|table)\b", line, re.I):
                buf = []
                while i < n and lines[i].strip():
                    buf.append(lines[i])
                    i += 1
                txt = "\n".join(buf)
                txt = re.sub(r"<img[^>]*src=\"([^\"]+)\"[^>]*>", lambda mm: f'<img src="{esc(self.url(mm.group(1), True))}" loading="lazy" alt="">', txt)
                txt = re.sub(r"<(?!/?(details|summary|br|p|div|img|picture|center)\b)[^>]*>", "", txt)
                txt = re.sub(r"<(/?)(details|summary|br|p|div|picture|center)\b[^>]*>", lambda mm: clean_tag(mm.group(0)), txt)
                out.append(txt)
                continue
            if st.startswith(">"):
                buf = []
                while i < n and lines[i].strip().startswith(">"):
                    buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                    i += 1
                inner = "\n".join(buf)
                inner = re.sub(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*", lambda mm: f"**{mm.group(1).title()}:** ", inner, flags=re.M)
                out.append("<blockquote>" + self.blocks(inner.split("\n")) + "</blockquote>")
                continue
            if "|" in st and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$", lines[i + 1]):
                def cells(l):
                    l = l.strip()
                    if l.startswith("|"): l = l[1:]
                    if l.endswith("|"): l = l[:-1]
                    return [c.strip() for c in re.split(r"(?<!\\)\|", l)]
                head = cells(line)
                i += 2
                rows = []
                while i < n and "|" in lines[i] and lines[i].strip():
                    rows.append(cells(lines[i]))
                    i += 1
                t = "<table><thead><tr>" + "".join(f"<th>{self.inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
                for r in rows:
                    t += "<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in r) + "</tr>"
                out.append(t + "</tbody></table>")
                continue
            lm = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line)
            if lm:
                ordered = bool(re.match(r"\d", lm.group(2)))
                items = []
                while i < n:
                    m2 = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", lines[i])
                    if m2 and bool(re.match(r"\d", m2.group(2))) == ordered:
                        indent = len(m2.group(1).replace("\t", "    "))
                        items.append([indent, [m2.group(3)]])
                        i += 1
                    elif items and lines[i].strip() and (lines[i].startswith("  ") or lines[i].startswith("\t")):
                        items[-1][1].append(lines[i].strip() if not re.match(r"^\s*([-*+]|\d+[.)])\s+", lines[i]) else lines[i].lstrip())
                        i += 1
                    elif items and not lines[i].strip() and i + 1 < n and re.match(r"^\s*([-*+]|\d+[.)])\s+", lines[i + 1]):
                        i += 1
                    else:
                        break
                base_indent = min(it[0] for it in items)
                tag = "ol" if ordered else "ul"
                res = [f"<{tag}>"]
                k = 0
                while k < len(items):
                    indent, body = items[k]
                    txt = body[0]
                    txt = re.sub(r"^\[ \]\s*", '<input type="checkbox" disabled> ', txt)
                    txt = re.sub(r"^\[[xX]\]\s*", '<input type="checkbox" checked disabled> ', txt)
                    k2 = k + 1
                    nested_lines = list(body[1:])
                    while k2 < len(items) and items[k2][0] > base_indent + 1:
                        nested_lines.append(" " * (items[k2][0] - base_indent) + "- " + items[k2][1][0])
                        nested_lines.extend(items[k2][1][1:])
                        k2 += 1
                    content = self.inline(txt)
                    if nested_lines:
                        if any(re.match(r"^\s*([-*+]|\d+[.)])\s+", l) for l in nested_lines):
                            content += self.blocks(nested_lines)
                        else:
                            content += " " + self.inline(" ".join(nested_lines))
                    res.append(f"<li>{content}</li>")
                    k = k2
                res.append(f"</{tag}>")
                out.append("".join(res))
                continue
            buf = [st]
            i += 1
            while i < n and lines[i].strip() and not re.match(r"^\s*(#{1,6}\s|`{3,}|~{3,}|>|([-*+]|\d+[.)])\s)", lines[i]) and not ("|" in lines[i] and i + 1 < n and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1])):
                buf.append(lines[i].strip())
                i += 1
            out.append("<p>" + self.inline(" ".join(buf)) + "</p>")
        return "\n".join(out)

def render_markdown(text, base_blob, base_raw, local=False):
    text = text.replace("\r\n", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            text = text[end + 4:]
    return MD(base_blob, base_raw, local).blocks(text.split("\n"))

# ---------------------------------------------------------------- data
def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)

def categories():
    cats = {}
    cur = None
    path = os.path.join(DATA, "first-party-pkg-README.md")
    if not os.path.exists(path):
        return cats
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^## (.+)$", line.strip())
        if m:
            cur = m.group(1).strip()
            continue
        m = re.match(r"^- `([^`]+)`", line.strip())
        if m and cur:
            nm = m.group(1).split(".")[0]
            cats[nm] = cur
            if nm == "blood_core":
                cats["core"] = cur
    return cats

def gh_repo_of(p):
    m = re.match(r"https://github\.com/([^/]+)/([^/#]+)", p["repo"])
    return f"{m.group(1)}/{m.group(2)}" if m else None

def readme_candidates(p):
    repo = gh_repo_of(p)
    if p["kind"] == "first-party":
        return [(f"https://raw.githubusercontent.com/{repo}/{PACKAGE_BLOOD_VERSION}/pkg/{p['name']}/README.md",
                 f"https://github.com/{repo}/blob/{PACKAGE_BLOOD_VERSION}/pkg/{p['name']}/",
                 f"https://raw.githubusercontent.com/{repo}/{PACKAGE_BLOOD_VERSION}/pkg/{p['name']}/")]
    ref = p.get("ref") or "HEAD"
    path = (p.get("path") or "").strip("/")
    c = []
    if path:
        c.append((f"https://raw.githubusercontent.com/{repo}/{ref}/{path}/README.md",
                  f"https://github.com/{repo}/blob/{ref}/{path}/",
                  f"https://raw.githubusercontent.com/{repo}/{ref}/{path}/"))
    c.append((f"https://raw.githubusercontent.com/{repo}/{ref}/README.md",
              f"https://github.com/{repo}/blob/{ref}/",
              f"https://raw.githubusercontent.com/{repo}/{ref}/"))
    return c

def enrich(p):
    p = dict(p)
    if p["kind"] == "first-party":
        p["license"] = p.get("license") or "MIT"
    repo = gh_repo_of(p)
    p["gh"] = repo
    p["stars"] = None
    p["updated"] = None
    p["readme_html"] = None
    p["readme_src"] = None
    p["exists"] = None
    if repo and not OFFLINE and p["kind"] == "community":
        try:
            info = json.loads(fetch(f"https://api.github.com/repos/{repo}"))
            p["stars"] = info.get("stargazers_count")
            p["updated"] = (info.get("pushed_at") or "")[:10]
            p["exists"] = True
            if not p.get("license") and info.get("license"):
                p["license"] = info["license"].get("spdx_id")
        except urllib.error.HTTPError as e:
            p["exists"] = False if e.code == 404 else None
        except Exception:
            pass
    for raw, blob, rawbase in readme_candidates(p):
        try:
            txt = fetch(raw)
            p["readme_html"] = render_markdown(txt, blob, rawbase)
            p["readme_src"] = blob + "README.md"
            break
        except Exception:
            continue
    return p

# ---------------------------------------------------------------- templates
def layout(title, body, depth=0, active="", desc="Blood Harbor: an unofficial Hugging Face-style hub for the Blood programming language. Packages, playable Spaces, examples and kits.", path="", head_extra="", og_type="website", document_head=""):
    page_version = BLOOD_VERSION
    if path == "guides/" or path in {f"guides/{slug}/" for slug in BEGINNER_GUIDES}:
        page_version = BEGINNER_BLOOD_VERSION
    b = "../" * depth
    def nav(href, label, key):
        return f'<a href="{b}{href}"' + (' class="on"' if key == active else '') + f'>{label}</a>'
    canon = SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canon)}">
<meta property="og:type" content="{esc(og_type)}">
<meta property="og:site_name" content="Blood Harbor">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canon)}">
<meta property="og:image" content="{SITE}assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}assets/og.png">
<meta name="theme-color" content="#00C4D6">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' https: data:; style-src 'self' 'unsafe-inline'; connect-src 'self' https://abacus.jasoncameron.dev; frame-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'">
{document_head}<meta name="referrer" content="no-referrer">
<meta name="google-site-verification" content="6n0Ryf3kp8wU8vuQN5fY_y-T42qb36aWbQ-V0dilXWU" />
<link rel="icon" href="{b}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{b}assets/style.css">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="{b or './'}"><span class="mark" aria-hidden="true"></span>Blood Harbor <small>by The Drunk Kraken</small></a>
<nav class="main">{nav("start/", "Start here", "start")}{nav("packages/", "Packages", "packages")}{nav("spaces/", "Spaces", "spaces")}{nav("tools/", "Tools", "tools")}{nav("examples/", "Examples", "examples")}{nav("guides/", "Guides", "guides")}{nav("kits/", "Kits", "kits")}{nav("submit/", "Submit", "submit")}</nav>
<a class="gh" href="{REPO}" rel="noopener noreferrer">GitHub</a>
</div></header>
<main>
{body}
</main>
<footer><div class="wrap"><span>{FOOTER}</span><span><a href="{REPO}">Source</a> · <a href="{REPO}/issues/new?template=add-package.yml">Add a package</a> · Blood {page_version}</span></div></footer>
{head_extra}<script src="{b}assets/app.js" defer></script>
<script src="/blood-harbor/assets/measure.js" defer></script>
</body>
</html>
"""

def cmd_html(cmd):
    return f'<div class="cmd"><code>{esc(cmd)}</code><button type="button" data-copy="{esc(cmd)}" aria-label="Copy install command">Copy</button></div>'

def kind_pill(k):
    return '<span class="pill fp">First-party</span>' if k == "first-party" else '<span class="pill com">Community</span>'

def pkg_card(p, depth):
    b = "../" * depth
    stars = p.get("stars")
    star = f'<span title="GitHub stars on {esc(p["gh"])}">★ {stars}</span>' if isinstance(stars, int) and p["kind"] == "community" else ""
    cat = p.get("category") or ""
    catpill = ('<span class="pill cat">' + esc(cat) + '</span>') if cat and p["kind"] == "first-party" else ''
    href = f"{b}packages/{esc(p['name'])}/"
    return f"""<article class="card pcard" data-name="{esc(p['name'])}" data-desc="{esc(p['description'])}" data-kind="{esc(p['kind'])}" data-cat="{esc(cat)}" data-repo="{esc(p['gh'] or '')}" data-stars="{stars if isinstance(stars, int) else 0}" data-updated="{esc(p.get('updated') or '')}">
<div class="row1"><h3><a href="{href}">{esc(p['name'])}</a></h3>{kind_pill(p['kind'])}</div>
<p><a href="{href}">{esc(p['description'])}</a></p>
<div class="meta"><span>{esc(p.get('license') or 'License: see repo')}</span>{catpill}{star}</div>
{cmd_html(p['install'])}
</article>"""

def space_card(s, depth):
    b = "../" * depth
    soon = s.get("status") != "live"
    img = f'<img src="{b}{esc(s["thumbnail"])}" alt="{esc(s["name"])} thumbnail" loading="lazy">'
    if soon:
        actions = '<span class="btn disabled">Coming soon</span>'
        thumb = f'<div class="thumb">{img}<div class="soonmask"><span class="pill soon">Coming soon</span></div></div>'
    else:
        thumb = f'<a class="thumb" href="{esc(s["url"])}" rel="noopener noreferrer" target="_blank">{img}</a>'
        if s.get("embed"):
            play, tgt = f'{b}spaces/{esc(s["id"])}/', ""
        else:
            play, tgt = esc(s["url"]), ' target="_blank" rel="noopener noreferrer"'
        actions = f'<a class="btn primary" href="{play}"{tgt}><span class="tri"></span>Play</a><a class="btn" href="{esc(s["repo"])}" rel="noopener noreferrer">Source</a>'
    ours = s.get("kind") == "ours"
    kind = "By The Drunk Kraken" if ours else "Community"
    tags = ''.join(f'<span class="pill cat">{esc(t)}</span>' for t in (s.get('tags') or [])[:3])
    return f"""<article class="space" data-name="{esc(s['name'])}" data-desc="{esc(s['description'])}" data-kind="{esc(s.get('kind'))}" data-author="{esc(s.get('author'))}" data-tags="{esc(','.join(s.get('tags') or []))}">
{thumb}
<div class="body"><div style="display:flex;justify-content:space-between;gap:8px;align-items:center"><h3>{esc(s['name'])}</h3><span class="pill {'fp' if ours else 'com'}">{kind}</span></div>
<p>{esc(s['description'])}</p>
<div class="meta"><span>by {esc(s.get('author'))}</span>{tags}</div>
<div class="actions">{actions}</div></div>
</article>"""

COMMUNITY_NOTE = '<div class="panel cnote"><b>Community-submitted.</b> Review the code before running.</div>'
SPONSOR_NOTE = "Sponsored · by The Drunk Kraken"

def kit_slot(k, slot):
    """Give the MCP kit a distinct UTM content value for each placement."""
    if k["name"] != "Blood MCP Server Kit 0.0.28":
        return k
    k = dict(k)
    k["url"] = re.sub(r"utm_content=[^&]*", "utm_content=" + slot, k["url"])
    return k

def sponsor_slots(kits, depth):
    cards = []
    for k in kits:
        k = kit_slot(k, "home-sponsor" if depth == 0 else "tools-sponsor")
        extra = '<p class="code" data-bloodlaunch>USD 23.20 with code <b>BLOODLAUNCH</b> (20% off) until January 11, 2027, 23:59 (UTC-3).</p>' if k["name"] == "Everything Bundle" else ""
        label = "Claim it free" if k["price"].lower() == "free" else "Board now"
        cards.append(f'<a class="sponsor{" hl" if k.get("highlight") else ""}" href="{esc(k["url"])}" rel="noopener noreferrer sponsored"><span class="sl">{SPONSOR_NOTE}</span><span class="sn">{esc(k["name"])}</span><span class="sp">{esc(k["price"])}</span>{extra}<span class="sc">{label} →</span></a>')
    return '<div class="grid g4">' + "".join(cards) + "</div>"

def tool_card(t, depth):
    b = "../" * depth
    com = t.get("kind") == "community"
    pill = '<span class="pill com">Community</span>' if com else '<span class="pill fp">By The Drunk Kraken</span>'
    note = '<p class="cnote-inline">Community-submitted, review the code before running.</p>' if com else ""
    pkg = f'<a class="btn" href="{b}packages/{esc(t["package"])}/">Package page</a>' if t.get("package") else ""
    tags = "".join(f'<span class="pill cat">{esc(x)}</span>' for x in (t.get("tags") or [])[:3])
    return f'''<article class="card tool" id="{esc(t['name'])}">
<div class="row1"><h3><a href="{esc(t["repo"])}" rel="noopener noreferrer">{esc(t["name"])}</a></h3>{pill}</div>
<p>{esc(t["description"])}</p>
<div class="meta"><span>by {esc(t.get("by"))}</span><span>pin: <code>{esc(t.get("pin"))}</code></span>{tags}</div>
{note}
{cmd_html(t["install"])}
<div class="actions"><a class="btn" href="{esc(t["repo"])}" rel="noopener noreferrer">Repository</a>{pkg}</div>
</article>'''

def kit_card(k):
    hl = " hl" if k.get("highlight") else ""
    btn = "dark" if k.get("highlight") else ""
    label = "Get it free" if k["price"].lower() == "free" else "Get it"
    bundle = k["name"] == "Everything Bundle"
    if bundle:
        label = "Get the bundle"
    code = '<p class="code" data-bloodlaunch>USD 23.20 with code <b>BLOODLAUNCH</b> (20% off) until January 11, 2027, 23:59 (UTC-3).</p>' if bundle else ""
    rel = "sponsored noopener" if k["price"].lower() != "free" else "noopener noreferrer"
    alt = f""" <a class="btn " href="{esc(k['alt_url'])}" rel="sponsored noopener">{esc(k['alt_label'])}</a>""" if k.get("alt_url") else ""
    return f"""<article class="kit{hl}"><h3>{esc(k['name'])}</h3><div class="price">{esc(k['price'])}</div><p>{esc(k['note'])}</p>{code}<a class="btn {btn}" href="{esc(k['url'])}" rel="{rel}">{label}</a>{alt}</article>"""

# ---------------------------------------------------------------- affiliates
AFFILIATE_DISCLOSURE = "Some links are sponsored/affiliate; they support this free index."

def load_affiliates():
    path = os.path.join(ROOT, "affiliates.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def affiliate_block(cfg, page, depth=0):
    """Render the active entries of each affiliate block placed on the given page.
    Inactive entries are skipped; a block with no active entries renders nothing."""
    out = []
    limit = cfg.get("max_per_block", 3) if cfg else 3
    try:
        limit = max(1, min(3, int(limit)))
    except Exception:
        limit = 3
    for blk in (cfg or {}).get("blocks", []):
        if page not in (blk.get("pages") or []):
            continue
        items = []
        for e in blk.get("entries", []):
            if e.get("active") is not True:
                continue
            url = str(e.get("url") or "").strip()
            if not re.match(r"^https://[^\s\"'<>]+$", url):
                continue
            aff = e.get("affiliate") is True
            rel = "sponsored noopener" if aff else "noopener noreferrer"
            blurb = f' <span class="ab">{esc(e.get("blurb"))}</span>' if e.get("blurb") else ""
            tag = ' <span class="atag">affiliate</span>' if aff else ""
            items.append(f'<li><a href="{esc(url)}" rel="{rel}" target="_blank">{esc(e.get("name"))}</a>{tag}{blurb}</li>')
            if len(items) >= limit:
                break
        if not items:
            continue
        any_aff = any('rel="sponsored noopener"' in it for it in items)
        disc = f'<p class="adisc">{esc(cfg.get("disclosure") or AFFILIATE_DISCLOSURE)}</p>' if any_aff else ""
        lead = f'<p class="alead">{esc(blk.get("lead"))}</p>' if blk.get("lead") else ""
        out.append(f'<aside class="affil" aria-label="{esc(blk.get("title"))}"><h2>{esc(blk.get("title"))}</h2>{lead}<ul>{"".join(items)}</ul>{disc}</aside>')
    return "".join(out)

def bundle_cta(kits, depth=0):
    """Quiet one-line pointer to the Everything Bundle on Whop."""
    b = "../" * depth
    k = next((k for k in kits if k["name"] == "Everything Bundle"), None)
    if not k:
        return ""
    return (f'<p class="bundlecta">Want every kit in one chest? <a href="{esc(k["url"])}" rel="sponsored noopener">Everything Bundle, {esc(k["price"])}</a> '
            f'<span data-bloodlaunch>or USD 23.20 with code <b>BLOODLAUNCH</b> (20% off) until January 11, 2027, 23:59 (UTC-3).</span> <a href="{b}kits/">See all kits →</a></p>')



def store_links(text, is_html=False):
    """Add documented Whop attribution while preserving each product destination."""
    pattern = r"""https?://(?:whop\.com|(?:[a-z0-9-]+\.)?gumroad\.com)(?:/[^\s<>"'\)\]\\]*)?"""
    def change(m):
        raw=m.group(0)
        url=html.unescape(raw) if is_html else raw
        u=urllib.parse.urlsplit(url)
        host=u.netloc.lower()
        path=u.path
        if host=="whop.com" and path.rstrip("/")=="/blueprint-kits/blood-always-current-unofficial-by-the-drunk-kraken":
            return raw  # Preserve the subscription's own UTM tags.
        bundle=(host=="whop.com" and path.rstrip("/") in (
            "/checkout/plan_gHnxlBqbMUIr8",
            "/blueprint-kits/blood-everything-bundle-unofficial-by-the-drunk-kraken",
            "/checkout/ch_rWDsFRbvG47HJlD"))
        params=urllib.parse.parse_qsl(u.query,keep_blank_values=True)
        campaign=dict(params).get("utm_campaign")
        if campaign in ("upgrade-0028","mcp-0028"):
            # Preserve dedicated campaigns used by the 0.0.28 upgrade guide and the MCP kit.
            query=[(k,v) for k,v in params if k not in ("utm_source","utm_medium","utm_campaign","ref")]
            query=[("utm_source","harbor"),("utm_medium","article"),("utm_campaign",campaign)]+query
            if bundle:
                path="/checkout/ch_rWDsFRbvG47HJlD/"
            out=urllib.parse.urlunsplit((u.scheme,u.netloc,path,urllib.parse.urlencode(query),u.fragment))
            return html.escape(out,quote=False) if is_html else out
        if bundle:
            return "https://whop.com/checkout/ch_rWDsFRbvG47HJlD/"
        if host=="whop.com" and path.rstrip("/") in ("/checkout/plan_qkks8tOzr3D2a", "/blueprint-kits/blood-for-the-curious-10-everyday-scripts-unofficial-by-the-drunk-kraken", "/checkout/ch_Dh0KlxyMve5whlX"):
            return "https://whop.com/checkout/ch_Dh0KlxyMve5whlX/"
        if host=="whop.com" and path.rstrip("/") in ("/checkout/plan_pWVXW5CES3M8G", "/blueprint-kits/ai-prompts-for-everyday-blood-scripts-unofficial-by-the-drunk-kraken", "/checkout/ch_SEeBNZnP10tFpQh"):
            return "https://whop.com/checkout/ch_SEeBNZnP10tFpQh/"
        query=[(k,v) for k,v in urllib.parse.parse_qsl(u.query,keep_blank_values=True)
               if k not in ("utm_source","utm_medium","utm_campaign","ref")]
        query=[("utm_source","harbor"),("utm_medium","article"),("utm_campaign","blood-ene")]+query
        out=urllib.parse.urlunsplit((u.scheme,u.netloc,path,urllib.parse.urlencode(query),u.fragment))
        return html.escape(out,quote=False) if is_html else out
    return re.sub(pattern,change,text)

ALWAYS_CURRENT = '<aside class="always-current" data-always-current aria-label="Blood Always Current subscription" style="margin:18px 0;padding:14px 18px;border:1px solid #9fdde4;border-left:5px solid #00C4D6;border-radius:12px;background:#eefbfc;color:#111314;text-align:left"><p style="margin:0 0 6px"><b>Blood Always Current — USD 5/month</b></p><p style="margin:0 0 10px">Blood changes, and your AI assistant may still be reading old charts. Get every Blood kit we make, re-tested and updated on the day each new Blood release ships, plus a short migration note. Current download: Blood v0.0.30. Next up: 2027.1.1 (not released yet). Renews automatically every month; cancel anytime.</p><a href="https://whop.com/blueprint-kits/blood-always-current-unofficial-by-the-drunk-kraken/?utm_source=harbor&amp;utm_medium=site&amp;utm_campaign=blood-ene&amp;utm_content=sub-always-current" rel="sponsored noopener">See Blood Always Current →</a> <span class="note">Unofficial, by The Drunk Kraken.</span></aside>'

def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    if path.endswith(".html"):
        content = store_links(content, is_html=True)
        if path == "guides/split-a-text-file/index.html":
            # Keep the existing attributed checkouts and add this guide's UTM tags.
            for checkout, tag in (
                ("ch_Dh0KlxyMve5whlX", "split-text-curious"),
                ("ch_SEeBNZnP10tFpQh", "split-text-prompts"),
            ):
                base = f"https://whop.com/checkout/{checkout}/"
                query = urllib.parse.urlencode({"utm_source": "harbor", "utm_medium": "article",
                                                "utm_campaign": "blood-ene", "utm_content": tag})
                content = content.replace(f'href="{base}"', f'href="{html.escape(base + "?" + query, quote=True)}"')
            content = re.sub(r"<p>(Use code <strong>BLOODLAUNCH</strong>.*?)</p>",
                             r"<p data-bloodlaunch>\1</p>", content)
        if path == "guides/turn-a-list-into-a-checklist/index.html":
            # Keep the existing attributed checkouts and add this guide's UTM tags.
            for checkout, tag in (
                ("ch_Dh0KlxyMve5whlX", "checklist-curious"),
                ("ch_SEeBNZnP10tFpQh", "checklist-prompts"),
            ):
                base = f"https://whop.com/checkout/{checkout}/"
                query = urllib.parse.urlencode({"utm_source": "harbor", "utm_medium": "article",
                                                "utm_campaign": "blood-ene", "utm_content": tag})
                content = content.replace(f'href="{base}"', f'href="{html.escape(base + "?" + query, quote=True)}"')
            content = re.sub(r"<p>(Use code <strong>BLOODLAUNCH</strong>.*?)</p>",
                             r"<p data-bloodlaunch>\1</p>", content)
        if path == "guides/remove-duplicate-lines/index.html":
            # Keep the existing attributed checkouts and add this guide's UTM tags.
            for checkout, tag in (
                ("ch_Dh0KlxyMve5whlX", "remove-duplicates-curious"),
                ("ch_SEeBNZnP10tFpQh", "remove-duplicates-prompts"),
            ):
                base = f"https://whop.com/checkout/{checkout}/"
                query = urllib.parse.urlencode({"utm_source": "harbor", "utm_medium": "article",
                                                "utm_campaign": "blood-ene", "utm_content": tag})
                content = content.replace(f'href="{base}"', f'href="{html.escape(base + "?" + query, quote=True)}"')
            content = re.sub(r"<p>(Use code <strong>BLOODLAUNCH</strong>.*?)</p>",
                             r"<p data-bloodlaunch>\1</p>", content)
        if path == "guides/add-up-small-expenses/index.html":
            # store_links drops the query on this checkout; put the piece UTM back.
            base = "https://whop.com/checkout/ch_Dh0KlxyMve5whlX/"
            tagged = base + "?utm_source=harbor&utm_medium=article&utm_campaign=blood-ene&utm_content=b-w1-01"
            content = content.replace('href="' + base + '"', 'href="' + tagged + '"')
            content = content.replace(base + "<", tagged + "<")
            content = content.replace(base + " ", tagged + " ")
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

# ---------------------------------------------------------------- guides
GUIDES = os.path.join(ROOT, "guides")
GUIDE_DATE = "2026-12-28"

def parse_front_matter(text):
    meta, body = {}, text
    text = text.replace("\r\n", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            for line in text[4:end].split("\n"):
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip().strip('"')
            body = text[end + 4:].lstrip("\n")
    return meta, body

def split_list(v):
    return [x.strip() for x in (v or "").split(",") if x.strip()]

def load_guides():
    out = []
    if not os.path.isdir(GUIDES):
        return out
    for fn in sorted(os.listdir(GUIDES)):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(GUIDES, fn), encoding="utf-8") as f:
            meta, body = parse_front_matter(f.read())
        meta.setdefault("slug", fn[:-3])
        meta["body"] = body
        out.append(meta)
    out.sort(key=lambda g: (int(g.get("order", "99")), g["slug"]))
    return out

def guide_cta(g, kits, depth):
    # One discreet line pointing at the kit that matches the guide (or the bundle).
    b = "../" * depth
    want = g.get("cta", "Everything Bundle")
    k = next((k for k in kits if k["name"] == want), None)
    if not k and want == "Upgrade Kit":
        # The Upgrade Kit is sold on Whop but is not a card on the Kits page.
        k = {"name": "Upgrade Kit", "price": "USD 9", "url": "https://whop.com/blueprint-kits/blood-upgrade-kit-unofficial-by-the-drunk-kraken/"}
    k = k or next((k for k in kits if k["name"] == "Everything Bundle"), None)
    if not k:
        return ""
    if g.get("slug") == "blood-0-0-28-upgrade-guide":
        k = dict(k)
        k["url"] = k["url"].split("?")[0] + "?utm_source=harbor&utm_medium=article&utm_campaign=upgrade-0028&utm_content=footer"
    free = k["price"].lower() == "free"
    rel = "noopener noreferrer" if free else "sponsored noopener"
    price = "free" if free else k["price"]
    text = esc(g.get("cta_text") or "Want a head start?")
    code = "" if free or k["name"] not in ("Everything Bundle", "Upgrade Kit") else (' <span data-bloodlaunch>or <b>USD 23.20</b> with code <b>BLOODLAUNCH</b> (20% off) until January 11, 2027, 23:59 (UTC-3)</span>' if k["name"] == "Everything Bundle" else ' <span data-bloodlaunch>with code <b>BLOODLAUNCH</b> for 20% off until January 11, 2027, 23:59 (UTC-3)</span>')
    return (f'<p class="guidecta">{text} <a href="{esc(k["url"])}" rel="{rel}">{esc(k["name"])}</a> ({esc(price)}){code}. '
            f'<span class="note">Unofficial kit by The Drunk Kraken.</span> <a href="{b}kits/">All kits</a></p>')

def guide_links(g, packages, tools, depth):
    b = "../" * depth
    names = {p["name"] for p in packages}
    items = []
    for n in split_list(g.get("packages")):
        if n in names:
            items.append(f'<li><a href="{b}packages/{esc(n)}/">{esc(n)}</a> <span class="note">package</span></li>')
        else:
            print(f"warning: guide {g['slug']} links unknown package {n}", file=sys.stderr)
    tnames = {t["name"] for t in tools}
    for n in split_list(g.get("tools")):
        if n in tnames:
            items.append(f'<li><a href="{b}tools/#{esc(n)}">{esc(n)}</a> <span class="note">tool</span></li>')
        else:
            print(f"warning: guide {g['slug']} links unknown tool {n}", file=sys.stderr)
    items.append(f'<li><a href="{b}packages/">All packages</a></li>')
    items.append(f'<li><a href="{b}tools/">All tools</a></li>')
    items.append(f'<li><a href="{b}examples/">Examples</a></li>')
    return '<aside class="grel"><h2>Related in Blood Harbor</h2><ul>' + "".join(items) + "</ul></aside>"

def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</" + "script>\n"

ORG = {"@type": "Organization", "name": "The Drunk Kraken", "url": "https://github.com/drunk-kraken"}

def build_guides(packages, tools, kits):
    guides = load_guides()
    if not guides:
        return []
    by_slug = {g["slug"]: g for g in guides}
    urls = ["guides/"]
    for g in guides:
        slug = g["slug"]
        path = f"guides/{slug}/"
        canon = SITE + path
        h1 = g.get("h1") or g["title"]
        html_body = render_markdown(g["body"], "", "", local=True)
        related = [by_slug[x] for x in split_list(g.get("related")) if x in by_slug and x != slug]
        rel_html = ""
        if related:
            rel_html = '<nav class="gnext" aria-label="More guides"><h2>More guides</h2><ul>' + "".join(
                f'<li><a href="../{esc(r["slug"])}/">{esc(r.get("h1") or r["title"])}</a></li>' for r in related) + "</ul></nav>"
        ld = {
            "@context": "https://schema.org",
            "@type": "TechArticle",
            "headline": h1,
            "description": g["description"],
            "url": canon,
            "mainEntityOfPage": canon,
            "inLanguage": "en",
            "datePublished": g.get("date", GUIDE_DATE),
            "dateModified": g.get("date", GUIDE_DATE),
            "keywords": g.get("keyword", ""),
            "image": SITE + "assets/og.png",
            "author": ORG,
            "publisher": ORG,
            "isPartOf": {"@type": "WebSite", "name": "Blood Harbor", "url": SITE},
        }
        crumbs = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Blood Harbor", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "guides/"},
                {"@type": "ListItem", "position": 3, "name": h1, "item": canon},
            ],
        }
        extra_ld = ""
        if g.get("faq") == "true":
            faq_section = g["body"].split("\n## FAQ\n", 1)[1].split("\n## ", 1)[0]
            entities = []
            for part in re.split(r"(?m)^### ", faq_section)[1:]:
                question, answer = part.split("\n", 1)
                plain = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", answer.strip()).replace(chr(96), "").replace("**", "")
                entities.append({"@type": "Question", "name": question.strip(), "acceptedAnswer": {"@type": "Answer", "text": plain}})
            extra_ld = jsonld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities})
        document_head = ""
        custom_ld = os.path.join(GUIDES, slug + ".jsonld")
        if os.path.isfile(custom_ld):
            with open(custom_ld, encoding="utf-8") as f:
                document_head = "".join(jsonld(obj) for obj in json.load(f))
        gv = g.get("version") or "v0.0.26"
        if slug in BEGINNER_GUIDES:
            if gv != BEGINNER_BLOOD_VERSION:
                note = f'<p class="note">Blood {BEGINNER_BLOOD_VERSION} is now current. This guide was written for Blood {esc(gv)}. To upgrade an existing project, read the <a href="../blood-0-0-30-upgrade-guide/">Blood 0.0.30 upgrade guide</a>.</p>'
                html_body = re.sub(r"(</h1>)", lambda m: m.group(1) + "\n" + note, html_body, count=1)
        elif gv != BLOOD_VERSION:
            note = f'<p class="note">Blood {BLOOD_VERSION} is now current. This guide was written for Blood {esc(gv)}. To upgrade an existing project, read the <a href="../blood-0-0-28-upgrade-guide/">Blood 0.0.28 upgrade guide</a>.</p>'
            html_body = re.sub(r"(</h1>)", lambda m: m.group(1) + "\n" + note, html_body, count=1)
        if slug == "blood-0-0-30-upgrade-guide":
            html_body = re.sub(r'(<h2 id="what-changed-in-blood-0029">)', lambda m: ALWAYS_CURRENT + "\n" + m.group(1), html_body, count=1)
        body = f"""
<div class="page"><div class="wrap guide">
<div class="crumb"><a href="../../">Blood Harbor</a> / <a href="../">Guides</a> / {esc(h1)}</div>
<article class="readme gbody">
{html_body}
</article>
{guide_cta(g, kits, 2)}
<div class="gcols">
{guide_links(g, packages, tools, 2)}
{rel_html}
</div>
<p class="note gunoff">Unofficial guide by The Drunk Kraken, checked against Blood {gv}. Not affiliated with Anomaly or the Blood team.</p>
</div></div>
"""
        write(path + "index.html", layout(g["title"], body, 2, "guides", desc=g["description"], path=path, head_extra=jsonld(ld) + extra_ld + jsonld(crumbs), og_type="article", document_head=document_head))
        urls.append(path)
    cards = "".join(
        f'<article class="card gcard"><h3><a href="{esc(g["slug"])}/">{esc(g.get("h1") or g["title"])}</a></h3><p>{esc(g.get("summary") or g["description"])}</p></article>'
        for g in guides)
    cards += '<article class="card gcard"><h3><a href="../tools/blood-error-decoder/">Blood error decoder</a></h3><p>Paste a Blood compiler error or runtime trap and get the likely cause and the fix.</p></article>'
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Blood guides",
        "url": SITE + "guides/",
        "description": "Unofficial guides for the Blood programming language: install, hello world, comparisons, packages, editors, errors, deployment and AI agents.",
        "hasPart": [{"@type": "TechArticle", "headline": g.get("h1") or g["title"], "url": SITE + f"guides/{g['slug']}/"} for g in guides],
    }
    body = f"""
<div class="page"><div class="wrap">
<div class="crumb"><a href="../">Blood Harbor</a> / Guides</div>
<h1>Blood guides</h1>
<p class="lead">Practical, unofficial guides for the Blood programming language by Anomaly. The current release is Blood {BEGINNER_BLOOD_VERSION}; each guide notes the version it was checked against. From installing the compiler to shipping a binary.</p>
<div class="grid g3">{cards}</div>
{bundle_cta(kits, 1)}
</div></div>
"""
    write("guides/index.html", layout("Blood Guides: Install, Examples, Comparisons and More · Blood Harbor", body, 1, "guides",
          desc="Unofficial guides for the Blood programming language (v0.0.30): install Blood, hello world, Blood vs Rust, Go and Zig, packages, editor and LSP setup, errors, deploy and AI agents.",
          path="guides/", head_extra=jsonld(ld)))
    return urls

# ---------------------------------------------------------------- pages
START_HERE_HOME = '<div class="wrap"><aside class="start-here" data-start-here="home" style="margin:18px auto 0;max-width:920px;padding:14px 18px;border:1px solid #d8dfe0;border-left:5px solid #111314;border-radius:12px;background:#fafbfb;display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between;text-align:left"><span><b>New to Blood, or just curious?</b> Start here: what Blood is, how to install it, and your first small everyday scripts, step by step. No programming background needed.</span><a class="btn dark" href="start/">Start here →</a></aside></div>'
FREE_PUSH_HOME = '<div class="wrap"><aside class="free-push" data-free-push="harbor-free-01" style="margin:18px auto;max-width:920px;padding:14px 18px;border:1px solid #9fdde4;border-left:5px solid #00C4D6;border-radius:12px;background:#eefbfc;display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between;text-align:left"><span><b>Free: AGENTS.md Lite for Blood v0.0.28.</b> Rules that stop coding agents from writing Blood that does not compile. Direct download, no email. <span class="note">by The Drunk Kraken</span></span><a class="btn primary" href="https://drunk-kraken.github.io/blood-harbor/free/?utm_source=harbor&amp;utm_campaign=free-push&amp;utm_content=harbor-free-01" rel="noopener noreferrer">Get the free download</a></aside></div>'
FREE_PUSH_KITS = '<aside class="free-push" data-free-push="harbor-free-01" style="margin:18px auto;max-width:920px;padding:14px 18px;border:1px solid #9fdde4;border-left:5px solid #00C4D6;border-radius:12px;background:#eefbfc;display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between;text-align:left;margin:18px 0"><span><b>Free: AGENTS.md Lite for Blood v0.0.28.</b> Rules that stop coding agents from writing Blood that does not compile. Direct download, no email. <span class="note">by The Drunk Kraken</span></span><a class="btn primary" href="https://drunk-kraken.github.io/blood-harbor/free/?utm_source=harbor&amp;utm_campaign=free-push&amp;utm_content=harbor-free-01" rel="noopener noreferrer">Get the free download</a></aside>'
DECODER_TOOL_CARD = '<div class="panel" data-tool="blood-error-decoder" style="margin:14px 0;padding:14px 18px;border:1px solid #cfd6d8;border-radius:12px"><b>Blood error decoder</b> <span class="pill fp">By The Drunk Kraken</span><p style="margin:6px 0 10px">Paste a Blood compiler error or runtime trap and get the likely cause and the fix, for Blood v0.0.28. Runs in your browser.</p><a class="btn primary" href="blood-error-decoder/">Open the decoder</a></div>'

GUIDE_BANNER_HOME = '<div class="wrap"><aside class="start-here" data-guide-banner="home" aria-label="Free beginner guides" style="margin:18px auto 0;max-width:920px;padding:14px 18px;border:1px solid #d8dfe0;border-left:5px solid #111314;border-radius:12px;background:#fafbfb;color:#111314;text-align:left">Boring task? Try a free guide: <a href="https://drunk-kraken.github.io/blood-harbor/guides/batch-rename-photos/?utm_source=harbor&amp;utm_medium=article&amp;utm_campaign=blood-ene&amp;utm_content=harbor-guide-12">rename photos</a>, <a href="https://drunk-kraken.github.io/blood-harbor/guides/count-words-in-a-text-file/?utm_source=harbor&amp;utm_medium=article&amp;utm_campaign=blood-ene&amp;utm_content=harbor-guide-13">count words</a>, <a href="https://drunk-kraken.github.io/blood-harbor/guides/random-dinner-generator/?utm_source=harbor&amp;utm_medium=article&amp;utm_campaign=blood-ene&amp;utm_content=harbor-guide-14">pick dinner</a>, <a href="https://drunk-kraken.github.io/blood-harbor/guides/add-up-small-expenses/?utm_source=harbor&amp;utm_medium=article&amp;utm_campaign=blood-ene&amp;utm_content=b-w1-01">add up small expenses</a>. Blood is pre-alpha (0.0.28).</aside></div>'

def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    # Hand-written static pages and downloads (e.g. the free AGENTS.md Lite download page).
    static_dir = os.path.join(ROOT, "static")
    if os.path.isdir(static_dir):
        shutil.copytree(static_dir, OUT, dirs_exist_ok=True)
    pk = load("packages.json")
    packages = pk["packages"]
    cats = categories()
    with ThreadPoolExecutor(8) as ex:
        packages = list(ex.map(enrich, packages))
    for p in packages:
        p["category"] = cats.get(p["name"], "Other") if p["kind"] == "first-party" else "Community"
    spaces = load("spaces.json")["spaces"]
    kits = load("kits.json")["kits"]
    tools = load("tools.json")["tools"]
    affiliates = load_affiliates()
    n_fp = sum(1 for p in packages if p["kind"] == "first-party")
    n_com = len(packages) - n_fp
    live_spaces = [s for s in spaces if s.get("status") == "live"]
    missing = [p["name"] for p in packages if p["exists"] is False]
    no_readme = [p["name"] for p in packages if not p["readme_html"]]

    idx = [{"type": "Package", "name": p["name"], "description": p["description"], "category": p.get("category"), "repo": p["gh"], "href": f"packages/{p['name']}/"} for p in packages]
    idx += [{"type": "Space", "name": s["name"], "description": s["description"], "author": s.get("author"), "tags": s.get("tags"), "href": (f"spaces/{s['id']}/" if s.get("embed") and s.get("status") == "live" else (s.get("url") or "spaces/"))} for s in spaces]
    idx += [{"type": "Page", "name": "Examples", "description": "Blood by Example and Awesome Blood", "href": "examples/"},
            {"type": "Page", "name": "Kits", "description": "Templates, context packs and bundles by The Drunk Kraken", "href": "kits/"},
            {"type": "Page", "name": "Submit", "description": "Add a package or Space", "href": "submit/"},
            {"type": "Page", "name": "Guides", "description": "Unofficial Blood guides: install, hello world, comparisons, packages, editors, errors, deploy, cheatsheet, AI agents", "href": "guides/"}]
    idx += [{"type": "Guide", "name": g.get("h1") or g["title"], "description": g.get("summary") or g["description"], "href": f"guides/{g['slug']}/"} for g in load_guides()]
    idx += [{"type": "Tool", "name": "Blood error decoder", "description": "Paste a Blood compiler error or runtime trap and get the likely cause and the fix, for Blood v0.0.28.", "href": "tools/blood-error-decoder/"}]
    write("search.json", json.dumps(idx, ensure_ascii=False))
    pub = [{k: p.get(k) for k in ("name", "kind", "description", "license", "repo", "install", "ref", "path", "category", "stars", "updated")} for p in packages]
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    write("data/packages.json", json.dumps({"generated_for": f"Blood {PACKAGE_BLOOD_VERSION}", "built_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "note": pk.get("note"), "packages": pub}, indent=2, ensure_ascii=False))
    shutil.copy(os.path.join(DATA, "spaces.json"), os.path.join(OUT, "data", "spaces.json"))

    community = sorted([p for p in packages if p["kind"] == "community"], key=lambda p: (-(p["stars"] or 0), p["name"]))
    trending = community[:6]
    newest = sorted([p for p in packages if p["kind"] == "community" and p.get("updated")], key=lambda p: p["updated"], reverse=True)[:6]
    fp_picks = [p for n in ("http", "csv", "md", "ui", "bsqlite", "regex") for p in packages if p["name"] == n]
    featured = [s for s in spaces if s.get("featured")]
    body = f"""
<section class="hero"><div class="wrap">
<div class="eyebrow">Unofficial community hub for Blood {BLOOD_VERSION}</div>
<h1>Blood Harbor<span>.</span></h1>
<p class="tag">Deposit your packages. The Blood ecosystem, charted in one place: packages, playable Spaces and examples.</p>
<form class="search" role="search"><span class="ico" aria-hidden="true"></span>
<input id="hero-search" data-base="" type="search" placeholder="Search packages, Spaces and pages" autocomplete="off" aria-label="Search Blood Harbor">
<kbd>/</kbd><div id="hero-results" class="drop hidden" role="listbox"></div></form>
<div class="stats"><span class="stat"><i></i><b>{len(packages)}</b> packages</span><span class="stat"><i></i><b>{n_fp}</b> first-party</span><span class="stat"><i></i><b>{n_com}</b> community</span><span class="stat"><i></i><b>{len(live_spaces)}</b> playable Spaces</span></div>
</div></section>
{START_HERE_HOME}
{GUIDE_BANNER_HOME}
{FREE_PUSH_HOME}
<div class="wrap"><p class="note"><b>Updated for Blood 0.0.28.</b> <a href="guides/blood-0-0-28-upgrade-guide/">Read the Blood 0.0.28 upgrade guide →</a></p></div>
<section class="block"><div class="wrap">
<div class="shead"><h2>Featured Spaces <small>playable in the browser</small></h2><a class="more" href="spaces/">All Spaces →</a></div>
<div class="grid g3">{''.join(space_card(s, 0) for s in featured)}</div>
</div></section>
<section class="block"><div class="wrap">
<div class="shead"><h2>Trending community packages <small>by GitHub stars</small></h2><a class="more" href="packages/?kind=community">All community →</a></div>
<div class="grid g3">{''.join(pkg_card(p, 0) for p in trending)}</div>
</div></section>
<section class="block"><div class="wrap">
<div class="shead"><h2>Recently updated <small>community packages, by last push</small></h2><a class="more" href="packages/">All packages →</a></div>
<div class="grid g3">{''.join(pkg_card(p, 0) for p in newest)}</div>
</div></section>
<section class="block"><div class="wrap">
<div class="shead"><h2>First-party staples <small>ship with the compiler</small></h2><a class="more" href="packages/?kind=first-party">All first-party →</a></div>
<div class="grid g3">{''.join(pkg_card(p, 0) for p in fp_picks)}</div>
</div></section>
{(lambda gs: ('<section class="block"><div class="wrap"><div class="shead"><h2>Guides <small>unofficial guides for Blood ' + BLOOD_VERSION + ' and earlier releases</small></h2><a class="more" href="guides/">All guides →</a></div><div class="grid g3">' + ''.join(f'<article class="card gcard"><h3><a href="guides/{esc(g["slug"])}/">{esc(g.get("h1") or g["title"])}</a></h3><p>{esc(g.get("summary") or g["description"])}</p></article>' for g in gs[:6]) + '</div></div></section>') if gs else '')(load_guides())}
<section class="block"><div class="wrap">
<div class="shead"><h2>Kits <small>by The Drunk Kraken</small></h2><a class="more" href="kits/">All kits →</a></div>
<div class="grid g4">{''.join(kit_card(kit_slot(k, "home")) for k in kits)}</div>
</div></section>
<section class="block"><div class="wrap">
<div class="shead"><h2>Tools <small>the tool exchange</small></h2><a class="more" href="tools/">All tools →</a></div>
<div class="grid g3">{''.join(tool_card(t, 0) for t in tools[:6])}</div>
</div></section>
{('<section class="block"><div class="wrap">' + affiliate_block(affiliates, "home", 0) + '</div></section>') if affiliate_block(affiliates, "home", 0) else ""}
<section class="block"><div class="wrap">
<div class="shead"><h2>Ship faster <small>{SPONSOR_NOTE}</small></h2><a class="more" href="kits/">All kits →</a></div>
{sponsor_slots(kits, 0)}
</div></section>
"""
    write("index.html", layout("Blood Harbor · deposit your packages", body, 0, "home", path=""))

    all_sorted = sorted(packages, key=lambda p: p["name"])
    cat_opts = sorted({p.get("category") for p in packages if p["kind"] == "first-party"})
    body = f"""
<div class="page"><div class="wrap">
<h1>Packages</h1>
<p class="lead">Blood has no central registry. First-party packages ship with the compiler (<code>blood pkg add csv</code>); community packages come straight from Git. Every card has the exact install command, ready to copy.</p>
<div class="toolbar">
<div class="search"><span class="ico" aria-hidden="true"></span><input id="pkg-search" type="search" placeholder="Filter packages by name, description or category" autocomplete="off" aria-label="Filter packages"></div>
<div class="chips"><button class="chip on" data-filter-kind="all">All</button><button class="chip" data-filter-kind="first-party">First-party</button><button class="chip" data-filter-kind="community">Community</button></div>
<select class="sel" id="pkg-cat" aria-label="Category"><option value="all">All categories</option>{''.join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in cat_opts)}</select>
<select class="sel" id="pkg-sort" aria-label="Sort"><option value="name">Sort: name</option><option value="stars">Sort: stars</option><option value="updated">Sort: recently updated</option></select>
</div>
<p class="count" id="pkg-count"></p>
<div class="grid g3" id="pkg-list">{''.join(pkg_card(p, 1) for p in all_sorted)}</div>
<div class="empty hidden" id="pkg-empty">Nothing in the harbor by that name. <a href="../submit/">Know a package we missed? Add it.</a></div>
<p class="note" style="margin-top:18px">Stars are GitHub stars of the package repository, refreshed daily. A listing is not an audit or an endorsement.</p>
</div></div>
"""
    write("packages/index.html", layout("Packages · Blood Harbor", body, 1, "packages", path="packages/"))

    for p in packages:
        rel = [q for q in packages if q is not p and q.get("category") == p.get("category")][:4]
        readme = p["readme_html"] or f'<p>No README found for this package. See the <a href="{esc(p["repo"])}" rel="noopener noreferrer">repository</a>.</p>'
        src = f'<p class="note">README from <a href="{esc(p["readme_src"])}" rel="noopener noreferrer">{esc(p["readme_src"].replace("https://github.com/", ""))}</a>, rendered at build time.</p>' if p["readme_src"] else ""
        rows = [("Kind", "First-party" if p["kind"] == "first-party" else "Community"),
                ("License", esc(p.get("license") or "See repository")),
                ("Repository", f'<a href="{esc(p["repo"])}" rel="noopener noreferrer">{esc(p["gh"])}</a>')]
        if p["kind"] == "community":
            if p.get("ref"): rows.append(("Pin", f'<code>{esc(p["ref"][:12])}</code>'))
            if p.get("path"): rows.append(("Folder", f'<code>{esc(p["path"])}</code>'))
            if isinstance(p.get("stars"), int): rows.append(("GitHub stars", str(p["stars"])))
        else:
            rows.append(("Version", PACKAGE_BLOOD_VERSION))
        if p.get("updated"): rows.append(("Last push", esc(p["updated"])))
        if p.get("category"): rows.append(("Category", esc(p["category"])))
        kv = ''.join(f'<div class="kv"><span>{a}</span><span>{b}</span></div>' for a, b in rows)
        more = ('<div class="shead" style="margin-top:32px"><h2>More in ' + esc(p.get('category')) + '</h2></div><div class="grid g4">' + ''.join(pkg_card(q, 2) for q in rel) + '</div>') if rel else ''
        body = f"""
<div class="page"><div class="wrap">
<div class="crumb"><a href="../../packages/">Packages</a> / {esc(p['name'])}</div>
<div class="detail">
<div>
<div class="panel" style="margin-bottom:16px"><div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><h1 style="font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:32px;margin:0">{esc(p['name'])}</h1>{kind_pill(p['kind'])}</div><p class="lead" style="margin:6px 0 0">{esc(p['description'])}</p></div>
<div class="panel readme">{readme}{src}</div>
</div>
<aside class="side">
<div class="panel"><h4>Install</h4>{cmd_html(p['install'])}<p class="note" style="margin:8px 0 0">Run it inside your Blood project, then <code>blood pkg lock</code>.</p></div>
{COMMUNITY_NOTE if p["kind"] == "community" else ""}<div class="panel"><h4>Details</h4>{kv}</div>
<div class="panel"><h4>Links</h4><div class="kv"><span>Source</span><a href="{esc(p['repo'])}" rel="noopener noreferrer">Repository</a></div><div class="kv"><span>Learn</span><a href="https://drunk-kraken.github.io/blood-by-example/">Blood by Example</a></div><div class="kv"><span>Fix</span><a href="{REPO}/issues/new?template=add-package.yml" rel="noopener noreferrer">Suggest an edit</a></div></div>
</aside>
</div>
{more}
</div></div>
"""
        write(f"packages/{p['name']}/index.html", layout(f"{p['name']} · Blood Harbor", body, 2, "packages", desc=f"{p['name']}: {p['description']} Install with {p['install']}.", path=f"packages/{p['name']}/"))

    body = f"""
<div class="page"><div class="wrap">
<h1>Spaces</h1>
<p class="lead">Playable Blood demos that run in the browser. Board one, poke around, then read the source.</p>
<div class="toolbar">
<div class="search"><span class="ico" aria-hidden="true"></span><input id="space-search" type="search" placeholder="Filter Spaces" autocomplete="off" aria-label="Filter Spaces"></div>
<div class="chips"><button class="chip on" data-filter-space="all">All</button><button class="chip" data-filter-space="ours">By The Drunk Kraken</button><button class="chip" data-filter-space="community">Community</button></div>
</div>
<p class="count" id="space-count"></p>
<div class="grid g3" id="space-list">{''.join(space_card(s, 1) for s in spaces)}</div>
<p class="note" style="margin-top:18px">Community Spaces belong to their authors and open on their own sites. Built a Blood demo that runs in the browser? <a href="../submit/">Add it.</a></p>
{affiliate_block(affiliates, "spaces", 1)}
</div></div>
"""
    write("spaces/index.html", layout("Spaces · Blood Harbor", body, 1, "spaces", path="spaces/"))
    for s in spaces:
        if not s.get("embed") or s.get("status") != "live":
            continue
        body = f"""
<div class="page"><div class="wrap">
<div class="crumb"><a href="../../spaces/">Spaces</a> / {esc(s['name'])}</div>
<div class="shead"><div><h1 style="font-size:36px;margin:0;letter-spacing:-.03em">{esc(s['name'])}</h1><p class="lead" style="margin:4px 0 0">{esc(s['description'])}</p></div>
<div style="display:flex;gap:8px"><a class="btn primary" href="{esc(s['url'])}" target="_blank" rel="noopener noreferrer">Open full screen</a><a class="btn" href="{esc(s['repo'])}" rel="noopener noreferrer">Source</a></div></div>
<div class="embed"><iframe src="{esc(s['url'])}" title="{esc(s['name'])}" loading="lazy" allow="fullscreen; autoplay; gamepad" allowfullscreen></iframe></div>
<p class="note" style="margin-top:10px">by {esc(s.get('author'))}. If the demo does not load inside the frame, use “Open full screen”.</p>
</div></div>
"""
        write(f"spaces/{s['id']}/index.html", layout(f"{s['name']} · Spaces · Blood Harbor", body, 2, "spaces", desc=s["description"], path=f"spaces/{s['id']}/"))

    body = """
<div class="page"><div class="wrap">
<h1>Examples</h1>
<p class="lead">Learn Blood by reading code that runs.</p>
<div class="grid g2">
<a class="ex" href="https://drunk-kraken.github.io/blood-by-example/"><span class="ic"></span><span><h3>Blood by Example</h3><p>Tested Blood v0.0.26 examples and tutorials, one small program at a time.</p></span></a>
<a class="ex" href="https://github.com/drunk-kraken/awesome-blood" rel="noopener noreferrer"><span class="ic alt"></span><span><h3>Awesome Blood</h3><p>Curated Blood resources, free tested examples, AGENTS.md Lite and a docs MCP server.</p></span></a>
<a class="ex" href="https://github.com/anomalyco/blood/tree/v0.0.28/examples" rel="noopener noreferrer"><span class="ic"></span><span><h3>Official examples</h3><p>The examples folder in the Blood repository, from Anomaly.</p></span></a>
<a class="ex" href="../guides/"><span class="ic"></span><span><h3>Blood guides</h3><p>Install, hello world, Blood vs Rust, Go and Zig, packages, editors, errors, deployment and AI agents.</p></span></a>
<a class="ex" href="../packages/"><span class="ic alt"></span><span><h3>Package READMEs</h3><p>Most packages document themselves. Open any package to read its README.</p></span></a>
</div>
</div></div>
"""
    write("examples/index.html", layout("Examples · Blood Harbor", body, 1, "examples", path="examples/"))

    body = f"""
<div class="page"><div class="wrap">
<h1>Kits</h1>
<p class="lead">Ready-made Blood material from The Drunk Kraken, for when you would rather sail than rig the ship. Unofficial, targeting Blood {BLOOD_VERSION}.</p>
<p class="note"><b>Updated for Blood 0.0.28.</b> <a href="../guides/blood-0-0-28-upgrade-guide/">Read the Blood 0.0.28 upgrade guide →</a></p>
{ALWAYS_CURRENT}
{FREE_PUSH_KITS}
<div class="grid g4">{''.join(kit_card(k) for k in kits)}</div>
<p class="note" style="margin-top:18px">{SPONSOR_NOTE}. Checkout is handled by Whop. Prices in US dollars. <span data-bloodlaunch>Everything Bundle: USD 23.20 with code <b>BLOODLAUNCH</b> (20% off) until January 11, 2027, 23:59 (UTC-3).</span></p>
</div></div>
"""

    write("kits/index.html", layout("Kits · Blood Harbor", body, 1, "kits", path="kits/"))

    tool_issue = f"{REPO}/issues/new?template=add-tool.yml"
    body = f"""
<div class="page"><div class="wrap">
<h1>Tools</h1>
<p class="lead">The Blood tool exchange. Docs generators, package search, deploy templates, editor snippets and command-line helpers, each linked from its author's own repository at a pinned tag or commit.</p>
{DECODER_TOOL_CARD}
<div class="panel exchange"><b>How the exchange works.</b> Anyone can submit a tool by pull request or with the <a href="{tool_issue}" rel="noopener noreferrer">issue form</a>, linking their own repository with a pinned tag or commit. Blood Harbor only indexes and links: we never host binaries and never run submitted code in CI. Every submission is reviewed by hand before it is merged. Community-submitted entries are marked; review the code before running.</div>
<div class="shead" style="margin-top:26px"><h2>By The Drunk Kraken</h2></div>
<div class="grid g3">{''.join(tool_card(t, 1) for t in tools if t.get("kind") != "community")}</div>
<div class="shead" style="margin-top:30px"><h2>Community tools</h2></div>
<div class="grid g3">{''.join(tool_card(t, 1) for t in tools if t.get("kind") == "community")}</div>
<p class="note" style="margin-top:18px">Built a Blood tool? <a href="../submit/">Dock it in the harbor.</a></p>
{affiliate_block(affiliates, "tools", 1)}
{bundle_cta(kits, 1)}
<div class="shead" style="margin-top:34px"><h2>Ship faster <small>{SPONSOR_NOTE}</small></h2></div>
{sponsor_slots(kits, 1)}
</div></div>
"""
    write("tools/index.html", layout("Tools · Blood Harbor", body, 1, "tools", path="tools/"))

    pkg_example = json.dumps({"name": "mylib", "kind": "community", "description": "One line on what it does.", "license": "MIT", "repo": "https://github.com/owner/mylib", "ref": "v0.1.0", "path": None, "install": "blood pkg add github:owner/mylib@v0.1.0"}, indent=2)
    space_example = json.dumps({"id": "mydemo", "name": "My Demo", "description": "What it does in the browser.", "author": "owner", "kind": "community", "status": "live", "url": "https://owner.github.io/mydemo/", "repo": "https://github.com/owner/mydemo", "thumbnail": "assets/thumbs/mydemo.jpg", "embed": False, "featured": False, "tags": ["game", "wasm"]}, indent=2)
    issue_url = f"{REPO}/issues/new?template=add-package.yml"
    body = f"""
<div class="page"><div class="wrap">
<h1>Submit</h1>
<p class="lead">Got a Blood package, tool or playable demo? Dock it in the harbor. Two ways in: a pull request, or an issue if you would rather not touch JSON.</p>
<ol class="steps">
<li><b>Fork and edit the data.</b> Packages live in <a href="{REPO}/blob/main/site/data/packages.json" rel="noopener noreferrer"><code>site/data/packages.json</code></a>, tools in <a href="{REPO}/blob/main/site/data/tools.json" rel="noopener noreferrer"><code>site/data/tools.json</code></a>, Spaces in <a href="{REPO}/blob/main/site/data/spaces.json" rel="noopener noreferrer"><code>site/data/spaces.json</code></a>. Add one entry:
<pre>{esc(pkg_example)}</pre>
<pre>{esc(space_example)}</pre></li>
<li><b>Pin it.</b> <code>ref</code> is a tag or a full 40-character commit, because Blood refuses unpinned Git dependencies. Use <code>path</code> if the package sits in a subfolder, and <code>--name</code> in the install command if the repository name differs from the package name.</li>
<li><b>Check the command.</b> <code>blood pkg add ... --dry-run</code> should resolve on Blood {BLOOD_VERSION}. For a Space, the URL must load in a browser and the demo must be written in Blood.</li>
<li><b>Open a pull request.</b> The build renders each package README from its repository, so you do not need to paste docs. Prefer not to open a PR? <a href="{issue_url}" rel="noopener noreferrer">Open an “Add a package or Space” issue</a> with the same details.</li>
</ol>
<div class="panel exchange" style="margin-top:22px"><b>Tool exchange rules.</b> Link your own repository with a pinned tag or commit. Blood Harbor only indexes and links: we never host binaries and never run submitted code in CI. Every submission is reviewed by hand before it is merged. Community-submitted entries carry the note “community-submitted, review the code before running”.</div>
<p class="note" style="margin-top:18px">Listing is not an audit or an endorsement. Please only submit work you have the right to share.</p>
</div></div>
"""
    write("submit/index.html", layout("Submit · Blood Harbor", body, 1, "submit", path="submit/"))

    write("404.html", layout("Not found · Blood Harbor", '<div class="page"><div class="wrap"><h1>Lost at sea</h1><p class="lead">That page is not in the harbor. <a href="' + SITE + '">Back to Blood Harbor</a>.</p></div></div>', 0))
    guide_urls = build_guides(packages, tools, kits)
    write(".nojekyll", "")
    # Google Search Console ownership verification file (site root)
    write("google3fed241355a4b282.html", "google-site-verification: google3fed241355a4b282.html")
    # IndexNow ownership verification file
    write("8fe3f3b2fceb093fc40c7c5bee940491.txt", "8fe3f3b2fceb093fc40c7c5bee940491")
    urls = ["", "packages/", "spaces/", "tools/", "examples/", "kits/", "free/", "start/", "submit/"] + [f"packages/{p['name']}/" for p in packages] + [f"spaces/{s['id']}/" for s in spaces if s.get("embed") and s.get("status") == "live"] + guide_urls + ["tools/blood-error-decoder/"]
    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: " + SITE + "sitemap.xml\n")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    summary = {"packages": len(packages), "first_party": n_fp, "community": n_com, "spaces": len(spaces), "live_spaces": len(live_spaces), "missing_repos": missing, "no_readme": no_readme}
    print(json.dumps(summary))
    with open(os.path.join(ROOT, "build-summary.json"), "w") as f:
        json.dump(summary, f, indent=2)

if __name__ == "__main__":
    build()
