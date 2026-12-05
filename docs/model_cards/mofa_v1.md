# Model card — MOFA+ multi-omics v1

## Intended use

Unsupervised exploration of shared structure across RNA, DNA methylation,
copy-number and mutation views in matched TCGA-LUAD patients. Factors are latent
axes of covariation, not biological pathways or causal mechanisms.

## Inputs

| View | Features | Source |
|---|---:|---|
| RNA | 2,000 VST genes | TCGA-LUAD STAR counts |
| Methylation | 8,000 variable probes | TCGA 450K beta values |
| CNV | 5,000 variable genes | ASCAT3 gene-level copy number |
| Mutation | 400 genes | Masked somatic mutation, non-synonymous |

Matched patients: **471** after RNA/QC matching.

## Model

- MOFA+ with four views and eight factors.
- Gaussian likelihoods for RNA/methylation/CNV; Bernoulli for mutation.
- Spike-and-slab weights, ARD weights.
- 500 iterations, seed 42.
- Features z-scored where continuous; mutation binary.

## Outputs

- Mean variance explained across views: **29.8%**.
- Per-view R²: CNV 56.4%, methylation 43.1%, RNA 16.6%, mutation 3.0%.
- Four clinical associations at FDR < 0.05, dominated by sex and age.
- Factor 1 stage association: FDR 0.087 (not significant).

## Limitations

- CNV dominates the variance; factors are not transcriptomic mechanisms.
- Methylation probe selection uses a 40-patient pilot.
- Clinical associations are exploratory and not causal.
- No external multi-omics validation cohort.
- Research use only.
