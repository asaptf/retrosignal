"""Build the arXiv submission from paper/paper.md.

    python paper/arxiv/build.py

Produces, in paper/arxiv/build/:
  main.tex          pdflatex-compatible LaTeX source
  figures/*.png     the figures the paper uses
  diagram1.pdf, diagram2.pdf
  main.pdf          compiled with tectonic, for checking
  retrosignal-arxiv.tar.gz   the upload for arXiv (sources only)

Needs pandoc and tectonic. The two diagrams are pre-rendered from the
paper's Mermaid blocks (paper/arxiv/diagram*.pdf; see README in this folder).
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "build"

MATH = re.compile(r"(\$\$.*?\$\$|\$[^$\n]+\$)", re.S)
TEXT_SUBS = {
    "σ": r"$\sigma$",
    "‖": r"$\|$",
    "°": r"$^\circ$",
    "±": r"$\pm$",
    "²¹Ne": r"$^{21}$Ne",
    "²⁰¹Hg": r"$^{201}$Hg",
    "⁹Be⁺": r"$^{9}$Be$^{+}$",
}


def fix_text(md: str) -> str:
    """Replace characters pdflatex cannot typeset, outside math and code only."""
    parts = re.split(r"(```.*?```|`[^`\n]*`)", md, flags=re.S)
    out = []
    for i, part in enumerate(parts):
        if i % 2:  # code
            out.append(part)
            continue
        pieces = MATH.split(part)
        for j, piece in enumerate(pieces):
            if j % 2 == 0:
                for a, b in sorted(TEXT_SUBS.items(), key=lambda kv: -len(kv[0])):
                    piece = piece.replace(a, b)
            pieces[j] = piece
        out.append("".join(pieces))
    return "".join(out)


def latex_escape_caption(text: str) -> str:
    return text.replace("%", r"\%").replace("&", r"\&").replace("#", r"\#")


def main() -> None:
    md = (ROOT / "paper" / "paper.md").read_text()

    title = re.match(r"# (.+)\n", md).group(1).strip()
    author = re.search(r"^\*\*(.+?)\*\*\s*$", md, flags=re.M).group(1)
    status = re.search(r"^\*(Preprint.+?)\*\s*$", md, flags=re.M).group(1)
    abstract = re.search(r"## Abstract\n\n(.+?)\n\n## 1\.", md, flags=re.S).group(1).strip()
    body = md[md.index("## 1. Introduction") :]

    # Mermaid diagrams -> pre-rendered PDFs with unnumbered captions.
    n = 0

    def diagram(m: re.Match) -> str:
        nonlocal n
        n += 1
        caption = m.group(1).strip()
        return (
            "```{=latex}\n\\begin{figure}[t]\n\\centering\n"
            f"\\includegraphics[width=\\linewidth]{{diagram{n}.pdf}}\n"
            f"\\caption*{{\\textbf{{Diagram {n}.}} {caption}}}\n"
            "\\end{figure}\n```"
        )

    body = re.sub(
        r"```mermaid\n.*?```\s*\n\*\*Diagram \d+\.\*\* (.+?)\n(?=\n)", diagram, body, flags=re.S
    )

    # Figure + "**Figure N.** caption" -> implicit figure with that caption.
    body = re.sub(
        r"!\[[^\]]*\]\(\.\./figures/([^)]+)\)\s*\n\s*\*\*Figure \d+\.\*\* (.+?)\n(?=\n)",
        lambda m: f"![{m.group(2).strip()}](figures/{m.group(1)})\n",
        body,
        flags=re.S,
    )

    body = fix_text(body)
    abstract = fix_text(abstract)

    OUT.mkdir(exist_ok=True)
    (OUT / "figures").mkdir(exist_ok=True)
    used = sorted(set(re.findall(r"\]\(figures/([^)]+)\)", body)))
    for f in used:
        shutil.copy(ROOT / "figures" / f, OUT / "figures" / f)
    for d in ("diagram1.pdf", "diagram2.pdf"):
        shutil.copy(HERE / d, OUT / d)

    meta = OUT / "meta.yaml"
    meta.write_text(
        "---\n"
        f"title: {title!r}\n"
        f"author: {author!r}\n"
        f"date: {status!r}\n"
        "abstract: |\n  " + abstract.replace("\n", "\n  ") + "\n"
        "documentclass: article\n"
        "fontsize: 11pt\n"
        "geometry: margin=2.4cm\n"
        "colorlinks: true\n"
        "linkcolor: blue\n"
        "urlcolor: blue\n"
        "header-includes:\n"
        "  - \\usepackage{caption}\n"
        "  - \\captionsetup{font=small,labelfont=bf}\n"
        "  - \\usepackage{float}\n"
        "...\n"
    )
    (OUT / "body.md").write_text(body)
    subprocess.run(
        [
            "pandoc",
            "--from",
            "markdown+smart+tex_math_dollars",
            "--to",
            "latex",
            "--standalone",
            str(meta),
            str(OUT / "body.md"),
            "-o",
            str(OUT / "main.tex"),
        ],
        check=True,
    )
    meta.unlink()
    (OUT / "body.md").unlink()

    subprocess.run(["tectonic", "--keep-logs", "main.tex"], cwd=OUT, check=True)

    tar = OUT / "retrosignal-arxiv.tar.gz"
    with tarfile.open(tar, "w:gz") as t:
        t.add(OUT / "main.tex", arcname="main.tex")
        for d in ("diagram1.pdf", "diagram2.pdf"):
            t.add(OUT / d, arcname=d)
        for f in used:
            t.add(OUT / "figures" / f, arcname=f"figures/{f}")
    print("wrote", OUT / "main.pdf", "and", tar)


if __name__ == "__main__":
    main()
