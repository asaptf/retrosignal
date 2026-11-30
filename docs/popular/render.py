"""Render a popular-science article to PDF with WeasyPrint.

    python docs/popular/render.py docs/popular/ru/article.md ~/Desktop/out.pdf [lang]

Needs ``pandoc`` and ``weasyprint`` on PATH. Image paths in the Markdown are
resolved relative to the article file. An image paragraph followed by an
italic paragraph becomes a figure with that caption; the first section is set
as a highlighted summary box; the last section (references) in smaller type.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).expanduser()
LANG = sys.argv[3] if len(sys.argv) > 3 else "ru"

body = subprocess.run(
    ["pandoc", "--from", "markdown-implicit_figures+smart", "--to", "html5", "--wrap=none"],
    input=SRC.read_text(),
    capture_output=True,
    text=True,
    check=True,
).stdout


def figure(m: re.Match) -> str:
    src = (SRC.parent / m.group(1)).resolve()
    img = f'<img src="file://{src}" alt="{m.group(2)}" />'
    return f"<figure>{img}<figcaption>{m.group(3)}</figcaption></figure>"


body = re.sub(
    r'<p><img src="([^"]+)" alt="([^"]*)" /></p>\s*<p><em>(.*?)</em></p>', figure, body, flags=re.S
)
m = re.search(r"(<h2[^>]*>.*?</h2>.*?)(?=<h2)", body, flags=re.S)
if m:
    body = body[: m.start()] + f'<section class="tldr">{m.group(1)}</section>' + body[m.end() :]
last = body.rfind("<h2")
body = body[:last] + '<div class="refs">' + body[last:] + "</div>"
body = re.sub(r"<p>(Андрей Сапунов|Andrey Sapunov)</p>", r'<p class="byline">\1</p>', body, count=1)

title = re.search(r"<h1[^>]*>(.*?)</h1>", body, flags=re.S).group(1)
html = f"""<!doctype html>
<html lang="{LANG}"><head><meta charset="utf-8"><title>{title}</title>
<link rel="stylesheet" href="file://{HERE / "style.css"}"></head>
<body>{body}</body></html>"""
tmp = OUT.with_suffix(".html")
tmp.write_text(html)
subprocess.run(["weasyprint", str(tmp), str(OUT)], check=True)
tmp.unlink()
print("wrote", OUT)
