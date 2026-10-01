# Setup

How to rebuild this thesis exactly as it was submitted, and how to set up the same writing
environment for a new thesis. What the thesis is about is in [README.md](README.md).

## Environment snapshot

Recorded at submission, September 2026:

| Component | Version |
|---|---|
| Operating system | Ubuntu 26.04 LTS in WSL2 on Windows |
| TeX distribution | TeX Live 2025, Ubuntu packages (`texlive-full` 2025.20260124-1) |
| Engine | pdfTeX 1.40.28 (pdfLaTeX) |
| Build tool | latexmk 4.87 |
| Document class | KOMA-Script `scrbook` 3.49 |
| Bibliography | BibTeX with natbib, style `plainnat` |
| Acronyms | glossaries-extra 1.9, built with `makeglossaries` |
| pandoc | 3.7.0.2 (only for `extract_prose.py`) |
| Python | 3.14, standard library only (only for `extract_prose.py`) |
| Editor | VS Code connected to WSL, with LaTeX Workshop 10.19.0 and LTeX+ 15.7.1 |
| PDF tools | poppler-utils (`pdfinfo`, `pdftotext`, `pdftoppm`) |

[`docs/latex-packages.txt`](docs/latex-packages.txt) lists every LaTeX class, package and font file
the thesis loads, with its version. If a future build comes out different, compare against it.

## Rebuilding the thesis

### 1. Install the toolchain

Installing the same Ubuntu release is the simplest way to get the same TeX Live: LTS releases are
supported for five years, and Ubuntu 26.04 ships TeX Live 2025.

In Windows PowerShell, list the available distributions and install the Ubuntu 26.04 one:

```powershell
wsl --list --online
wsl --install -d <name of the Ubuntu 26.04 entry>
```

Inside Ubuntu:

```bash
sudo apt update
sudo apt install texlive-full latexmk pandoc python3 poppler-utils git
```

`texlive-full` takes 10–15 GB but avoids missing-package errors. If Ubuntu 26.04 is no longer
available, install TeX Live 2025 from the TeX Users Group's historic archive
(<https://tug.org/historic/>) and check the versions against `docs/latex-packages.txt`.

### 2. Build

```bash
git clone https://github.com/Devashish-Pisal/bachelor-thesis.git
cd bachelor-thesis
latexmk
pdfinfo main.pdf | grep -E 'Producer|Pages'    # expect pdfTeX-1.40.28 and 73 pages
```

The repository's [`.latexmkrc`](.latexmkrc) fixes the two things a plain `latexmk` gets wrong on
this system:

- **Engine.** Ubuntu's `/etc/LatexMk` sets `$pdf_mode = 4`, so without the repository file
  `latexmk` compiles with LuaLaTeX. The thesis is typeset with pdfLaTeX; a LuaLaTeX build of the
  same sources reflows hyphenation and line breaks throughout the document.
- **List of Acronyms.** `latexmk` does not know about `glossaries-extra` on its own. The rc file
  runs `makeglossaries` whenever the acronym list needs it; without it, a build from a clean
  checkout shows "This document is incomplete" on the List of Acronyms page.

When the file was added (2026-10-01), a clean `latexmk` build was byte-identical to the earlier
manual sequence (`latexmk -pdf main.tex`, `makeglossaries main`, `latexmk -pdf main.tex`) built with
the same `SOURCE_DATE_EPOCH`.

| Command | What it does |
|---|---|
| `latexmk` | Build or update `main.pdf` (pdfLaTeX, BibTeX and makeglossaries as needed) |
| `latexmk -c` | Remove the generated files, keep `main.pdf` |
| `latexmk -C` | Remove the generated files and `main.pdf`; the next `latexmk` builds from scratch |

`main.pdf` is committed. Commit it together with the source change that produced it.

### 3. The submitted version

The tag `submitted-2026-09-30` marks the commit the submitted PDF was built from. The tag predates
`.latexmkrc`, so bring the file along, and pin the date: the title page prints `\today`
(`frontmatter/variables.tex`), so a plain rebuild shows the build date.

```bash
git checkout submitted-2026-09-30
git show main:.latexmkrc > .latexmkrc
SOURCE_DATE_EPOCH=$(date -d '2026-09-30 12:00' +%s) FORCE_SOURCE_DATE=1 latexmk -g
```

Checked on 2026-10-01: this reproduces the `main.pdf` committed at the tag, with identical text and
all 73 pages rendering pixel-identically. The uploaded PDF had the real signature in place of the
sample image `images/signature.png`; the signature itself is not in the repository.

## Writing environment

### Editor

VS Code on Windows, connected to Ubuntu through the WSL extension, with these extensions installed
on the WSL side:

- **LaTeX Workshop** (James Yu). Its `latexmk` recipe picks up `.latexmkrc`, so it builds with
  pdfLaTeX and generates the acronym list.
- **LTeX+** for grammar and spelling. The project dictionary, disabled rules and hidden false
  positives are committed as `.vscode/ltex.dictionary.en-US.txt`,
  `.vscode/ltex.disabledRules.en-US.txt` and `.vscode/ltex.hiddenFalsePositives.en-US.txt`, and
  LTeX+ adds to them when you use its quick fixes. Expect false positives in the German
  Zusammenfassung; check it separately with the language set to `de-DE`.

### Plain-text export for proofreading

`extract_prose.py` turns the abstract and each chapter into plain text that reads like the compiled
PDF: natbib citations come from `main.bbl`, `\Cref` numbers from the `.aux` files and `\gls`
acronyms from `frontmatter/acronyms.tex`. Every paragraph is one line; figure and table captions
are kept as their own paragraphs, while table cells, figure text and equations are dropped. It needs
pandoc and a completed build, and never modifies the `.tex` sources.

```bash
python3 extract_prose.py                 # proofreading/abstract.txt + proofreading/<chapter>.txt
python3 extract_prose.py --plan 2000     # also one file per \section -> proofreading/sections/,
                                         # grouped into <=2000-word batches for proofreading in pieces
python3 extract_prose.py --no-captions   # body text only, without the figure/table captions
python3 extract_prose.py --help
```

`abstract.txt` holds both the Abstract and the Zusammenfassung; the per-section files split them
apart. `--by-section` writes the per-section files without the batch listing. `proofreading/` is
gitignored. [`prose_generation.txt`](prose_generation.txt) documents the same commands.

### Bibliography

`references.bib` was exported from Zotero. Every entry has author, title, year and url; arXiv
papers add eprint, published papers their venue. Most keys combine the first author, the first
words of the title and the year, e.g. `nauenForAugRecombiningForegrounds2025b`. In the text, `\citet{}` is used
when the authors are the subject of the sentence and `\citep{}` otherwise.

### Claude Code

[`.claude/settings.json`](.claude/settings.json) holds the permission rules used with Claude Code
in this repository:

- **Allowed without asking:** read-only git commands and the LaTeX engines.
- **Ask first:** `git add`, `commit`, `push` and the other history-changing git commands, package
  installs, Docker, SSH and downloads.
- **Denied:** destructive commands (`git reset --hard`, `git clean`, force pushes) and reading
  secrets.

Shell commands run in a sandbox, and `autoAllowBashIfSandboxed` lets sandboxed commands that match
no rule run without asking. One consequence: `git -C <path> add` does not match the `git add *`
rule and is therefore not asked about, so run git from the repository root. Claude Code keeps its
own notes for a project outside the repository, under `~/.claude/projects/<project path>/memory/`.
For a new thesis, copy `.claude/` and write a new `CLAUDE.md` describing the new project.

## LaTeX conventions

The house style of this thesis, worth keeping for the next one:

- **Class and fonts:** KOMA-Script `scrbook` (A4, 11pt, two-sided, `openany`), `mathdesign` with
  Bitstream Charter, `microtype`. Paragraphs are separated by vertical space (`parskip`), never by
  `\\` or `\vspace`.
- **Labels:** kebab-case with a type prefix: `chap:`, `sec:`, `subsec:`, `fig:`, `tab:`, `eq:`,
  `lst:`, e.g. `fig:compute-envelope`.
- **Cross-references:** `\Cref{}` everywhere, with several targets in one call
  (`\Cref{fig:a,fig:b}`). `cleveref` is loaded before `listings`, so `\Cref` cannot name code
  listings; those are referenced with `\ref`.
- **Captions:** a bold one-line statement, then the explanation. No numbers in captions; they
  belong in the text, where they are easier to keep in step with the data.
- **Tables:** `booktabs` rules and `siunitx` `S` columns, no vertical rules. Wide tables use
  `table*`, multi-line cells `\makecell`.
- **Acronyms:** defined once in `frontmatter/acronyms.tex` with `\newacronym`, always used through
  `\gls{}`/`\glspl{}`, which print the long form on first use. The List of Acronyms uses the custom
  `acronymtable` style defined in `main.tex`.
- **Symbols:** the scaling-law prefactor is set upright, `\mathrm{a}`, because Charter's italic
  `a` is hard to tell apart from `\alpha`.
- **Superseded text** is parked in `\begin{comment} … \end{comment}` instead of being deleted.

## Starting a new thesis from this one

1. Copy the infrastructure: `main.tex`, `.latexmkrc`, `.gitignore`, `frontmatter/`,
   `backmatter/appendix.tex`, `extract_prose.py`, `prose_generation.txt`, `.vscode/` and `.claude/`.
2. Replace the content: title, author, examiners and thesis type in `frontmatter/variables.tex`;
   the abstract, the acronyms and the authorship statement (check the wording the new university
   requires); the chapters and their `\include` lines in `main.tex`; `references.bib`; `images/`.
3. Prune the LTeX+ lists in `.vscode/`: keep the general vocabulary, drop thesis-specific terms.
4. Build with `latexmk` and confirm that `pdfinfo main.pdf` reports pdfTeX.

## Repository layout

```text
bachelor-thesis/
├── main.tex                 # preamble and \include order
├── main.pdf                 # compiled thesis (committed)
├── .latexmkrc               # build configuration: pdfLaTeX + makeglossaries
├── references.bib           # bibliography
├── frontmatter/             # title page, authorship statement, abstract, acronyms, variables
├── chapters/                # the seven chapters, plus result.tex and discussion.tex (unused leftovers)
├── backmatter/              # appendix: extra figures, per-run tables, code listing
├── images/                  # thesis figures (PDF), grouped by analysis
├── docs/                    # LaTeX package versions, README figures
├── extract_prose.py         # plain-text export for proofreading
├── prose_generation.txt     # usage notes for extract_prose.py
├── .vscode/                 # LTeX+ dictionary, disabled rules, hidden false positives
└── .claude/                 # Claude Code permission settings
```

## Analysis and figures

The figures in `images/` are produced by the companion repository
[neural-scaling-lab](https://github.com/Devashish-Pisal/neural-scaling-lab). It exports the finished
training runs from Weights & Biases into CSV files (`data/database/*.csv`, committed there), fits
the scaling laws and renders every figure. Its Python environment is a virtualenv in
`neural-scaling-lab/.venv` with pandas, NumPy and SciPy. To change a figure, regenerate it there and
copy the PDF into `images/<analysis>/` under the same file name. Training ran on DFKI's Pegasus
SLURM cluster and is not part of either repository.

## Not in this repository

Back these up separately; they are not tracked:

- `context/` (gitignored): working notes from the thesis, including the design and configuration
  notes, the reading list, the Zotero organization and observations.
- The Zotero library that `references.bib` was exported from.
- `neural-scaling-lab/data/wandb_archive/`: the raw W&B exports, gitignored in that repository. The
  W&B project may not stay accessible after leaving DFKI.
- Claude Code's notes for this project, under `~/.claude/projects/`.
- VS Code user settings, if changed from the defaults.

`proofreading/` is gitignored as well, but `extract_prose.py` regenerates it at any time.
