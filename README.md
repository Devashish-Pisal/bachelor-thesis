# Investigating the Contribution of Foreground and Background to Neural Scaling in Vision Models

My B.Sc. Computer Science thesis, carried out at the **German Research Center for Artificial
Intelligence (DFKI)** in Kaiserslautern and submitted to **RPTU Kaiserslautern-Landau** in September
2026. This repository contains the LaTeX source and the compiled thesis.

| | |
|---|---|
| Author | Devashish Pisal |
| First examiner | Prof. Dr. Prof. h.c. Andreas Dengel |
| Second examiner | Tobias Nauen, M.Sc. |
| Department | Smart Data & Knowledge Services, DFKI Kaiserslautern |
| Field | Computer Vision · Vision Transformers · Neural Scaling Laws |
| Status | Submitted, September 2026 |

**Thesis: [`main.pdf`](main.pdf)**

## Abstract

Most vision scaling studies treat the dataset as a homogeneous entity, and they do not vary the
composition of the dataset. We do the first scaling law analysis of *ForAug* augmentation, which
alters the composition of the dataset, and in addition to that we also investigate the contribution
of foregrounds and backgrounds to neural scaling. Our analysis spans across 8 ViT variants, 4
ImageNet-1k subsets, 3 baseline training budgets, and 2 augmentation regimes. We find that *ForAug*
flattens the scaling exponent |α| and lowers the prefactor a for every model at every baseline
budget. At the 300 epoch baseline training budget, *ForAug* reduces the mean |α| from 0.284 to
0.221. *ForAug* gives the largest gains under data-scarce conditions, and its advantage shrinks as
data grows. On the Pareto frontier, *ForAug* lowers the asymptote L∞ from 1.69 to 1.61, and it also
extends the frontier from 3.83 to 5.75 EFLOPs by improving the ViT-S/16 model further with an
increase in compute. Additionally, we find that with *ForAug* under cosine annealing, foreground
pool diversity is more important than background pool diversity. Quantitatively, increasing
foreground pool size from 10% to 100% raises the average top-1 accuracy by 22.9 pp, while varying
background pool size from 10% to 100% moves the top-1 accuracy on average by only 0.82 pp in no
consistent direction, and the shift in α induced by *ForAug* is invariant to background pool size
when using the cosine original image mixing schedule. After training models on extremely small
background pools (e.g., 1 background sample) with two different original image mixing schedules, we
conclude that the mixing schedule is more important than background pool size.

## Motivation

Vision models are known to lean on the background of an image as a shortcut instead of learning the
object itself. [ForAug](https://arxiv.org/abs/2503.09399) addresses this by segmenting ImageNet-1k
into foregrounds and inpainted backgrounds once, and recombining them on the fly during training.
That makes the two parts of an image separately controllable, which is what this thesis uses to
study scaling. It asks two questions:

1. How do the neural scaling laws of Vision Transformers trained with foreground-background
   recombination (ForAug + 3-Augment) differ from those trained with the standard baseline
   (3-Augment) augmentation under compute-aware training budgets?
2. To what extent can the neural scaling behavior of Vision Transformers trained with ForAug be
   attributed to foreground pool diversity versus background pool diversity?

## Experiment

| | |
|---|---|
| Models | 8 Vision Transformers: ViT-Ti/16, S/16, S/32, B/16, B/28, B/32, L/16, L/32 (5.7M to 306.6M parameters) |
| Data | 10 / 25 / 50 / 100 % of ImageNet-1k (127k to 1.27M images) |
| Training budgets | 100 / 200 / 300-epoch baselines; training steps scale with dataset size as S ∝ D^0.6 |
| Regimes | 3-Augment vs. ForAug + 3-Augment |
| Compute range | 113.04 PFLOPs to 73.15 EFLOPs |
| Foreground × background grid | 4 × 4 pool sizes for five models at the 300-epoch budget |
| Background ablation | ViT-S/16, B/16, L/16 with the background pool cut from 100 % down to a single image, under two original-image mixing schedules |
| Infrastructure | 252 analyzed training runs on DFKI's Pegasus SLURM cluster, 4 GPUs per run, batch size 2048, seed 42, tracked in Weights & Biases |

## Key results

**ForAug helps most when data is scarce.** At the 300-epoch budget, the top-1 accuracy gain from
ForAug, averaged over models, is +16.9, +10.6, +7.4 and +3.9 pp at 10, 25, 50 and 100 % of the
data. The gain is positive in 31 of 32 model × dataset-size cases; the exception is ViT-Ti/16 on the
full dataset (−1.2 pp).

**The scaling exponent flattens.** ForAug lowers the dataset-size scaling exponent |α| and the
prefactor a for every model at every budget: an initial benefit without subsequent compounding,
which shrinks as data grows.

**The compute frontier moves.** Saturating power laws fitted to the compute–loss Pareto frontier
give a lower asymptote with ForAug, and ForAug extends the frontier from 3.83 to 5.75 EFLOPs:

```text
3-Augment:          L(C) = 1.69 + 0.27 (C/10^18)^-1.14
ForAug + 3-Augment: L(C) = 1.61 + 0.36 (C/10^18)^-0.92
```

![Validation loss against training compute for every run, without and with ForAug. Marker color denotes the model and marker size the dataset size; the dashed curve is the saturating power law fitted to the Pareto frontier, dotted beyond the last frontier point.](docs/compute-envelope.png)

**ForAug lets larger models train on smaller datasets, to some extent.** At a fixed dataset size,
loss does not fall monotonically with model size; the curves are mostly U-shaped or rising, so no
power law is fitted on this axis. With ForAug, the loss-minimizing model either stays the same or
moves to a larger model, never to a smaller one: at the 300-epoch budget it is ViT-B/16, S/16, S/16
and S/16 at 10, 25, 50 and 100 % of the data, against ViT-B/16, Ti/16, Ti/16 and S/16 without
ForAug.

![Minimum validation loss against parameter count for the patch-16 models at the 300-epoch budget, one panel per dataset size; rings mark the loss-minimizing model of each regime.](docs/model-scaling-300.png)

**Foreground diversity matters, background diversity barely does.** Growing the foreground pool
from 10 % to 100 % raises mean top-1 accuracy by 22.9 pp, while varying the background pool moves it
by 0.82 pp on average; enlarging the background pool from 10 % to 100 % raises accuracy in 9 and
lowers it in 11 of 20 cases. Under cosine mixing, the dataset-size
scaling exponent is invariant to the background pool size.

![Top-1 accuracy of five ViTs trained on 4 × 4 foreground and background pool sizes: accuracy rises with the foreground pool (rows) and barely changes with the background pool (columns).](docs/fg-bg-heatmaps.png)

**The mixing schedule matters more than the background pool.** With cosine mixing of original
images, shrinking the background pool by six orders of magnitude, to a single image, lowers top-1
accuracy by only 0.73, 0.87 and 1.14 pp for ViT-S/16, B/16 and L/16. Without mixing, accuracy is
12.2 to 13.2 pp lower even with the full background pool, and collapses below a 0.1 % pool.

**The results agree with the ForAug paper.** At 100 % data and the 300-epoch budget, the measured
top-1 gains of +2.4, +3.3 and +5.7 pp for ViT-S/16, B/16 and L/16 match the published +2.3, +3.5
and +4.5 pp to within 1.2 points.

Scope: every configuration was trained once (seed 42), so run-to-run variance is not reported. The
background-invariance result covers the recorded validation metrics under cosine mixing; it makes no
claim about the robustness and bias measures studied in the ForAug paper, and the fitted laws are
not extrapolated to larger datasets such as ImageNet-21k or JFT.

## The work behind it

- A compute-aware training schedule for scaling studies on subsets of one dataset: training steps
  grow with dataset size as S ∝ D^β, with β = 0.6 chosen over 0.8 and 1.0 by fit quality.
- 252 analyzed training runs of eight ViT variants on a SLURM cluster, tracked in Weights & Biases.
- An analysis pipeline that exports the runs to CSV, fits the scaling laws and renders every figure,
  in the companion repository
  [neural-scaling-lab](https://github.com/Devashish-Pisal/neural-scaling-lab).
- The thesis itself, typeset in LaTeX with a reproducible build. [SETUP.md](SETUP.md) describes the
  toolchain, how to rebuild the PDF, and the writing environment.

## Citation

```bibtex
@mastersthesis{pisal2026foregroundbackground,
  author = {Devashish Pisal},
  title  = {Investigating the Contribution of Foreground and Background to Neural Scaling in Vision Models},
  type   = {Bachelor's thesis},
  school = {RPTU Kaiserslautern-Landau},
  year   = {2026},
  month  = sep,
  note   = {Carried out at the German Research Center for Artificial Intelligence (DFKI)}
}
```

## License

Creative Commons Attribution 4.0 International (CC BY 4.0). See [LICENSE](LICENSE).
