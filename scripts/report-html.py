#!/usr/bin/env python3
"""Turns the report (a restricted Markdown: headings, paragraphs, lists, pipe tables, fenced code,
bold, inline code, links) into the HTML page, with the page's own stylesheet.

Usage: report-html.py <REPORT.md> <out.html> [--standalone] [--head=<markup>]

Without --standalone the output is the page content alone (title, style, markup), which is what a
host that supplies its own document skeleton wants; with it the output is a complete document.
--head adds markup of the host's own (a meta element, for example) before the stylesheet.
"""
import html
import re
import sys

STYLE = r"""
/* Layout: a contents rail beside one reading column; prose keeps a reading width and tables
   may run to the full column, each in its own scroll container. Ethrex design system. */
:root {
  --bg: #05070a; --surface: #0a0d12; --card: #11151c;
  --fg-1: #ebeef2; --fg-2: #b8c0cd; --fg-3: #8893a4; --fg-4: #5a6577;
  --border-1: #2a323f; --border-2: #1f2530;
  --accent: #3a8eff; --accent-2: #ff5547; --accent-3: #2ae89a;
  --code-bg: #0d1117; --code-border: #1f2530; --row: #0c1016;
  --font-display: "Red Hat Display", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  color-scheme: dark;
}
@media (prefers-color-scheme: light) {
  :root:not([data-theme="dark"]) {
    --bg: #f7f8fa; --surface: #ffffff; --card: #ffffff;
    --fg-1: #05070a; --fg-2: #2a323f; --fg-3: #5a6577; --fg-4: #8893a4;
    --border-1: #d8dde5; --border-2: #ebeef2;
    --accent: #1255bd; --accent-2: #bc2317; --accent-3: #0b7a4f;
    --code-bg: #f1f4f8; --code-border: #e3e8ef; --row: #f1f4f8;
    color-scheme: light;
  }
}
:root[data-theme="light"] {
  --bg: #f7f8fa; --surface: #ffffff; --card: #ffffff;
  --fg-1: #05070a; --fg-2: #2a323f; --fg-3: #5a6577; --fg-4: #8893a4;
  --border-1: #d8dde5; --border-2: #ebeef2;
  --accent: #1255bd; --accent-2: #bc2317; --accent-3: #0b7a4f;
  --code-bg: #f1f4f8; --code-border: #e3e8ef; --row: #f1f4f8;
  color-scheme: light;
}
body {
  margin: 0; background: var(--bg); color: var(--fg-2);
  font-family: var(--font-display); font-size: 15px; line-height: 1.55;
  -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility;
}
.page {
  max-width: 1240px; margin: 0 auto; padding-block: 48px 96px;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; grid-template-columns: 220px minmax(0, 1fr); gap: 48px; align-items: start;
}
nav.contents {
  position: sticky; top: calc(env(safe-area-inset-top, 0px) + 24px);
  max-height: calc(100vh - 48px); overflow-y: auto;
  font-size: 13px; line-height: 1.35; border-left: 1px solid var(--border-2); padding-left: 16px;
}
nav.contents p { margin: 0 0 12px; font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.08em;
  text-transform: uppercase; color: var(--fg-4); }
nav.contents ol { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 9px; }
nav.contents a { color: var(--fg-3); text-decoration: none; }
nav.contents a:hover, nav.contents a:focus-visible { color: var(--accent); }
main { min-width: 0; display: flex; flex-direction: column; gap: 14px; }
main > * { margin: 0; }
h1, h2, h3, h4 { color: var(--fg-1); text-wrap: balance; line-height: 1.2; }
h1 { font-size: clamp(26px, 3.4vw, 38px); font-weight: 800; letter-spacing: -0.015em; max-width: 26ch; }
h2 { font-size: 24px; font-weight: 700; margin-top: 44px; padding-top: 28px; border-top: 1px solid var(--border-1);
  scroll-margin-top: 24px; }
h3 { font-size: 18px; font-weight: 700; margin-top: 22px; scroll-margin-top: 24px; }
h4 { font-size: 15px; font-weight: 700; margin-top: 12px; color: var(--fg-2); }
p, ul, ol, pre { max-width: 76ch; }
p.lede { font-size: 17px; color: var(--fg-3); }
ul, ol { padding-left: 22px; display: flex; flex-direction: column; gap: 7px; }
li > ul, li > ol { margin-top: 7px; }
strong { color: var(--fg-1); font-weight: 600; }
a { color: var(--accent); text-underline-offset: 3px; }
a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 2px; }
code { font-family: var(--font-mono); font-size: 0.86em; background: var(--code-bg);
  border: 1px solid var(--code-border); border-radius: 2px; padding: 1px 4px; overflow-wrap: anywhere; }
pre { background: var(--code-bg); border: 1px solid var(--code-border); border-radius: 4px; padding: 14px 16px;
  overflow-x: auto; font-family: var(--font-mono); font-size: 12.5px; line-height: 1.5; color: var(--fg-2); }
pre code { background: none; border: 0; padding: 0; font-size: inherit; overflow-wrap: normal; }
.table-scroll { overflow-x: auto; border: 1px solid var(--border-2); border-radius: 4px; background: var(--surface);
  margin-block: 4px; }
table { border-collapse: collapse; width: 100%; font-size: 13px; font-variant-numeric: tabular-nums; }
th, td { padding: 8px 12px; text-align: left; vertical-align: top; border-bottom: 1px solid var(--border-2); }
th { font-weight: 600; color: var(--fg-1); background: var(--card); border-bottom: 1px solid var(--border-1);
  font-size: 12px; line-height: 1.3; min-width: 84px; }
tbody tr:last-child td { border-bottom: 0; }
tbody tr:nth-child(even) td { background: var(--row); }
td.num, th.num { text-align: right; white-space: nowrap; }
td:first-child, th:first-child { color: var(--fg-1); min-width: 150px; }
td.wide { min-width: 240px; white-space: normal; }
@media (max-width: 920px) {
  .page { grid-template-columns: minmax(0, 1fr); gap: 28px; padding-block: 28px 64px; }
  nav.contents { position: static; max-height: none; border-left: 0; padding-left: 0;
    border-bottom: 1px solid var(--border-2); padding-bottom: 20px; }
  nav.contents ol { flex-direction: row; flex-wrap: wrap; gap: 8px 16px; }
}
@media (prefers-reduced-motion: no-preference) { html { scroll-behavior: smooth; } }
"""

FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@400;500;600;700;800'
         '&family=JetBrains+Mono:wght@400;500;600&display=swap">')


def inline(text):
    parts = re.split(r"(`[^`]*`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) >= 2:
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
            continue
        part = html.escape(part, quote=False)
        part = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', part)
        part = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", part)
        part = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", part)
        out.append(part)
    return "".join(out)


def slug(text, used):
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "section"
    name, i = base, 2
    while name in used:
        name, i = f"{base}-{i}", i + 1
    used.add(name)
    return name


def table(lines):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    head, align, body = rows[0], rows[1], rows[2:]
    right = [cell.endswith(":") and not cell.startswith(":") for cell in align]
    numeric = lambda cell: bool(re.match(r"^[\s+\-−]?[\d.,]+(\s|%|x|$)", cell)) or cell in ("", "n/a")
    out = ['<div class="table-scroll"><table><thead><tr>']
    for i, cell in enumerate(head):
        cls = ' class="num"' if i < len(right) and right[i] and i > 0 else ""
        out.append(f"<th{cls}>{inline(cell)}</th>")
    out.append("</tr></thead><tbody>")
    for row in body:
        out.append("<tr>")
        for i, cell in enumerate(row):
            if i > 0 and i < len(right) and right[i] and (numeric(cell) or len(cell) < 28):
                cls = ' class="num"'
            elif len(cell) > 60:
                cls = ' class="wide"'
            else:
                cls = ""
            out.append(f"<td{cls}>{inline(cell)}</td>")
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def lists(lines):
    """Nested bullet and numbered lists from indented lines; a deeper-indented line that is not an
    item continues the item above it."""
    items = []
    for line in lines:
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if m:
            ordered = m.group(2)[0].isdigit()
            items.append([len(m.group(1)), "ol" if ordered else "ul", m.group(3), int(m.group(2)[:-1]) if ordered else 0])
        elif items:
            items[-1][2] += " " + line.strip()
    out, stack = [], []
    for indent, kind, text, number in items:
        while stack and stack[-1][0] > indent:
            out.append(f"</li></{stack.pop()[1]}>")
        if stack and stack[-1][0] == indent:
            out.append("</li>")
            if stack[-1][1] != kind:
                out.append(f"</{stack.pop()[1]}>")
        if not stack or stack[-1][0] < indent:
            # A numbered list keeps the number it starts at: the report's findings run on across groups.
            out.append(f'<ol start="{number}">' if kind == "ol" and number > 1 else f"<{kind}>")
            stack.append((indent, kind))
        out.append(f"<li>{inline(text)}")
    while stack:
        out.append(f"</li></{stack.pop()[1]}>")
    return "".join(out)


def convert(markdown):
    lines = markdown.split("\n")
    out, toc, used = [], [], set()
    title = "Report"
    i, first_paragraph = 0, True
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.strip().startswith("<!--"):
            i += 1
            continue
        if line.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1:j])) + "</code></pre>")
            i = j + 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1:
                title = text
                out.append(f"<h1>{inline(text)}</h1>")
            else:
                name = slug(text, used)
                if level == 2:
                    toc.append((name, text))
                out.append(f'<h{level} id="{name}">{inline(text)}</h{level}>')
            i += 1
            continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            out.append(table(lines[i:j]))
            i = j
            continue
        if re.match(r"^\s*([-*]|\d+\.)\s+", line):
            j = i
            while j < len(lines) and (re.match(r"^\s*([-*]|\d+\.)\s+", lines[j]) or (lines[j].startswith("  ") and lines[j].strip())):
                j += 1
            out.append(lists(lines[i:j]))
            i = j
            continue
        j = i
        while j < len(lines) and lines[j].strip() and not re.match(r"^(#{1,4}\s|```|\s*([-*]|\d+\.)\s+|\s*\|)", lines[j]):
            j += 1
        text = " ".join(l.strip() for l in lines[i:j])
        out.append(f"<p>{inline(text)}</p>")
        i = j if j > i else i + 1
    return title, toc, "\n".join(out)


def main():
    source, target = sys.argv[1], sys.argv[2]
    standalone = "--standalone" in sys.argv
    title, toc, body = convert(open(source).read())
    short = lambda text: re.sub(r"^([A-H])\.\s+", r"\1 · ", text)
    nav = '<nav class="contents" aria-label="Contents"><p>Contents</p><ol>' + "".join(
        f'<li><a href="#{name}">{html.escape(short(text))}</a></li>' for name, text in toc) + "</ol></nav>"
    extra = next((arg.split("=", 1)[1] for arg in sys.argv if arg.startswith("--head=")), "")
    page = (f"<title>PQ execution proposals for Hegotá</title>\n"
            f'{extra}\n{FONTS}\n<style>{STYLE}</style>\n'
            f'<div class="page">\n{nav}\n<main>\n{body}\n</main>\n</div>\n')
    if standalone:
        page = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                + page.split("<div class=\"page\">")[0] + "</head>\n<body>\n<div class=\"page\">"
                + page.split("<div class=\"page\">")[1] + "</body>\n</html>\n")
    open(target, "w").write(page)
    print(f"{target}: {len(page):,} bytes, {len(toc)} sections, title {title[:60]!r}")


if __name__ == "__main__":
    main()
