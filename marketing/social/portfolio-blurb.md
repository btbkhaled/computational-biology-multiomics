# Portfolio blurbs

## 25 words

A reproducible LUAD multi-omics platform: bulk RNA-seq, single-cell, MOFA+
integration and DepMap evidence, with an independently validated frozen signature.

## 50 words

An end-to-end computational-biology platform for lung adenocarcinoma. It combines
TCGA-LUAD differential expression, a frozen 200-gene signature, GSE10072 validation,
GSE72094 survival, 26k single cells, MOFA+ multi-omics and DepMap dependency
evidence in a Next.js dashboard.

## 100 words

Multi-Omics Intelligence is a reproducible LUAD platform built from public data. It
runs DESeq2 on 557 TCGA samples, freezes a 200-gene tumour–normal signature, and
validates it in GSE10072 (AUC 0.999, 0.994–1.000). An exploratory GSE72094 Cox model
gives C-index 0.699 after adjustment for age, sex and stage. Single-cell analysis of
26,087 cells localises the signal, MOFA+ integrates 471 matched patients across four
omics views, and DepMap 24Q4 tests dependency evidence. The negative DepMap result is
reported explicitly. Research use only.

## 250 words

**Multi-Omics Intelligence — from tumours to mechanisms.**

This project asks a focused question in lung adenocarcinoma: which transcriptomic
programmes distinguish tumour from adjacent normal lung, are they reproducible,
where are they expressed, and do their candidate genes matter in LUAD cancer cell
lines?

The discovery cohort is TCGA-LUAD (585 cases; 576 selected RNA samples). DESeq2 on
557 samples tests 23,663 genes and identifies 17,806 at FDR < 0.05. A 200-gene
protein-coding signature is frozen before validation. In GSE10072 (107 samples; 58
tumour / 49 normal), the signature achieves AUC 0.999 (95% CI 0.994–1.000), with
67/100 up and 68/100 down genes recoverable on the older GPL96 platform. In GSE72094,
a continuous signature score is associated with overall survival after adjustment
for age, sex and stage (C-index 0.699; HR 1.46; p = 0.001; 393 patients, 113 events),
but this remains exploratory.

The single-cell layer uses a pre-specified 26,087-cell subset from GSE131907,
Harmony integration and published cell-type labels. The signature is highest in
tumour epithelium but appears across immune, stromal and endothelial compartments.
MOFA+ integrates 471 matched patients across RNA, methylation, CNV and mutation;
eight factors explain a mean 29.8% of variance per view, with CNV dominating and
sex/age the strongest clinical associations.

DepMap 24Q4 tests 186 signature genes in 51 LUAD lines with matched CRISPR and
expression. No individual expression–dependency association survives FDR; the
strongest mean dependency (HOXC10) is reported as exploratory. That negative result
is part of the product.

The dashboard is Next.js/TypeScript with static JSON artifacts. The analysis pipeline
is Python/R with pinned releases, manifests, tests and CI. Research use only.
