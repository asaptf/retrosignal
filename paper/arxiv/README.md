# arXiv submission

`python paper/arxiv/build.py` turns `paper/paper.md` into a pdflatex-compatible
`build/main.tex`, compiles `build/main.pdf` with tectonic for checking, and
packs `build/retrosignal-arxiv.tar.gz` (sources and figures only) for upload.
`build/` is not committed.

The two diagrams are rendered from the Mermaid blocks of the paper with
mermaid-cli and committed here as `diagram1.pdf` and `diagram2.pdf`:

```bash
npx -y @mermaid-js/mermaid-cli@11.4.2 -i diagram1.mmd -o diagram1.pdf -b white --pdfFit
```

Re-render them if the diagrams in the paper change.

## Metadata for the submission form

- **Title:** Testing retrocausal signalling claims: post-selected closed timelike curves, crosstalk-aware no-signalling tests, and a pre-registered commit–reveal protocol
- **Authors:** Andrey Sapunov
- **Primary category:** quant-ph
- **Comments:** 21 pages, 7 figures, 2 diagrams. Code, data and figures: https://github.com/asaptf/retrosignal
- **License:** CC BY 4.0
- **Abstract:** the abstract of `paper/paper.md` (1879 characters; arXiv's limit is 1920). Inline math in `$...$` is accepted by the form.

## Before submitting

- A first submission to quant-ph usually needs an endorsement from an
  established author in that category.
- Have at least one human physicist read the paper; so far all reviews have
  been by AI systems.
- The Zenodo DOI of release 0.3.0 (10.5281/zenodo.24707410) is in the
  paper's data-availability section; update it if a later release is cited.
