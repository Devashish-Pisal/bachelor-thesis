# Investigating the Contribution of Foreground and Background to Neural Scaling in Vision Models

LaTeX source of my B.Sc. Computer Science thesis, written at the **German Research Center for
Artificial Intelligence (DFKI)** and submitted to **RPTU Kaiserslautern-Landau**.

| | |
|---|---|
| Author | Devashish Pisal |
| First examiner | Prof. Dr. Prof. h.c. Andreas Dengel |
| Second examiner | Tobias Nauen, M.Sc. |
| Department | Smart Data & Knowledge Services, DFKI Kaiserslautern |
| Field | Computer Vision · Vision Transformers · Neural Scaling Laws |

**[Read the current draft → `main.pdf`](main.pdf)** (work in progress, see [Status](#status))

---

## The question

Neural scaling laws treat a dataset as a homogeneous pile of images. It isn't one — every photo is a
foreground object sitting on a background, and vision models are known to lean on the background as a
shortcut rather than learning the object itself.

[ForAug](https://arxiv.org/abs/2503.09399) segments ImageNet-1k into foregrounds and inpainted
backgrounds offline and recombines them online during training, which makes the two halves separately
controllable. The ForAug paper contains no scaling-law analysis. This thesis supplies one, and asks
two questions:

1. How do the neural scaling laws of Vision Transformers trained with foreground-background
   recombination (**ForAug + 3-Augment**) differ from those trained with the standard baseline
   (**3-Augment**), under compute-aware training budgets?
2. How much of that scaling behaviour is attributable to **foreground** pool diversity versus
   **background** pool diversity?

## Experiment

| | |
|---|---|
| Models | 8 ViT variants, ViT-Ti/16 → ViT-L/32 (5.7M → 306.6M parameters) |
| Dataset sizes | 10 / 25 / 50 / 100 % of ImageNet-1k — 127k / 319k / 637k / 1.27M images |
| Compute budgets | 100 / 200 / 300-epoch baselines, scaled per subset as `S ∝ D^0.6` |
| Regimes | 3-Augment vs. ForAug + 3-Augment |
| Compute measured | 113 PFLOPs → 73.2 EFLOPs of training compute |
| FG × BG grid (Ch. 6) | 4 × 4 foreground/background pool sizes (10 / 25 / 50 / 100 %) for ViT-Ti/16, S/16, S/32, B/16, B/28 at the 300-epoch budget |
| Background ablation (Ch. 6) | ViT-S/16, B/16, L/16 with the full foreground pool and the background pool cut from 100 % to 0.0001 % (one image), under cosine and no original-image mixing |
| Training | DFKI Pegasus SLURM cluster, 4 GPUs per run, global batch 2048, seed 42, tracked in W&B |

Because computer vision makes many passes over a finite dataset, the NLP compute-optimal rules do not
transfer. Training length is instead scaled with dataset size as `S ∝ D^β`; β = 0.6 was selected over
0.8 and 1.0 by R² fit quality (§4.4).

## Findings so far

**ForAug's benefit is front-loaded, not compounding.** Fitting a saturating power law
`L(C) = L∞ + a(C/10¹⁸)^α` to the compute–loss Pareto frontier of each regime gives

```
without ForAug:   L(C) = 1.69 + 0.27 (C/10¹⁸)^-1.14
with    ForAug:   L(C) = 1.61 + 0.36 (C/10¹⁸)^-0.92
```

a lower fitted loss floor with ForAug, but a *shallower* exponent: the advantage is largest at low
compute and narrows as compute grows.

**The same pattern holds on the data axis.** ForAug flattens the dataset-size exponent for every
model at every budget — at the 300-epoch budget the mean α moves from −0.284 to −0.221 — and the gap
between the two fitted curves shrinks as the dataset grows. Averaged over models, the top-1 gain from
ForAug falls monotonically: **+16.9 pp at 10 % of the data → +3.9 pp at 100 %**. ForAug is positive in
31 of 32 model × dataset-size cells; the single exception is ViT-Ti/16 at the full dataset (−1.2 pp).

**It reproduces the published numbers.** At 100 % data and the 300-epoch budget, the measured top-1
gains are +2.4 / +3.3 / +5.7 pp for ViT-S/16, ViT-B/16 and ViT-L/16, against +2.3 / +3.5 / +4.5 pp
reported in the ForAug paper — agreement to within about one point.

**Foreground diversity drives accuracy; background diversity barely moves it.** On the 4 × 4 grid,
raising the foreground pool from 10 % to 100 % lifts mean top-1 accuracy by 22.9 pp, while varying the
background pool changes it by only 0.82 pp on average — a ratio of roughly 28:1 (25:1 for top-5, 34:1
for validation loss), and with no consistent direction: a larger background pool helps in 9 and hurts
in 11 of the 20 model × foreground-pool cases.

**The dataset-size scaling law is invariant to the background pool.** Refitting `L = aD^α` over the
foreground pool sizes at each background pool size moves α by at most 0.0096 within a model (all 20
fits have R² ≥ 0.97) — an order of magnitude below the shift ForAug itself induces (0.1044 for
ViT-Ti/16). The exponent change in Chapter 5 is therefore attributable to the recombination regime and
the foreground pool, not to background diversity.

**The original-image mixing schedule matters far more than the background pool.** Under cosine
mixing, cutting the background pool by six orders of magnitude — down to a single image — costs only
0.73 / 0.87 / 1.14 pp top-1 for ViT-S/16 / B/16 / L/16. With no mixing at all (OIMS = 0.0), accuracy at
the *full* background pool is already 12.2–13.2 pp lower, collapses below the 0.1 % pool, and peaks
early in training; cosine mixing keeps the best epoch at the end of the schedule even for the largest
model.

> Caveats: single seed throughout; `L∞` is an extrapolated fit parameter far outside the measured
> compute range, not an achievable-loss prediction; α on the compute axis is a Pareto-envelope
> exponent, not numerically comparable to Kaplan- or Zhai-style compute-optimal exponents; the
> background-invariance claim covers in-distribution validation metrics under cosine mixing only, not
> the robustness and bias metrics of the ForAug paper; and without mixing every 1 % background slice
> outperforms larger pools — a non-monotonicity left as an open question.

## Status

| Chapter | State |
|---|---|
| 1 Introduction · 2 Background · 3 Related Work · 4 Experiment Methodology | written |
| 5 Scaling Law Analysis — setup, results, discussion | written |
| 6 Foreground-Background Contribution Analysis — setup, results, discussion | written |
| 7 Conclusion · Abstract · Zusammenfassung | in progress |

## Layout

```text
bachelor-thesis/
├── main.tex                 # preamble and \include order
├── main.pdf                 # compiled thesis (committed)
├── references.bib           # BibTeX bibliography
├── extract_prose.py         # abstract + chapters -> PDF-faithful plain text, see Editor setup
├── prose_generation.txt     # the export commands and what the export resolves
├── frontmatter/             # title page, authorship statement, abstract, acronyms
├── chapters/                # the seven chapters
├── backmatter/appendix.tex  # code listing and extra plots
└── images/                  # figures, grouped by analysis
```

## Building

### Requirements

- A LaTeX distribution: **TeX Live** on Linux/macOS (`sudo apt install texlive-full` — 10–15 GB, but
  saves a lot of missing-package errors) or **MiKTeX** on Windows
- `latexmk`, `bibtex`, `makeglossaries`
- On Windows, MiKTeX needs [Strawberry Perl](https://strawberryperl.com/) for `latexmk`

### Normal build

```bash
latexmk -pdf main.tex
```

This runs pdflatex and BibTeX as many times as needed. It is all you need day to day.

The `-pdf` flag is not optional. Some systems ship a global `latexmkrc` (for example `/etc/LatexMk`)
that sets `$pdf_mode = 4`, which makes a bare `latexmk main.tex` compile with **lualatex** instead.
This thesis is typeset with pdflatex: the committed `main.pdf` is a pdfTeX build, and a LuaTeX build
of the same sources reflows hyphenation and line breaks throughout the document. To check which
engine produced a PDF:

```bash
pdfinfo main.pdf | grep Producer
```

### Building from scratch

**`latexmk` does not run `makeglossaries`.** There is no `.latexmkrc` in this repository teaching it
the `glossaries-extra` dependency, so it will not regenerate `main.acr`. That file is only produced
once, and a deep clean deletes it — after which the *List of Acronyms* page renders a
"This document is incomplete" placeholder instead of the table. After `latexmk -C`, use:

```bash
latexmk -pdf main.tex     # writes main.acn
makeglossaries main       # main.acn -> main.acr
latexmk -pdf main.tex     # settles cross-references; acronym list now populated
```

### Commands

| Command | Description |
|---|---|
| `latexmk -pdf main.tex` | Normal build: pdflatex + BibTeX, repeated until references resolve |
| `latexmk -c main.tex` | Remove auxiliary files, keep the PDF |
| `latexmk -C main.tex` | Remove everything including the PDF (then see the sequence above) |
| `makeglossaries main` | Rebuild the acronym list from `main.acn` |
| `bibtex main` | Rebuild the bibliography from `references.bib` |
| `pdflatex main.tex` | A single pass; rarely needed directly |

Generated auxiliary files are gitignored; `main.pdf` is committed and should be rebuilt alongside any
change to the sources.

### Editor setup

Visual Studio Code with the **LaTeX Workshop** (James Yu) and **LTeX+** extensions. The LTeX
dictionary, disabled rules and false positives are committed under `.vscode/`, so domain vocabulary
(ViT variants, ForAug, CutMix, …) is shared rather than re-flagged on every machine.

For a proofreading pass, export the abstract and chapters to plain text with `extract_prose.py`. It resolves what
pandoc alone cannot — natbib citations from `main.bbl`, `\Cref` numbers from the `.aux` files, `\gls`
acronyms from `frontmatter/acronyms.tex` — so the output reads exactly as the compiled PDF does: every
paragraph on a single line, figure and table captions included as their own paragraphs, and no table
cells, figure text or equations mixed in. It needs pandoc and a completed build
(`latexmk -pdf main.tex`); the `.tex` sources are never modified.

```bash
python3 extract_prose.py                 # proofreading/abstract.txt + proofreading/<chapter>.txt
python3 extract_prose.py --plan 2000     # also one file per \section -> proofreading/sections/,
                                         # grouped into <=2000-word batches for proofreading in pieces
python3 extract_prose.py --no-captions   # body text only, without the figure/table captions
python3 extract_prose.py --help
```

On Windows use `python` instead of `python3`. `abstract.txt` holds both the Abstract and the
Zusammenfassung; the per-section files split them apart. `--by-section` writes the per-section files
without the batch listing. `proofreading/` is gitignored; `prose_generation.txt` documents the same
commands.

## Related repository

The analysis half of this project lives in
**[neural-scaling-lab](https://github.com/Devashish-Pisal/neural-scaling-lab)**: it pulls the finished
training runs from Weights & Biases into CSVs, fits the scaling laws, and renders every figure used
here. Training itself ran on the SLURM cluster and is not part of either repository. Figures are
generated there and copied into `images/`.

## License

Creative Commons Attribution 4.0 International (CC BY 4.0). See [LICENSE](LICENSE).
