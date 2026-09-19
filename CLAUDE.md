# CLAUDE.md

Guidance for Claude Code (claude.ai/code) when working in this repository.

## What this repository is

The **LaTeX source of a B.Sc. Computer Science bachelor thesis** at RPTU Kaiserslautern-Landau,
carried out at DFKI Kaiserslautern:

> **Investigating the Contribution of Foreground and Background to Neural Scaling in Vision Models**
> Author: Devashish Pisal · Examiners: Prof. Dr. Prof. h.c. Andreas Dengel, Tobias Nauen, M.Sc.

This repo holds **prose, tables, bibliography and already-rendered figures only**. No analysis code
runs here. Its sibling repo `../neural-scaling-lab` (the "analysis half") pulls finished training
runs from Weights & Biases into CSVs and renders every figure; training itself ran on DFKI's Pegasus
SLURM cluster. When a number or a figure needs to change, it changes *there* first.

The compiled `main.pdf` **is tracked in git** — a rebuild dirties the working tree, so expect it in
`git status` and commit it together with the source change that caused it.

## Building

```bash
latexmk -pdf main.tex     # normal incremental build: pdflatex → bibtex → repeat
latexmk -c main.tex       # drop aux files, keep the PDF
latexmk -C main.tex       # drop everything including the PDF
```

`latexmk` / `pdflatex` / `bibtex` / `makeglossaries` / `pandoc` are all installed. Bibliography is
**BibTeX + natbib** (`plainnat`), not biblatex.

**Always pass `-pdf`.** `/etc/LatexMk` on this machine sets `$pdf_mode = 4`, so a bare
`latexmk main.tex` compiles with **lualatex**, not pdflatex — and there is no repo-local or
user-local rc file overriding it. The tracked `main.pdf` is a pdfTeX build; a LuaTeX build of the
same sources silently reflows hyphenation and line breaks across the whole thesis (about a dozen
body pages recompose, and `“ ”`, `′` and `✓` come out differently). It looks fine at a glance and
produces a huge, meaningless `main.pdf` diff. Check the engine after any build:

```bash
pdfinfo main.pdf | grep Producer    # must say pdfTeX, not LuaTeX
```

**`latexmk` does not run `makeglossaries`.** There is no `.latexmkrc` teaching it the
`glossaries-extra` dependency, so it never regenerates `main.acr` from `main.acn`. Day to day this
does not matter — `main.acr` already exists and `\gls{}` in the body works without it — but after
`latexmk -C`, or any clean that removes `main.acr`, the List of Acronyms page renders the
"This document is incomplete" placeholder instead of the table. A from-scratch build is therefore:

```bash
latexmk -C main.tex && rm -f main.acn main.acr main.alg main.glg main.glo main.gls main.ist
latexmk -pdf main.tex     # writes main.acn
makeglossaries main       # main.acn → main.acr
latexmk -pdf main.tex     # settles; List of Acronyms now populated
```

**Build state (2026-09-19):** `latexmk -pdf main.tex` stabilises and exits 0 — no LaTeX errors, no
undefined references, no multiply-defined labels, 65 pages. The three Chapter 6 result figures
(`fig:fg-bg-heatmaps-baseline-300`, `fig:bg-invariant-fg-scaling-baseline-300`,
`fig:extreme-bg-threshold`) now carry real captions and are cited from the body.

One preamble constraint worth knowing: `cleveref` is loaded *before* `listings`, so `\Cref` does not
work for `lstlisting` labels (it renders `??`). The appendix listing is therefore referenced as
`Appendix \ref{lst:subset-selection}`, which resolves correctly to "Appendix A.1". Leave it that way
unless you deliberately reorder the preamble.

To test-compile without dirtying the tracked `main.pdf`, **copy the tree and build in the copy**:

```bash
tar -c --exclude=.git . | tar -x -C <scratch> && cd <scratch> && latexmk -pdf -g main.tex
```

`-outdir=<scratch>` does *not* work here. `\include` first fails outright, because the aux
subdirectories do not exist under the output dir; and after
`mkdir -p <scratch>/{frontmatter,chapters,backmatter}` the run still reads the repo's own
`chapters/*.aux`, `frontmatter/*.aux` and `backmatter/*.aux` (they resolve on the input path before
the output dir), so the table of contents never converges — latexmk reports "Nothing to do" over
page numbers that are off by one. A copy has neither problem: its output matches an in-place build
exactly.

## Layout

```
main.tex                 # preamble + \include order; edit this to add/remove a chapter
references.bib           # BibTeX, Zotero-exported keys
frontmatter/
  variables.tex          # \title, \author, examiners, thesis type — single source for the title page
  acronyms.tex           # \newacronym definitions (long-short style)
  title_page.tex  authorship_statement.tex  abstract.tex   # abstract + Zusammenfassung: both TODO
chapters/                # see include order below
backmatter/appendix.tex  # Appendix A "Code" (lstlisting), Appendix B "Extra Plots"
images/                  # figures, copied in from ../neural-scaling-lab/outputs/pdfs/
  scaling_law_analysis/  fg_bg_contribution/
proofreading/            # gitignored; pandoc plain-text export of the chapters
context/                 # gitignored; the author's working notes — see below
```

`main.tex` includes, in order: `introduction`, `background`, `related_work`, `experiment_methodology`,
`scaling_law_analysis`, `fg-bg_contribution_analysis`, `conclusion`, then `backmatter/appendix`.

`chapters/result.tex` and `chapters/discussion.tex` are **orphans** — tracked, `TODO`-only, and not
included by `main.tex` (leftovers from an older chapter split, where Results/Discussion were
top-level). Results and Discussion now live as `\section`s inside the two analysis chapters. Don't
wire the orphans back in; ask before deleting them. Stale `.aux` files for chapters no longer
included (`chapters/experiment.aux`, `result.aux`, `discussion.aux`) also linger in the working
tree; they are gitignored and harmless.

## Writing status (2026-09-16)

| Part | State |
|---|---|
| Ch. 1 Introduction, 2 Background, 3 Related Work, 4 Experiment Methodology | essentially final |
| Ch. 5 Scaling Law Analysis — setup + all four Results subsections | written |
| Ch. 5 Discussion | `TODO` |
| Ch. 6 FG-BG Contribution Analysis — Experimental Setup | written |
| Ch. 6 Results (3 subsections, figures placed, captions `\textbf{TODO.}`) + Discussion | `TODO` |
| Ch. 7 Conclusion, Abstract, Zusammenfassung | `TODO` |

## The experiment, as the thesis fixes it

Two augmentation regimes are compared across three scaling axes. The intervention is **ForAug**
(Nauen et al., <https://arxiv.org/abs/2503.09399>), which segments each ImageNet-1k image into a
foreground and an inpainted background offline and recombines them online during training.

- **Models (8):** ViT-Ti/16, S/16, S/32, B/16, B/28, B/32, L/16, L/32 (5.7M → 306.6M params).
- **Dataset sizes (4):** 10/25/50/100% of ImageNet-1k = 127k / 319k / 637k / 1.27M images
  (1,274,557 after ForAug segmentation; val set 49,751). Subsets are nested prefixes (range `0-x`)
  and deterministic.
- **Baseline budgets (3):** 100 / 200 / 300 epochs = 62k / 124k / 186k steps. **ViT-L/16 and
  ViT-L/32 exist only at the 300-epoch budget** — every table and caption touching them must say so.
- **Compute-aware schedule:** steps scale as `S ∝ D^β` with **β = 0.6**, chosen over 0.8 and 1.0 by
  R² fit quality (§4.4). Epoch grid: 100%→100/200/300, 50%→132/264/396, 25%→174/348/522,
  10%→251/502/754.
- **Fixed for every run:** batch 2048, 224×224, seed 42, fusedLAMB @ lr 3e-3, wd 0.02, cosine LR
  with 5 linear warmup epochs from 1e-6, label smoothing 0.1, drop path 0.05, grad clip 1.0,
  3-Augment + CutMix downstream in *both* regimes; ForAug background strategy `all`,
  `t_prune = 0.8`, mask smoothing σ = 4.0.
- **Ch. 6 grids:** FG×BG 4×4 diversity grid only for Ti/16, S/16, S/32, B/16, B/28 at the 300-epoch
  budget; extreme background ablation only for S/16, B/16, L/16, FG fixed at 100%, BG down to
  0.0001% (1 image), under OIMS `cos` and `0.0`, with deliberately uneven coverage (see
  `tab:exp-matrix-extreme-bg-size-ablation`).
- The `ViT-B` extreme-BG rows at `fg_range = 0-10` are **discarded** — never cite them.

An earlier draft described a *six*-architecture experiment; the text has since been updated to eight
(`\Cref{tab:scaling-law-experimental-matrix}`, "64 model-dataset-augmentation combinations"). Keep it
consistent at eight.

## Terminology — read before writing any sentence, caption or label

These are shared verbatim with `../neural-scaling-lab/CLAUDE.md`; keep the two in step.

- **Regimes** are **"3-Augment"** vs. **"ForAug + 3-Augment"** (shorthand: "without ForAug" /
  "with ForAug"). ForAug is an *augmentation applied to ImageNet-1k*, never a separate "ForNet
  dataset" — the images are the same in both regimes, only the pipeline differs. Legacy `fornet` /
  `imagenet` phrasing survives in a few places (e.g. the subscripts in `\Cref{eq:delta-gain-def}`);
  treat it as debt to clean up on the author's say-so, not a convention to copy.
- **OIMS** (`\gls{oims}`, Original Images Mixing Schedule): `1.0` = pure ImageNet, ForAug never
  applied (the without-ForAug baselines); `cos` = cosine-annealed mixing (all with-ForAug runs
  except the ablation); `0.0` = no original images ever, used **only** for the extreme-background
  ablation — its absolute accuracies are not comparable to `cos` or `1.0`.
- **Dataset size** in prose, captions and labels is a **percentage (10/25/50/100%) or a rounded
  count (127k/319k/637k/1.27M)** — never a bare "fraction" like 0.25. (`train_dataset_fraction` is a
  CSV column name and stays as-is.)
- **Never write "tier" or "group"** for a subset of models or runs. Say what it is: "the five models
  with the full FG×BG grid", "the two ViT-L variants, which only have the 300-epoch budget".
- Never mix results across regimes without saying so, and never extrapolate past the documented runs.
- Write *ForAug* as `\emph{ForAug}` in body text and captions (the running convention), and use
  `\gls{}` / `\glspl{}` for every acronym defined in `frontmatter/acronyms.tex` — `\gls{vit}`,
  `\glspl{flop}`, `\gls{oims}`, `\gls{bgs}`, `\gls{cv}`, `\gls{nlp}`.

## LaTeX conventions in force

- **Labels are kebab-case with a type prefix:** `chap:`, `sec:`, `subsec:`, `fig:`, `tab:`, `eq:`,
  `lst:` — e.g. `fig:compute-envelope`, `subsec:scaling-law-results-model-size-scaling`. The caption
  files in `../neural-scaling-lab/docs/` use snake_case labels (`fig:compute_envelope`); **convert to
  kebab-case when pasting**.
- **Cross-reference with `\Cref{}`** everywhere, including mid-sentence, and group multiple targets
  in one call: `\Cref{fig:a,fig:b}`. Plain `\ref{}` survives only where `\Cref` can't do the job —
  the equation range `(\ref{eq:vit1})--(\ref{eq:vit8})` in §2.2 and the appendix listing reference.
  Prefer `\Cref` (~80 uses).
- **Captions** start with a bold one-line claim, then explanation:
  `\caption{\textbf{Model size scaling analysis at 300 epoch baseline training budget.} In each
  subplot ...}`. The bold lead is thesis-only — the generated captions in
  `../neural-scaling-lab/docs/figure_captions.txt` don't have it, so rewrite when importing. Keep
  **numbers out of captions**; they move when runs land. Put them in the body text.
- **Figures:** `\begin{figure}[htpb]`, `\centering`, `\includegraphics[width=0.8\linewidth]{...}`,
  caption, label. Paths are repo-relative (`images/scaling_law_analysis/foo.pdf`). Overflow plots go
  to `backmatter/appendix.tex` under "Extra Plots" and are cross-referenced from the chapter as
  "(see \Cref{...})".
- **Tables:** `booktabs` (`\toprule`/`\midrule`/`\cmidrule(lr){..}`/`\bottomrule`), bold header cells,
  `siunitx` `S[table-format=...]` columns for numerics, `\setlength{\tabcolsep}{..}` for width
  tuning, `table*` for wide ones, `\makecell[l]{}` for multi-line cells. Never vertical rules except
  where already used deliberately (`tab:compute-aware-training`).
- **Equations** are numbered, labelled, and referred to as `\Cref{eq:...}`; scaling laws are quoted
  in the form `L(C) = L_∞ + a(C/10^{18})^{α}` and `L = aD^{α}`.
- **Citations** are natbib: `\citet{key}` when the authors are the sentence subject, `\citep{key}`
  otherwise. Keys are Zotero-style (`nauenForAugRecombiningForegrounds2025b`,
  `zhaiScalingVisionTransformers2022a`). Add new entries to `references.bib` in the existing minimal
  field style (title/author/eprint/url/year), keeping the file alphabetical by key.
- `parskip` is loaded: paragraphs are separated by blank lines with no indent. Never fake spacing
  with `\\` or `\vspace` in body text.
- Superseded content is parked in `\begin{comment}...\end{comment}` rather than deleted — respect
  existing comment blocks instead of clearing them out.
- Filenames with the typo "comparision" (`images/steps-scaling-exponent-comparision.pdf`) and the
  label `fig:model-scaling-comparision-baseline-300` are load-bearing; don't rename them casually.

## Prose style

The chapters are written in first-person plural ("we train", "we observe"), present tense, US
spelling, and a plain declarative register with occasional rough edges. **Match that voice.** This is
an examined thesis that must read as the author's own work, so when asked for writing help: preserve
their phrasing and sentence rhythm, fix what's actually wrong (grammar, agreement, a genuinely
unclear clause), and don't rewrite correct prose into smoother, more uniform, obviously-generated
text. Never introduce claims, numbers or hedges the author didn't make.

Grammar/style checking is LTeX+ in VS Code. Domain vocabulary that LTeX flags goes into
`.vscode/ltex.dictionary.en-US.txt` (52 entries: ViT variants, ForAug, ForNet, CutMix, ...), with
`ltex.hiddenFalsePositives.en-US.txt` and `ltex.disabledRules.en-US.txt` alongside. These are tracked
— add to them rather than silencing warnings inline.

For a proofreading pass, export the chapters to plain text (`prose_generation.txt` has the snippet):

```bash
mkdir -p proofreading
for file in chapters/*.tex; do
    pandoc "$file" -f latex -t plain -o "proofreading/$(basename "$file" .tex).txt"
done
```

## Where numbers come from

Every result in the thesis must trace to the analysis repo's CSVs
(`../neural-scaling-lab/data/database/*.csv`; snapshots live in `context/code_and_data/`).

- `context/08_OBSERVATIONS.txt` holds previously fitted laws and W&B observations — **prior notes,
  not ground truth**. Re-derive before quoting.
- Figure and table caption text is drafted in `../neural-scaling-lab/docs/figure_captions.txt` and
  `table_captions.txt`, one block per output naming the producing function. `Note:` paragraphs there
  are working notes and are never pasted into the thesis.
- Known-unreliable CSV columns: `gpu_partition`, `total_runtime` (includes GPU idle). Compute is
  `total_flops = 3 × flops_per_image × train_dataset_size × total_epochs`.
- A new or regenerated figure is produced in the analysis repo, then the PDF is copied into
  `images/<analysis>/` under the same basename.

## `context/` (gitignored, local only)

The author's working notes; `01`–`08` cover project overview, experimental design, training config,
per-column CSV documentation, reading list, Zotero conventions, incentives, and prior observations.
`context/code_and_data/` is a snapshot of the analysis repo's key scripts, both run CSVs, and its
`CLAUDE.md`. Treat all of it as **secondary** to the thesis text and the CSVs. `02_EXPERIMENTAL_DESIGN.txt`
says it outright: the thesis file is ground truth for experimental design. `07_INTERESTS.txt` is
social context about supervisor expectations, not a technical source — relevant only if asked about
framing or emphasis, never for figure content or numeric claims.

## Git

Single `main` branch, remote `origin` → `github.com/Devashish-Pisal/bachelor-thesis`. Commit subjects
are one line, lowercase, describing the writing step: `complete dataset size scaling result section`,
`add captions for figures`, `fix table and figure captions`. Gitignored: LaTeX aux output,
`context/`, `proofreading/`, `.idea/`, `*.Identifier` (WSL Zone.Identifier droppings). Commit or push
only when asked.

## Don't

- Don't invent, round differently, or "improve" any reported number, exponent, or R² — they come from
  fitted data.
- Don't put numbers in `\caption{}`.
- Don't add packages to `main.tex`'s preamble without need; it is tuned (KOMA `scrbook`, `mathdesign`
  Charter, custom `acronymtable` glossary style, figure/table caption format fixes, `microtype`).
- Don't rename existing labels or image files — cross-references and the appendix depend on them.
- Don't fill a `TODO` section with speculative results; those sections wait on the author's analysis.
