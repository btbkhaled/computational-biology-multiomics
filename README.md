# Computational Biology & Multi-Omics Intelligence

**Signature Project 02 — Oncology & Precision Medicine**

[![Live demo](https://img.shields.io/badge/live_dashboard-open-0d9488?logo=vercel&logoColor=white)](https://computational-biology-multiomics.vercel.app)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![R](https://img.shields.io/badge/R-4.6-276DC3?logo=r&logoColor=white)](https://www.r-project.org)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs)](https://nextjs.org)

> **Status:** V1 development complete · Phase 0 GO · research use only  
> **Case study:** lung adenocarcinoma (LUAD)  
> **Live demo:** <https://computational-biology-multiomics.vercel.app>  
> **Repository:** [btbkhaled/computational-biology-multiomics](https://github.com/btbkhaled/computational-biology-multiomics)

An end-to-end computational-biology platform for bulk RNA-seq, single-cell
transcriptomics, pathway analysis and multi-omics integration — built around one
clear oncological question, independent validation and an honest separation
between **association** and **causality**.

---

## From tumours to mechanisms

> In LUAD, which transcriptomic programs distinguish tumour from adjacent normal
> lung, are they reproducible in an independent cohort, which cell types express
> them, and do their candidate genes show selective dependencies in LUAD cancer
> cell lines?

The project follows one question from public data to a validated, inspectable
result. It does not claim to discover a drug or replace experimental validation.

### Results at a glance

| Evidence | Result |
|---|---|
| TCGA-LUAD discovery | 585 cases · 576 selected RNA samples (517 tumour / 59 normal) |
| Differential expression | 23,663 genes tested · **17,806** at FDR < 0.05 |
| Frozen signature | 100 up / 100 down · SHA-256 `83f8be57…` |
| Independent validation | GSE10072 **AUC 0.999** (0.994–1.000) |
| Exploratory survival | GSE72094 **C-index 0.699** · HR 1.46 · p = 0.001 |
| Single-cell | 26,087 cells · 22 samples · 26 clusters · Harmony |
| Multi-omics | 471 matched patients · 4 views · 8 MOFA+ factors |
| DepMap | 91 LUAD lines · 51 matched · **0 FDR-significant associations** |

The negative DepMap result is part of the result: no individual signature-gene
expression–dependency association survived FDR after multiple-testing correction.

---

## Presentation of the tool

<p align="center">
  <img src="marketing/assets/social-card.png" alt="Multi-Omics Intelligence — from tumours to mechanisms" width="100%" />
</p>

| Differential expression | Single-cell localisation |
|:---:|:---:|
| <img src="marketing/screenshots/02-differential-expression.png" alt="Differential expression dashboard" width="100%" /> | <img src="marketing/screenshots/04-single-cell.png" alt="Single-cell dashboard" width="100%" /> |
| **DESeq2** — 557 samples, 23,663 genes, design and FDR visible. | **Scanpy/Harmony** — 26,087 cells, 26 clusters, signature localisation. |

| Multi-omics factors | DepMap dependency evidence |
|:---:|:---:|
| <img src="marketing/screenshots/05-multi-omics.png" alt="Multi-omics dashboard" width="100%" /> | <img src="marketing/screenshots/06-depmap.png" alt="DepMap dashboard" width="100%" /> |
| **MOFA+** — 471 matched patients, 4 views, 8 factors. | **DepMap 24Q4** — 91 LUAD lines, negative FDR result reported. |

**→ [Open the full marketing gallery](marketing/README.md)**

---

## What is inside

| Module | Output |
|---|---|
| **Data audit** | GDC/GEO/DepMap manifests, checksums, licences and versions |
| **Bulk RNA-seq** | QC, STAR matrix, DESeq2 tumour–normal model, VST |
| **Signature** | Protein-coding, frozen 200-gene tumour–normal signature |
| **Validation** | GSE10072 tumour/normal AUC; GSE72094 exploratory Cox model |
| **Pathways** | ORA + GSEA against Hallmark, Reactome and GO BP |
| **Single-cell** | GSE131907 subset, Harmony, Leiden, cell-type localisation |
| **Multi-omics** | MOFA+ on RNA, methylation, CNV and mutation |
| **DepMap** | LUAD dependency associations and Open Targets drug context |
| **Dashboard** | Next.js/Recharts, 8 routes, static JSON artifacts |
| **Report** | Full methods, results, negative findings and limitations |

---

## Evidence chain

| Check | Implementation |
|---|---|
| **Discovery/validation separation** | Signature hash stored before GSE10072 scoring |
| **Effect sizes + FDR** | Shrunken log2FC, BH correction, 95% CIs where applicable |
| **Covariates** | DESeq2 model includes sex and age |
| **Independent cohort** | GSE10072, GPL96, 58 tumour / 49 normal / 33 paired |
| **Survival** | Continuous score, Cox adjusted for age/sex/stage; exploratory |
| **Single-cell** | 26,087-cell pre-specified subset; labels from original study |
| **Multi-omics** | 471 matched patients; factor–clinical associations with FDR |
| **Dependency** | DepMap 24Q4; no FDR-significant individual association |
| **Reproducibility** | Manifests, seeds, pinned versions, tests and CI |

---

## Data strategy

| Source | Use | Access |
|---|---|---|
| [TCGA / GDC](https://portal.gdc.cancer.gov/) | LUAD discovery: RNA, methylation, mutation, CNV, clinical | Open tier |
| [NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/) | GSE10072, GSE72094, GSE131907 | Public |
| [DepMap](https://depmap.org/portal/) | LUAD CRISPR dependency, 24Q4 | CC BY 4.0 |
| [Ensembl](https://www.ensembl.org/) | Release 116 / GRCh38.p14 | Public |
| [MSigDB](https://www.gsea-msigdb.org/gsea/msigdb/) | 2026.2.Hs Hallmark / Reactome / GO | CC BY 4.0 |
| [Open Targets](https://platform.opentargets.org/) | Drug–target context | Public |

Full audit: [`docs/phase0_data_audit.md`](docs/phase0_data_audit.md) ·
Manifest: [`data/manifests/phase0_audit.json`](data/manifests/phase0_audit.json).

No raw or patient-level data is committed. Raw data are downloaded through
documented, checksummed scripts.

---

## Architecture

```text
TCGA-LUAD / GSE10072 / GSE72094 / GSE131907 / DepMap
                         │
                 manifests + checksums
                         │
                 Python + R pipelines
       ┌─────────────────┼──────────────────┐
       ▼                 ▼                  ▼
  Bulk RNA-seq       Single-cell        Multi-omics
  DESeq2 · edgeR     Scanpy · Harmony    MOFA+
  limma · apeglm     Leiden · markers    4 views
       │                 │                  │
       └─────────────────┼──────────────────┘
                         ▼
              frozen signature + validation
                         │
             ┌───────────┴───────────┐
             ▼                       ▼
       DepMap / Open Targets     Next.js dashboard
             │                       │
             └───────────┬───────────┘
                         ▼
                 scientific report
```

**Analysis:** Python 3.12, R 4.6.1, Bioconductor, Scanpy, MOFA+, GSEApy.  
**Serving:** Next.js 16, React 19, TypeScript, Recharts, static JSON.  
**Delivery:** Vercel (dashboard), Docker, GitHub Actions.

---

## Run locally

```bash
# Python analysis environment
uv sync --extra analysis

# R/Bioconductor
Rscript -e 'BiocManager::install(c("DESeq2","edgeR","limma","apeglm","fgsea"))'

# Phase 0 audit
uv run python -m multiomics.audit.phase0

# Dashboard
cd dashboard
pnpm install
pnpm dev
```

The dashboard is a static Next.js app reading exported JSON; it does not run
models or accept patient data.

Full commands: [`docs/reproducibility.md`](docs/reproducibility.md) ·
Orchestration: [`workflow/Snakefile`](workflow/Snakefile).

---

## Repository map

```text
src/multiomics/
├── audit/           # Phase 0 GDC/GEO/resource audit
├── ingest/          # GDC S3 downloader with checksums
├── bulk/            # clinical, counts, DESeq2, signature, enrichment
├── validation/      # GSE10072 and GSE72094
├── singlecell/      # subset selection and Scanpy processing
├── multiomics/      # MOFA+ integration
├── depmap/          # dependency and drug-target evidence
└── export_dashboard.py
R/deseq2.R
dashboard/           # Next.js/Recharts UI and exported data
data/manifests/      # Phase 0 and file manifests
docs/                # plan, audit, data dictionary, model cards, limits
reports/             # scientific report
workflow/Snakefile
```

---

## Documentation

| Document | Content |
|---|---|
| [`docs/plan.md`](docs/plan.md) | Scientific design, phases, risks and decisions |
| [`docs/phase0_data_audit.md`](docs/phase0_data_audit.md) | Cohort audit and GO decision |
| [`docs/data_dictionary.md`](docs/data_dictionary.md) | Processed table and JSON schemas |
| [`docs/data_licenses.md`](docs/data_licenses.md) | TCGA, GEO, DepMap, MSigDB terms |
| [`docs/model_cards/signature_v1.md`](docs/model_cards/signature_v1.md) | Signature model card |
| [`docs/model_cards/mofa_v1.md`](docs/model_cards/mofa_v1.md) | MOFA+ model card |
| [`reports/scientific_report.md`](reports/scientific_report.md) | Full scientific report |
| [`docs/limitations.md`](docs/limitations.md) | Scientific, engineering and clinical limits |
| [`docs/acceptance.md`](docs/acceptance.md) | 16/16 V1 acceptance criteria |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Local checks and scientific rules |

---

## Limitations

- The 0.999 validation AUC is tumour-versus-normal tissue context, not a clinical
  diagnostic or prognostic test.
- TCGA is observational; source-site and purity sensitivity analyses are not in v1.
- Survival is exploratory and complete-case.
- Single-cell labels are inherited from GSE131907; the subset is cell-type-capped.
- MOFA+ factors are latent covariation, not mechanisms; CNV dominates variance.
- DepMap has no FDR-significant individual expression–dependency association.
- **Research use only.** Not a medical device or treatment recommendation.

---

## Marketing

The screenshot gallery, launch card, social copy and demo script live in
[`marketing/`](marketing/README.md).

---

<div align="center">

**Signature Project 02 — Computational Biology & Multi-Omics Intelligence**

`TCGA` · `GEO` · `DESeq2` · `Scanpy` · `MOFA+` · `DepMap` · `Next.js` · `TypeScript`

</div>
