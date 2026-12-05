# Computational Biology & Multi-Omics Intelligence

**Signature Project 02 — Oncology & Precision Medicine**

> **Status:** Phase 0 complete · **GO for LUAD**  
> **Planned repository:** `computational-biology-multiomics`  
> **Case study:** lung adenocarcinoma (LUAD)

An end-to-end computational biology platform for bulk RNA-seq, single-cell
transcriptomics, pathway analysis and multi-omics integration — built around one
clear oncological question, independent validation and an honest separation
between **association** and **causality**.

---

## The question

> In lung adenocarcinoma, which transcriptomic programs distinguish tumour from
> adjacent normal lung, are they reproducible in an independent cohort, which cell
> types express them, and do their candidate genes show selective dependencies in
> LUAD cancer cell lines?

The project is deliberately narrower than “analyse all cancer omics”. It follows
one question from raw public data to a validated, interpretable and inspectable
result.

---

## Phase 0 snapshot — GO

The live audit is reproducible and frozen in
[`data/manifests/phase0_audit.json`](data/manifests/phase0_audit.json). Full memo:
[`docs/phase0_data_audit.md`](docs/phase0_data_audit.md).

| Layer | Audited finding |
|---|---|
| TCGA-LUAD | **585 cases** · **540 primary tumour** / **59 normal** RNA-seq samples |
| Paired RNA | **58 patients** with tumour + adjacent normal |
| Multi-omics | **491 patients** with RNA + methylation + mutation + CNV |
| Independent validation | **GSE10072**: 58 tumour / 49 normal / 33 paired |
| Survival | **GSE72094**: 442 LUAD; exploratory, censoring needs harmonisation |
| Single-cell | **GSE131907**: 58 samples / 44 patients / 208,506 cells |
| Selected TCGA open data | **12.46 GB** |
| Annotation releases | Ensembl **116** · MSigDB **2026.2.Hs** · DepMap **26Q3** |

**Conditions:** resolve alive-patient censoring from the GDC clinical supplement,
obtain DepMap 26Q3 through the portal under its research terms, and pin platform
annotations before differential expression.

---

## Planned modules

| # | Module | Main output |
|---|---|---|
| 1 | Bulk RNA-seq quality control | Sample-level QC report and exclusion log |
| 2 | Preprocessing and normalisation | Count matrices, TPM/z-scores, batch diagnostics |
| 3 | Differential gene expression | DESeq2 primary result, edgeR/limma sensitivity |
| 4 | Gene enrichment | ORA and GSEA against MSigDB Hallmark/Reactome/GO |
| 5 | Pathway analysis | Pathway activity, leading-edge genes, redundancy map |
| 6 | Single-cell RNA-seq | QC, integration, clusters, annotation, signature localisation |
| 7 | Multi-omics integration | MOFA+ factors from RNA, methylation, CNV and mutations |
| 8 | Drug–target association | DepMap dependencies, Open Targets/ChEMBL mapping |
| 9 | Biological visualisation | Dash/Plotly dashboard and downloadable reports |

---

## Data strategy

| Source | Planned use | Access |
|---|---|---|
| [TCGA / GDC](https://portal.gdc.cancer.gov/) | LUAD discovery: RNA-seq, methylation, mutation, CNV, clinical | Open processed data |
| [NCBI GEO](https://www.ncbi.nlm.nih.gov/geo/) | Independent tumour/normal and survival validation | Public |
| [DepMap](https://depmap.org/portal/) | CRISPR dependencies and drug sensitivity in LUAD lines | Public |
| [Ensembl](https://www.ensembl.org/) | Pinned gene/transcript annotations | Public |
| [MSigDB](https://www.gsea-msigdb.org/gsea/msigdb/) | Hallmark, Reactome and GO gene sets | Licensed/public subsets |
| [Open Targets](https://platform.opentargets.org/) / ChEMBL | Drug–target evidence | Public |

GEO series, releases and sample counts are frozen in the Phase 0 manifest. No
raw data is committed to Git. DepMap 26Q3 is research-use only and is not
redistributed; see [`docs/data_licenses.md`](docs/data_licenses.md).

---

## Planned architecture

```mermaid
flowchart LR
    A[TCGA-LUAD<br/>GDC open data] --> B[Data manifest<br/>checksums + versions]
    C[GEO validation<br/>GSE10072 / GSE72094] --> B
    D[GEO scRNA-seq<br/>GSE131907] --> B
    E[DepMap + annotations<br/>Ensembl / MSigDB] --> B

    B --> F[Bulk RNA-seq pipeline<br/>QC · normalisation · DESeq2]
    B --> G[Single-cell pipeline<br/>Scanpy · Harmony · annotation]
    B --> H[Multi-omics pipeline<br/>MOFA+ · clinical associations]

    F --> I[Enrichment & pathways<br/>ORA · GSEA]
    F --> J[Locked transcriptomic signature]
    J --> K[Independent validation<br/>GEO cohorts]
    J --> G
    J --> L[DepMap dependency<br/>drug-target mapping]

    I --> M[Results warehouse<br/>Parquet / JSON]
    K --> M
    G --> M
    H --> M
    L --> M

    M --> N[Dash / Plotly dashboard]
    M --> O[Quarto scientific report]
```

**Offline:** Python 3.12, R 4.6, Bioconductor, Scanpy, MOFA+, Snakemake.  
**Serving:** Plotly Dash, precomputed Parquet/JSON, Docker.  
**No raw data or credentials in Git.** Data are downloaded through documented,
versioned access scripts.

### Planned stack

| Layer | Tools |
|---|---|
| Data access | pandas, NumPy, PyArrow, Biopython, GEOparse, GDC/TCGA clients |
| Bulk RNA-seq | DESeq2, edgeR, limma-voom, apeglm, sva, ComplexHeatmap |
| Enrichment | clusterProfiler, fgsea, GSEApy, MSigDB |
| Single-cell | Scanpy, AnnData, scDblFinder, Harmony, scVI (PyTorch, optional) |
| Multi-omics | MOFA2, mixOmics/DIABLO (optional supervised integration) |
| Statistics/ML | scikit-learn, statsmodels, PyTorch (optional) |
| Visualisation | Plotly, Dash, matplotlib, pheatmap |
| Engineering | Snakemake, uv, renv, Docker, pytest, testthat, GitHub Actions |

PyTorch is reserved for a justified use case (scVI integration or a pre-specified
predictive model), not added as a decoration.

---

## Scientific guardrails

- **Discovery and validation are separated.** The signature is locked before any
  independent cohort is touched.
- **Tumour purity and batch are modelled, not ignored.** TCGA source site and
  purity estimates are covariates; batch-corrected values are for visualisation,
  not for hiding confounding in differential expression.
- **FDR control everywhere.** Differential expression, enrichment and
  factor–clinical associations use explicit multiple-testing correction.
- **Cells are not replicates.** Single-cell differential expression is performed
  on pseudobulk per patient, not on individual cells.
- **Association is not causality.** DepMap dependency and drug–target mapping are
  prioritisation evidence, not proof of mechanism or clinical efficacy.
- **No fabricated metrics.** Every number in the dashboard and report comes from a
  reproducible artifact with a pinned data version.
- **Research use only.** Nothing here is a diagnostic, prognostic or treatment
  recommendation.

---

## Documentation

- **[Detailed project plan](docs/plan.md)** — scientific design, methods, phases,
  risks, acceptance criteria and open decisions.
- **[Phase 0 data audit](docs/phase0_data_audit.md)** — counts, clinical caveats,
  cohort composition and GO/NO-GO decision.
- **[Data licences](docs/data_licenses.md)** — TCGA, GEO, DepMap, MSigDB and
  attribution rules.
- **[Phase 0 manifest](data/manifests/phase0_audit.json)** — machine-readable
  snapshot with checksums and pinned releases.

---

## Next step — Phase 1

Phase 1 builds the reproducible foundation:

1. Create the Snakemake skeleton and `uv`/`renv` environments.
2. Add scripted, checksummed downloads for the selected TCGA files.
3. Harmonise clinical data, including censoring times for alive patients.
4. Pin GPL96/GPL15048 probe mappings and GENCODE release 116.
5. Define deterministic one-sample-per-patient selection.
6. Run a miniature fixture through QC and DESeq2.
7. Add CI and the first data dictionary.

The Phase 1 gate is a clean fixture run and a signed-off sample sheet — not a
biological result.
