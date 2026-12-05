# Computational Biology & Multi-Omics Intelligence — Scientific Report v1

**Project:** Signature Project 02  
**Case study:** lung adenocarcinoma (LUAD)  
**Date:** 5 December 2026  
**Status:** research use only — not a diagnostic, prognostic or clinical decision tool

---

## Abstract

This project asks whether a tumour–normal transcriptomic signature in lung
adenocarcinoma is reproducible in an independent cohort, which biological programs
it represents, where it is expressed in the tumour ecosystem, and whether its
candidate genes show dependency evidence in LUAD cancer cell lines. The discovery
cohort is TCGA-LUAD (585 cases; 576 selected RNA-seq samples after one-sample-per-
patient selection). DESeq2 tested 23,663 genes and identified 17,806 genes at
FDR < 0.05; 4,284 were up and 2,246 down at |log2FC| ≥ 1. A 200-gene signature was
frozen before validation. In GSE10072 (107 samples; 58 tumour / 49 normal), the
signature achieved AUC **0.999** (95% CI 0.994–1.000), with 67/100 up and 68/100
down genes recoverable on GPL96. In GSE72094, a continuous signature score was
associated with overall survival after adjustment for age, sex and stage
(C-index **0.699**, HR **1.46**, p = 0.001, 393 patients / 113 events). Single-cell
analysis of 26,087 cells localised the score across epithelial, immune, stromal and
endothelial compartments. MOFA+ integration of 471 matched patients produced eight
latent factors; sex and age were the strongest clinical associations. DepMap 24Q4
analysis found no individual expression–dependency association surviving FDR, which
is reported as a negative result rather than tuned away.

---

## 1. Scientific question

> In LUAD, which transcriptomic programs distinguish tumour from adjacent normal
> lung, are they reproducible in an independent cohort, which cell types express
> them, and do their candidate genes show selective dependencies in LUAD cancer
> cell lines?

The project is deliberately narrower than a pan-cancer analysis. It asks one
question and reports the evidence chain, including the weak links.

---

## 2. Data

### 2.1 Discovery — TCGA-LUAD

Open-tier GDC data accessed 5 December 2026:

| Data type | Value |
|---|---:|
| Cases | 585 |
| RNA-seq gene-expression files | 601 |
| Primary tumour / solid normal / recurrent | 540 / 59 / 2 |
| Patients with selected RNA sample | 518 |
| Paired tumour/normal patients | 58 |
| Selected analysis samples (one per patient) | 576 (517 tumour / 59 normal) |
| Genes in count matrix | 60,660 |
| Methylation files | 710 |
| Masked somatic mutation files | 618 |
| Gene-level CNV files (ASCAT3) | 503 |
| Selected open data size | 12.46 GB |

The primary differential-expression model retained **557 samples** (498 tumour /
59 normal) after excluding samples with missing sex or age. The audit found 491
patients with RNA, methylation, mutation and CNV before QC; the final MOFA+ set
retained **471** after RNA/QC matching.

### 2.2 Independent validation — GEO

| Cohort | Role | Samples | Platform |
|---|---|---:|---|
| GSE10072 | Tumour/normal validation | 107 (58 tumour / 49 normal; 33 paired) | GPL96 |
| GSE72094 | Exploratory overall survival | 442 (398 with survival fields; 393 in adjusted Cox model) | GPL15048 |
| GSE131907 | Single-cell localisation | 58 samples / 44 patients / 208,506 cells; 26,087-cell subset | GPL16791 |

The signature was frozen before GSE10072 or GSE72094 was opened for scoring.

### 2.3 Dependency layer

DepMap Public **24Q4** was used under CC BY 4.0 for the public dependency layer.
The current 26Q3 release was audited separately; its terms restrict redistribution,
so it is not rehosted here. There are **91 LUAD models**; **51** have both CRISPR
Chronos and expression data for the signature genes.

### 2.4 Annotation

- Ensembl release **116**, GRCh38.p14.
- MSigDB **2026.2.Hs** (Hallmark, Reactome, GO Biological Process).
- GPL96 and GPL15048 platform annotations.
- Open Targets release 26.09 / ChEMBL 37 for drug-target context.

---

## 3. Methods

### 3.1 Quality control and normalisation

- STAR gene counts, unstranded values.
- Library size and detected genes inspected; no sample was removed automatically.
- DESeq2 median-of-ratios normalisation.
- VST for heatmaps/PCA; TPM/z-scores for signature scoring.
- One sample per patient per condition, chosen deterministically by barcode order.

### 3.2 Differential expression

Primary DESeq2 design:

```r
~ condition + sex + age
```

- Contrast: primary tumour vs solid tissue normal.
- Independent filtering; apeglm shrinkage.
- Benjamini–Hochberg FDR.
- Primary thresholds: FDR < 0.05; |log2FC| ≥ 1 for the signature.

**Limitations:** tumour purity and source-site sensitivity were not run in this
release. DESeq2 flagged 432 rows with large Cook's distance, typical of TCGA
heterogeneity; outlier replacement was left at the DESeq2 default. These are
documented limitations, not hidden adjustments.

### 3.3 Signature locking

- Restrict to protein-coding genes.
- Exclude sex-chromosome, ribosomal, mitochondrial and haemoglobin genes.
- Top 100 up and 100 down by shrunken log2FC.
- Gene list and weights frozen with SHA-256:
  `83f8be578c2f169871818dd80af2b4a558560e42057f033261d309bf61424261`.

### 3.4 Validation

- GSE10072 RMA-style series matrix, probe-to-gene mapping from GPL96.
- One probe per gene (highest mean expression).
- Within-cohort gene z-scores; score = mean(z_up) − mean(z_down).
- No refitting. AUC with 1,000-sample bootstrap CI.

### 3.5 Survival

- GSE72094 series matrix and GPL15048 annotation.
- Continuous signature score (no median split).
- Cox proportional hazards with age, sex and stage; penalizer 0.1.
- Complete-case analysis; C-index and hazard ratio with 95% CI.
- **Exploratory**, not a prognostic model.

### 3.6 Enrichment

- ORA on up/down genes using the expressed-gene background.
- GSEA preranked on shrunken log2FC with 1,000 permutations.
- MSigDB Hallmark, Reactome and GO BP; FDR control.

### 3.7 Single-cell

- GSE131907 raw UMI matrix; cell-type-capped subset of 26,087 cells from tumour
  and normal lung (tLung/nLung).
- QC: ≥200 genes, ≥500 UMIs, <20% mitochondrial reads; genes detected in ≥3 cells.
- Normalisation, 2,000 HVGs, PCA, Harmony by sample, Leiden (0.8), UMAP.
- Cell-type labels from the original study.
- Signature score computed on the full log-normalised matrix **before** HVG
  subsetting; 87/100 up and 94/100 down genes present.
- Pseudobulk summaries by sample and cell type.

### 3.8 Multi-omics

- 471 patients with RNA, methylation, CNV and mutation.
- RNA: top 2,000 VST genes.
- Methylation: top 8,000 variable probes from a 40-patient pilot.
- CNV: top 5,000 variable genes.
- Mutation: non-synonymous binary events, top 400 genes with 3–80% frequency.
- MOFA+ with four views, eight factors, 500 iterations, seed 42.
- Factor–clinical associations: Spearman for age/stage, Mann–Whitney for sex;
  BH FDR across factors and traits.

### 3.9 DepMap

- LUAD lines only; 51 with matched CRISPR + expression.
- Signature score per cell line (z-scored genes).
- Spearman correlation between signature score and Chronos gene effect.
- BH FDR across signature genes.
- Drug-target context from Open Targets for the 30 largest-effect signature genes.
- No causal claim; no raw DepMap data redistributed.

---

## 4. Results

### 4.1 Differential expression

| Metric | Value |
|---|---:|
| Samples in model | 557 |
| Tumour / normal | 498 / 59 |
| Genes tested | 23,663 |
| Significant at FDR < 0.05 | **17,806** |
| Up at FDR < 0.05 and \|log2FC\| ≥ 1 | **4,284** |
| Down at FDR < 0.05 and \|log2FC\| ≥ 1 | **2,246** |

Top signals include **PYCR1**, **FAM83A**, **ETV4** and **TEDC2** upregulated, and
**OTUD1**, **STX11**, **EPAS1** and **PECAM1** downregulated. The full table is in
`data/processed/tcga_luad/deseq2_results.tsv.gz`.

### 4.2 Frozen signature

| Property | Value |
|---|---|
| Version | `signature_v1` |
| Up / down genes | 100 / 100 |
| SHA-256 | `83f8be578c2f…24261` |
| Selection | FDR < 0.05, \|log2FC\| ≥ 1, protein-coding, exclusions |

The up program includes **PITX2, BARX1, PRAME, HOXC13, TRPM8, DLL3, FAM83A and
SPINK1**; the down program includes **AGER, SFTPC, FABP4, CD300LG and FCN3**.

### 4.3 Independent tumour/normal validation

| Metric | GSE10072 |
|---|---:|
| Samples | 107 |
| Tumour / normal | 58 / 49 |
| AUC | **0.999** |
| 95% CI | 0.994–1.000 |
| Signature up genes recovered | 67 / 100 |
| Signature down genes recovered | 68 / 100 |
| Tumour − normal score | **1.78** |

This is a strong tissue-context separation, not a clinical diagnostic claim. The
high AUC is expected when comparing tumour with adjacent normal lung and does not
imply tumour subtype discrimination or prospective performance.

### 4.4 Exploratory survival

| Metric | GSE72094 |
|---|---:|
| Patients in Cox model | 393 |
| Events | 113 |
| C-index | **0.699** |
| Hazard ratio (per score unit) | **1.46** |
| 95% CI | 1.16–1.83 |
| p-value | **0.001** |

Adjusted for age, sex and stage. This is an exploratory association; the cohort is
not a prospective validation and the signature is not a prognostic test.

### 4.5 Enrichment

Hallmark GSEA (top terms):

| Term | NES | FDR |
|---|---:|---:|
| TNFA signalling via NFKB | **−2.44** | <0.001 |
| TGF-beta signalling | −2.11 | <0.001 |
| Inflammatory response | −2.03 | <0.001 |
| G2M checkpoint | **+2.03** | <0.001 |
| E2F targets | +2.02 | <0.001 |

The profile is consistent with loss of normal lung/immune programmes and gain of
proliferation. Reactome and GO results are in the dashboard and the enrichment
artifact.

### 4.6 Single-cell localisation

| Metric | Value |
|---|---:|
| Cells after QC | 26,087 |
| Samples | 22 |
| Leiden clusters | 26 |
| Tumour / normal cells | 14,500 / 11,587 |
| Signature up / down genes present | 87 / 94 |

The signature score is highest in tumour epithelial cells (mean **0.064** vs
**−0.073** in normal epithelial cells), with smaller shifts in stromal and immune
compartments. Because the labels come from the original study and the signature is
bulk-derived, this is localisation evidence, not proof of a malignant-cell-autonomous
program.

### 4.7 Multi-omics factors

| Metric | Value |
|---|---:|
| Matched patients | 471 |
| Views | 4 |
| Factors | 8 |
| Mean variance explained across views | **29.8%** |
| CNV / methylation / RNA / mutation R² | 56.4% / 43.1% / 16.6% / 3.0% |
| Significant clinical associations (FDR < 0.05) | **4** |

The strongest associations are sex (Factors 2, 3 and 5) and age (Factor 6). Factor 1
has a weak stage association that does not survive FDR (FDR 0.087). CNV dominates
the variance, so the factors should not be interpreted as transcriptomic mechanisms.

### 4.8 DepMap dependency

| Metric | Value |
|---|---:|
| LUAD models | 91 |
| Models with CRISPR + expression | 51 |
| Signature genes analysed | 186 |
| Top mean dependency | **HOXC10** (−0.32; 11.8% dependent) |
| FDR-significant signature associations | **0** |
| Signature genes with drug-target evidence | 2 (TRPM8, DLL3) |

No individual expression–dependency association survived FDR. This is a negative
result and is reported as such. HOXC10 is the strongest mean dependency among
signature genes, but its signature correlation is essentially zero (rho 0.007,
FDR 0.997). Drug-target rows are context evidence, not repurposing claims.

---

## 5. Discussion

The project delivers a reproducible evidence chain rather than a single model:

1. **Tumour–normal biology is strong but not subtle.** The signature separates
   tumour from adjacent normal lung with high AUC, but this is a tissue-context
   result.
2. **Proliferation and loss of normal lung programmes dominate.** G2M/E2F up and
   TGF-beta/inflammatory/normal-lung down are coherent.
3. **The survival signal is exploratory but directionally consistent.** A higher
   tumour signature score is associated with worse survival after adjustment; the
   C-index is moderate, not clinical-grade.
4. **Single-cell localisation is highest in tumour epithelium but not exclusive.**
   The score appears across compartments, which is expected for a bulk signature.
5. **Multi-omics is dominated by CNV.** MOFA+ factors are real axes of covariation,
   but the strongest clinical associations are sex and age, not stage.
6. **DepMap is a negative result.** No signature gene has an FDR-significant
   expression–dependency association in 51 LUAD lines. This is more informative
   than a cherry-picked “top hit”.

---

## 6. Limitations

- TCGA is observational and multi-site; source-site and tumour-purity sensitivity
  analyses are not yet in this release.
- DESeq2 flagged many high-Cook's-distance rows; default outlier replacement was
  used.
- The signature was selected on TCGA and validated on one tumour/normal cohort;
  GSE10072 uses an older Affymetrix platform and only 67/68 signature genes map.
- The survival analysis is exploratory, complete-case and not externally
  pre-registered.
- Single-cell labels are inherited from the original study; the subset is
  cell-type-capped and not a full atlas reanalysis.
- MOFA+ factors are latent covariation, not pathways; CNV dominates variance.
- DepMap 24Q4 is a cell-line context; no FDR-significant association was found.
- Drug-target evidence is contextual and not a repurposing recommendation.
- **Research use only.** Nothing here is a diagnostic, prognostic or treatment
  recommendation.

---

## 7. Reproducibility

```bash
# Environment
uv sync --extra analysis
Rscript -e 'BiocManager::install(c("DESeq2","edgeR","limma","apeglm","fgsea"))'

# Phase 0
uv run python -m multiomics.audit.phase0

# Bulk discovery
uv run python -m multiomics.ingest.gdc --datasets rna,clinical
uv run python -m multiomics.bulk.clinical
uv run python -m multiomics.bulk.counts
Rscript R/deseq2.R data/processed/tcga_luad/counts.tsv.gz \
  data/processed/tcga_luad/samples.csv data/processed/tcga_luad
uv run python -m multiomics.bulk.signature
uv run python -m multiomics.bulk.enrichment

# Validation
uv run python -m multiomics.validation.gse10072
uv run python -m multiomics.validation.gse72094

# Single-cell
uv run python -m multiomics.singlecell.select
uv run python -m multiomics.singlecell.process

# Multi-omics and DepMap
uv run python -m multiomics.multiomics.build
uv run python -m multiomics.depmap.analysis

# Dashboard artifacts
uv run python -m multiomics.export_dashboard

# Dashboard
cd dashboard && pnpm install && pnpm build
```

Every artifact is written under `data/processed/` and summarized in
[`data/manifests/phase0_audit.json`](../data/manifests/phase0_audit.json). The
dashboard reads only the exported JSON.

---

## 8. References

- TCGA Research Network — <https://www.cancer.gov/tcga>
- Genomic Data Commons — <https://portal.gdc.cancer.gov/>
- NCBI GEO — <https://www.ncbi.nlm.nih.gov/geo/>
- DepMap — <https://depmap.org/portal/>
- Ensembl — <https://www.ensembl.org/>
- MSigDB — <https://www.gsea-msigdb.org/gsea/msigdb/>
- DESeq2 — Love et al., *Genome Biology* (2014)
- edgeR — Robinson et al., *Bioinformatics* (2010)
- limma — Ritchie et al., *Nucleic Acids Research* (2015)
- Scanpy — Wolf et al., *Genome Biology* (2018)
- Harmony — Korsunsky et al., *Nature Methods* (2019)
- MOFA+ — Argelaguet et al., *Genome Biology* (2020)
- GSEA — Subramanian et al., *PNAS* (2005)
- Open Targets — <https://platform.opentargets.org/>
- GSE10072 — Landi et al., PMID 18297132
- GSE72094 — Schabath et al., PMID 26477306
- GSE131907 — Kim et al., PMID 32385277
