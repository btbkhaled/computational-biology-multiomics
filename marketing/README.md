<div align="center">

<img src="assets/social-card.png" alt="Multi-Omics Intelligence — from tumours to mechanisms" width="100%" />

# Multi-Omics Intelligence

### A reproducible computational-biology platform for lung adenocarcinoma — bulk RNA-seq, single-cell, multi-omics and dependency evidence in one inspectable chain.

**[Open the live dashboard →](https://computational-biology-multiomics.vercel.app)**

<p>
  <img alt="Next.js" src="https://img.shields.io/badge/Next.js-16-000000?style=flat-square&logo=nextdotjs" />
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-strict-3178C6?style=flat-square&logo=typescript&logoColor=white" />
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img alt="R" src="https://img.shields.io/badge/R-4.6-276DC3?style=flat-square&logo=r&logoColor=white" />
  <img alt="Scanpy" src="https://img.shields.io/badge/Scanpy-single--cell-2dd4bf?style=flat-square" />
  <img alt="MOFA" src="https://img.shields.io/badge/MOFA%2B-multi--omics-7dd3fc?style=flat-square" />
  <img alt="Tests" src="https://img.shields.io/badge/tests-4_passing-15803d?style=flat-square" />
  <img alt="Research use only" src="https://img.shields.io/badge/research_use_only-not_clinical-b45309?style=flat-square" />
  <a href="https://computational-biology-multiomics.vercel.app"><img alt="Live dashboard" src="https://img.shields.io/badge/live_dashboard-open-0d9488?style=flat-square&logo=vercel&logoColor=white" /></a>
</p>

<p>
  <a href="#the-30-second-pitch">Pitch</a> ·
  <a href="#product-gallery">Gallery</a> ·
  <a href="#measured-results">Results</a> ·
  <a href="#evidence-chain">Evidence</a> ·
  <a href="#reproduce">Reproduce</a> ·
  <a href="#limitations">Limitations</a>
</p>

</div>

---

## The 30-second pitch

Most multi-omics projects stop at a notebook and a UMAP. This one follows one
LUAD question all the way to **independent validation, cellular localisation,
multi-omics factors and dependency evidence** — and makes the negative result
visible.

- **585** TCGA-LUAD cases, **576** selected RNA-seq samples.
- **23,663** genes tested; **17,806** at FDR < 0.05.
- A frozen **200-gene** tumour–normal signature.
- **GSE10072** validation: **AUC 0.999** (0.994–1.000).
- **GSE72094** exploratory survival: **C-index 0.699**, HR 1.46.
- **26,087** single cells, Harmony, 26 clusters.
- **471** matched patients, **4** omics views, **8** MOFA+ factors.
- **DepMap 24Q4**: no FDR-significant individual expression–dependency association.

> **Research use only.** A tumour/normal AUC is not a diagnostic test. A survival
> association is not a prognostic model. A DepMap dependency is not clinical
> efficacy.

---

## Product gallery

Screenshots were captured from the production Next.js build at 1600×1000 @2x.

### Overview — the evidence chain before the model

<img src="screenshots/01-overview.png" alt="Multi-Omics Intelligence overview" width="100%" />

The landing page states the cohort, the locked validation result and the caveat
before asking anyone to trust a chart.

### Differential expression — where the signature comes from

<img src="screenshots/02-differential-expression.png" alt="Differential expression dashboard" width="100%" />

DESeq2 on 557 samples, with the design, filtering, shrinkage and FDR rules visible
next to the volcano plot. The signature gene chips are not separated from the
statistics that produced them.

### Pathways — enrichment beyond the signature

<img src="screenshots/03-enrichment.png" alt="Pathway enrichment dashboard" width="100%" />

Hallmark GSEA shows loss of TNFA/TGF-beta/inflammatory programmes and gain of
G2M/E2F proliferation. ORA tables retain leading-edge genes and FDR.

### Single-cell — where the signature lives

<img src="screenshots/04-single-cell.png" alt="Single-cell dashboard" width="100%" />

A 26,087-cell subset, Harmony integration, 26 Leiden clusters and published
cell-type labels. The bulk signature is highest in tumour epithelium but appears
across compartments; the page says so.

### Multi-omics — latent structure, not mechanisms

<img src="screenshots/05-multi-omics.png" alt="Multi-omics dashboard" width="100%" />

MOFA+ on 471 matched patients. CNV dominates variance, sex and age dominate clinical
associations, and the loadings are shown with the caveat that factors are not
pathways.

### DepMap — the negative result is part of the product

<img src="screenshots/06-depmap.png" alt="DepMap dependency dashboard" width="100%" />

91 LUAD lines, 51 with matched CRISPR + expression. No individual association
survives FDR; the strongest mean dependency is presented as exploratory, not as a
validated vulnerability.

### Methods — the protocol is product surface

<img src="screenshots/07-methods.png" alt="Methods dashboard" width="100%" />

Data sources, parameters, limitations and reproduction commands are linked from
the same interface as the results.

### Mobile — same rigor on a phone

<img src="screenshots/08-mobile-overview.png" alt="Mobile overview" width="42%" />

---

## Measured results

### Discovery — TCGA-LUAD

| Metric | Value |
|---|---:|
| Cases | 585 |
| Selected RNA samples | 576 (517 tumour / 59 normal) |
| DESeq2 samples | 557 (498 tumour / 59 normal) |
| Genes tested | 23,663 |
| FDR < 0.05 | **17,806** |
| Up at \|log2FC\| ≥ 1 | **4,284** |
| Down at \|log2FC\| ≥ 1 | **2,246** |
| Signature | 100 up / 100 down |

Top up: **PYCR1, FAM83A, ETV4, TEDC2**. Top down: **OTUD1, STX11, EPAS1, PECAM1**.

### Independent validation

| Cohort | Endpoint | Result |
|---|---|---:|
| GSE10072 | Tumour vs normal | **AUC 0.999** (0.994–1.000) |
| GSE10072 | Genes recovered | 67 up / 68 down of 100/100 |
| GSE72094 | Overall survival (exploratory) | **C-index 0.699** · HR 1.46 · p = 0.001 |

The GSE10072 result is tumour-versus-normal tissue context. It is not a subtype
classifier, an early-detection test or a prospective clinical validation.

### Single-cell

| Metric | Value |
|---|---:|
| Cells after QC | 26,087 |
| Samples | 22 |
| Clusters | 26 |
| Signature genes present | 87 up / 94 down |
| Tumour epithelial score | +0.064 |
| Normal epithelial score | −0.073 |

### Multi-omics

| Metric | Value |
|---|---:|
| Matched patients | 471 |
| Views | 4 |
| Factors | 8 |
| Mean variance across views | 29.8% |
| CNV / methylation / RNA / mutation R² | 56.4% / 43.1% / 16.6% / 3.0% |
| Significant clinical associations | 4 (sex / age) |

### DepMap

| Metric | Value |
|---|---:|
| LUAD models | 91 |
| Matched CRISPR + expression | 51 |
| Signature genes analysed | 186 |
| Top mean dependency | HOXC10 (−0.32; 11.8% dependent) |
| FDR-significant associations | **0** |

**The negative result is the result.** No signature gene has an FDR-significant
expression–dependency association in this LUAD cell-line panel.

---

## Evidence chain

| Check | Implementation |
|---|---|
| Audit before modelling | Phase 0 manifest with checksums and versions |
| Discovery/validation split | Signature SHA-256 frozen before GSE10072 |
| Confounding | Sex and age in DESeq2; limitations for site/purity |
| FDR | BH correction in DE, enrichment, MOFA and DepMap |
| Single-cell | Cell-type-capped subset; labels inherited; no cell-as-replicate claim |
| Multi-omics | MOFA+ with four views; factors labelled as latent structure |
| Dependency | DepMap 24Q4; no cherry-picked hit |
| Reporting | Scientific report, model cards, data dictionary, acceptance checklist |

---

## Reproduce

```bash
uv sync --extra analysis
Rscript -e 'BiocManager::install(c("DESeq2","edgeR","limma","apeglm","fgsea"))'

uv run python -m multiomics.audit.phase0
uv run python -m multiomics.ingest.gdc --datasets rna,clinical
uv run python -m multiomics.bulk.clinical
uv run python -m multiomics.bulk.counts
Rscript R/deseq2.R data/processed/tcga_luad/counts.tsv.gz \
  data/processed/tcga_luad/samples.csv data/processed/tcga_luad
uv run python -m multiomics.bulk.signature
uv run python -m multiomics.bulk.enrichment
uv run python -m multiomics.validation.gse10072
uv run python -m multiomics.validation.gse72094
uv run python -m multiomics.singlecell.select
uv run python -m multiomics.singlecell.process
uv run python -m multiomics.multiomics.build
uv run python -m multiomics.depmap.analysis
uv run python -m multiomics.export_dashboard

cd dashboard
pnpm install
pnpm build
```

Full methods: [`../docs/reproducibility.md`](../docs/reproducibility.md) ·
[`../reports/scientific_report.md`](../reports/scientific_report.md).

---

## Limitations

- The high validation AUC is tissue-context separation, not clinical diagnosis.
- TCGA is observational; source-site and purity sensitivity analyses are not in v1.
- Survival is exploratory and complete-case.
- Single-cell labels are inherited from GSE131907; the subset is cell-type-capped.
- MOFA+ factors are latent covariation; CNV dominates variance.
- DepMap has no FDR-significant individual association.
- Drug-target context is not a repurposing recommendation.
- **Research use only.**

---

## Marketing assets

| Asset | Path |
|---|---|
| Launch / social card (1200×630) | [`assets/social-card.png`](assets/social-card.png) |
| Product screenshots | [`screenshots/`](screenshots) |
| Screenshot capture script | [`capture-screenshots.mjs`](capture-screenshots.mjs) |
| LinkedIn launch copy | [`social/linkedin-post.md`](social/linkedin-post.md) |
| X / Twitter thread | [`social/x-thread.md`](social/x-thread.md) |
| Portfolio blurbs | [`social/portfolio-blurb.md`](social/portfolio-blurb.md) |
| 90-second demo script | [`demo-script.md`](demo-script.md) |

### Asset usage

Screenshots and launch copy may be reused to present this project with attribution.
Code is MIT licensed. Data retain their original licences: TCGA/GDC, GEO, DepMap
24Q4 (CC BY 4.0), MSigDB (CC BY 4.0, with collection-specific exceptions) and
Ensembl. Do not present any output as clinical, regulatory or experimental evidence.

---

<div align="center">

**Signature Project 02 — Computational Biology & Multi-Omics Intelligence**

`TCGA` · `GEO` · `DESeq2` · `Scanpy` · `MOFA+` · `DepMap` · `Next.js` · `TypeScript`

</div>
