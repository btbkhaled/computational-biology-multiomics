# Project 02 — Detailed Plan

**Computational Biology & Multi-Omics Intelligence**  
**Signature Project 02 · Oncology & Precision Medicine**  
**Status:** Phase 0 complete · **GO for LUAD**  
**Date:** 5 December 2026

---

## 1. Executive summary

This project builds a reproducible computational-biology platform around one
oncological question in **lung adenocarcinoma (LUAD)**. It combines:

- a bulk RNA-seq discovery pipeline on TCGA-LUAD;
- independent tumour/normal and survival validation in GEO;
- enrichment and pathway analysis against MSigDB;
- single-cell localisation of the candidate signature;
- multi-omics integration of RNA, methylation, copy number and mutations;
- DepMap dependency and drug–target association;
- a Next.js/Recharts dashboard, Plotly report figures and a scientific report.

The objective is not to “run every omics tool”. It is to produce a **small,
auditable chain of evidence**: a locked transcriptomic signature, an independent
validation, a biological interpretation, a cellular localisation and a
translational hypothesis.

The platform is explicitly **research-use only**. Association is not causality;
DepMap dependency is not clinical efficacy; a prognostic score is not a treatment
decision.

---

## 2. Scientific question and hypotheses

### Primary question

> In LUAD, which transcriptomic programs distinguish tumour from adjacent normal
> lung, are they reproducible in an independent cohort, which cell types express
> them, and do their candidate genes show selective dependencies in LUAD cancer
> cell lines?

### Hypotheses

| ID | Hypothesis | Primary test |
|---|---|---|
| H1 | A tumour–normal transcriptomic signature is reproducible across cohorts | Locked signature score in an independent GEO cohort; AUC with 95% CI |
| H2 | The signature is enriched for specific biological programs | ORA + GSEA on MSigDB Hallmark, Reactome and GO |
| H3 | The signature is localised to malignant epithelial cells and/or specific microenvironment compartments | scRNA-seq scoring and pseudobulk comparisons |
| H4 | Candidate genes show selective genetic dependencies in LUAD lines | DepMap expression–dependency association |
| H5 | Multi-omic factors associate with clinical traits beyond RNA alone | MOFA+ factor–clinical associations with FDR control |

H1–H3 are confirmatory. H4–H5 are exploratory and will be labelled as such.

---

## 3. Scope

### In scope

- Bulk RNA-seq QC, normalisation and differential expression.
- Tumour versus adjacent normal lung as the primary contrast.
- ORA, GSEA and pathway-level interpretation.
- Independent validation in at least one GEO cohort.
- Survival association as a secondary, explicitly exploratory endpoint.
- Single-cell RNA-seq QC, integration, annotation and signature scoring.
- Multi-omics integration of matched TCGA-LUAD RNA, methylation and CNV;
  mutations as an optional fourth view.
- DepMap dependency and drug–target association.
- A dashboard and a reproducible scientific report.

### Out of scope

- Raw FASTQ alignment as a primary deliverable. If FASTQ modules are added, they
  are optional and must not delay the main question.
- New wet-lab experiments, causal perturbation or clinical validation.
- A diagnostic, prognostic or therapeutic product.
- Pan-cancer analysis.
- Deep-learning model development before the bulk signature is validated.
- Single-cell differential expression that treats cells as independent replicates.

---

## 4. Case study: why LUAD?

LUAD is a strong public-data case study because it offers:

- a large TCGA cohort with RNA-seq, methylation, mutation, CNV and clinical data;
- several independent GEO cohorts with tumour/normal or survival annotations;
- public single-cell atlases of lung tumours and adjacent normal tissue;
- a large DepMap lineage with CRISPR dependency and expression data;
- well-annotated MSigDB programs for lung biology and oncogenic signalling.

Exact sample counts, platform details and eligibility will be frozen in the
Phase 0 audit. If LUAD fails the audit (e.g. unusable normal samples or
insufficient matched multi-omics), the fallback is **breast invasive carcinoma
(TCGA-BRCA)**, with the same protocol.

---

## 5. Data strategy

### 5.1 Discovery cohort — TCGA-LUAD

| Data type | Planned use | Notes |
|---|---|---|
| STAR gene counts | Differential expression | GDC open-tier processed data |
| Clinical table | Covariates and survival | Age, sex, stage, smoking history where available |
| Tumour purity | Confounding adjustment | ABSOLUTE where available; ESTIMATE as sensitivity |
| DNA methylation (450K) | Multi-omics view | Matched primary tumours only |
| Somatic mutations (MAF) | Optional multi-omics view | Driver-focused binary features |
| Copy-number (GISTIC) | Multi-omics view | Gene-level or arm-level |
| Biospecimen / site metadata | Batch diagnostics | Source site and plate where available |

Primary analysis uses **primary tumour vs solid tissue normal**. Recurrent,
metastatic and non-primary samples are excluded from the primary contrast and
kept for sensitivity only.

### 5.2 Independent validation — GEO

Candidate cohorts (to be confirmed in Phase 0):

| Cohort | Role | Why |
|---|---|---|
| **GSE10072** | Tumour/normal validation | Classic LUAD tumour vs adjacent normal series |
| **GSE72094** | Survival validation (secondary) | Large LUAD cohort with clinical follow-up |
| **GSE68465** | Survival sensitivity | Independent large LUAD series |

Only one cohort is used for the primary validation decision. The others are
sensitivity analyses. The signature and its thresholds are locked before any
validation data are loaded into the modelling notebook.

### 5.3 Single-cell — GSE131907

GSE131907 (Kim et al.) profiles lung adenocarcinoma and adjacent tissue with
10x Genomics. Phase 0 will verify sample-level metadata and select primary
tumour and normal-lung samples. A fixed, cell-type-capped subset of **26,087
cells** keeps runtime manageable; the selection rule is based on sample metadata
and cell-type caps, not on results.

### 5.4 DepMap

- Latest quarterly release at audit time; pin release and Chronos version.
- LUAD / lung adenocarcinoma cell lines only for the primary analysis.
- CRISPR gene effect, expression, mutation and select drug-sensitivity tables.
- Pan-cancer comparisons are used only to assess selectivity, not as the primary
  discovery set.

### 5.5 Annotation and gene sets

- Ensembl/GENCODE release pinned in the manifest.
- MSigDB Hallmark, Reactome and GO Biological Process collections, with exact
  release and collection identifiers.
- Open Targets and ChEMBL for drug–target mapping.
- Optional: GTEx lung as a normal-tissue specificity sensitivity, never as the
  primary normal comparator because of batch differences.

### 5.6 Data governance

- Use open-tier data only; no controlled-access raw sequences.
- Record source URL, access date, release, license, checksum and sample count in
  `data/manifests/*.json`.
- Raw and intermediate data stay out of Git.
- Document data licenses and attribution in `docs/data_licenses.md`.
- Do not redistribute GEO or TCGA data outside their terms.

---

## 6. Architecture

```text
┌──────────────────────────────────────────────────────────────────────┐
│ Data layer                                                           │
│  TCGA-LUAD · GEO · GSE131907 · DepMap · Ensembl · MSigDB            │
│  manifests + checksums + pinned versions                             │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────────────┐
│ Orchestration — Snakemake                                             │
│  one DAG · config YAML · seeds · per-rule logs · container images     │
└───────┬──────────────────────┬──────────────────────┬────────────────┘
        │                      │                      │
┌───────▼────────┐   ┌─────────▼─────────┐   ┌────────▼───────────────┐
│ Bulk RNA-seq   │   │ Single-cell       │   │ Multi-omics            │
│ Python + R     │   │ Python / Scanpy   │   │ R / MOFA+              │
│ QC · DESeq2    │   │ QC · Harmony      │   │ RNA · methylation      │
│ edgeR · limma  │   │ Leiden · markers  │   │ CNV · mutations        │
└───────┬────────┘   └─────────┬─────────┘   └────────┬───────────────┘
        │                      │                      │
        └──────────────┬───────┴──────────┬───────────┘
                       │                  │
             ┌─────────▼────────┐  ┌──────▼──────────────┐
             │ Results warehouse│  │ DepMap + drug–target │
             │ Parquet / JSON   │  │ dependency evidence  │
             └─────────┬────────┘  └──────┬──────────────┘
                       └──────────┬───────┘
                                  │
                    ┌─────────────▼─────────────┐
                    │ Next.js / Recharts UI     │
                    │ Quarto scientific report  │
                    │ Docker · CI · tests       │
                    └───────────────────────────┘
```

### Proposed repository layout

```text
computational-biology-multiomics/
├── README.md
├── pyproject.toml
├── uv.lock
├── renv.lock
├── Snakefile
├── config/
│   ├── config.yaml
│   └── datasets.yaml
├── workflow/
│   ├── rules/
│   └── scripts/
├── src/multiomics/
│   ├── ingest/
│   ├── bulk/
│   ├── enrichment/
│   ├── singlecell/
│   ├── multiomics/
│   ├── depmap/
│   └── dashboard/
├── R/
│   ├── deseq2.R
│   ├── edger_limma.R
│   └── mofa.R
├── dashboard/
├── reports/
├── data/
│   ├── manifests/
│   └── raw/                  # gitignored
├── results/                  # gitignored, curated exports only
├── tests/
├── docs/
│   ├── plan.md
│   ├── data_licenses.md
│   ├── data_dictionary.md
│   ├── model_cards/
│   └── limitations.md
└── docker/
```

---

## 7. Analysis plan

### 7.1 Bulk RNA-seq quality control

**Inputs:** GDC STAR counts, sample sheet, clinical metadata.

**Checks:**

- library size and detected genes;
- fraction of reads in mitochondrial, ribosomal and haemoglobin genes;
- inter-sample correlation and PCA/MDS;
- known covariates (site, plate, sex, stage, purity);
- duplicated or mislabelled samples;
- normal/tumour balance by source site.

**Rules:**

- No sample is removed automatically. Every exclusion needs a written reason and
  a sensitivity analysis with the sample retained.
- Outlier detection uses robust distances (PCA/Mahalanobis) and is reviewed
  manually.
- QC output is a table, a MultiQC-style report and a decision log.

**Gate:** every retained sample has a documented QC decision; no unexplained
outlier removal.

### 7.2 Preprocessing and normalisation

- Filter genes with low counts using an explicit rule (e.g. ≥10 reads in ≥20% of
  samples), recorded in config.
- **DESeq2 median-of-ratios** for count-based differential expression.
- **TPM** for descriptive expression and signature scoring; `log2(TPM + 1)` and
  within-cohort z-scores.
- Variance-stabilising transform (VST) for PCA/heatmaps.
- Batch diagnostics: PVCA and PCA coloured by site/plate.
- Batch correction:
  - include source site in the DESeq2 design where estimable;
  - use `limma::removeBatchEffect` only for visualisation;
  - never batch-correct the primary count model in a way that removes the
    tumour/normal contrast.
- Tumour purity: ABSOLUTE estimate as covariate; ESTIMATE as sensitivity.

**Gate:** normalisation and batch choices documented; tumour/normal separation is
not an artefact of a single site.

### 7.3 Differential gene expression

**Primary model (DESeq2):**

```r
~ condition + sex + age + tumour_purity
```

If source site is estimable without collinearity:

```r
~ condition + sex + age + tumour_purity + source_site
```

**Primary contrast:** primary tumour vs solid tissue normal.

**Reporting:**

- shrunken log2 fold changes (`apeglm`);
- standard errors and 95% confidence intervals;
- base mean, raw p-value, BH FDR;
- independent filtering;
- sensitivity: edgeR and limma-voom on the same filtered matrix;
- concordance: rank correlation and overlap of top genes across methods.

**Pre-specified filters:**

- FDR < 0.05;
- |log2FC| ≥ 1 for the primary signature;
- exclude sex-chromosome genes, ribosomal protein genes, mitochondrial genes and
  haemoglobin genes from signature selection;
- report a sensitivity analysis that includes them.

**Gate:** at least two independent methods agree on the direction of the top
signal; no result depends on a single outlier.

### 7.4 Signature locking

The signature is a **frozen artifact**, not a notebook state.

- Select the top 100 upregulated and top 100 downregulated genes by shrunken
  log2FC, subject to the filters above.
- Collapse to unique gene symbols using the pinned annotation.
- Score:
  - per-sample z-score within cohort;
  - `score = mean(z_up) − mean(z_down)`;
  - gene weights and annotation version stored in JSON.
- Freeze:
  - gene list;
  - weights;
  - code commit;
  - data manifest hash;
  - date.
- No validation cohort is opened until the freeze file exists.

**Gate:** signature hash and gene list reviewed before validation.

### 7.5 Enrichment and pathway analysis

- **ORA** on up- and down-regulated genes separately.
- **GSEA preranked** on the shrunken log2FC vector.
- Collections: MSigDB Hallmark, Reactome, GO Biological Process.
- FDR < 0.05; report normalized enrichment score, leading-edge genes and set size.
- Reduce redundancy with Jaccard overlap and a representative-term rule.
- Optional pathway activity inference (decoupleR/PROGENy) as a sensitivity, not a
  replacement for GSEA.
- Report both “expected” and “unexpected” pathways; do not cherry-pick.

**Gate:** every reported pathway has a set size, FDR and leading-edge evidence.

### 7.6 Independent validation

**Tumour/normal validation — GSE10072:**

- RMA normalisation within the cohort.
- Probe-to-gene mapping with the pinned platform annotation.
- Apply the frozen signature score without refitting.
- AUC with DeLong 95% CI; permutation p-value; calibration plot.
- Compare against random gene sets of matched size and expression.
- Adjust for age, sex and smoking status if available.
- Report sample-level scores and a leave-one-out stability check.

**Survival validation — GSE72094 (exploratory):**

- Continuous signature score, no median dichotomisation.
- Cox model adjusted for age, sex and stage.
- Harrell C-index with bootstrap CI.
- Kaplan–Meier by pre-specified quantiles only as a descriptive figure.
- Clearly label as exploratory and underpowered for clinical claims.

**Gate:** the primary validation result is reported regardless of direction. A
failure to validate is a finding, not a reason to re-tune.

### 7.7 Single-cell RNA-seq

**Dataset:** GSE131907, primary tumour and normal lung samples.

**Pipeline:**

1. Load CellRanger matrices; retain sample and patient metadata.
2. QC: minimum genes/UMIs, maximum mitochondrial fraction, doublet detection
   with scDblFinder; thresholds adapted per sample and documented.
3. Normalise (`1e4` counts per cell, `log1p`), select 2,000 HVGs.
4. PCA (50 components), Harmony integration by patient.
5. Leiden clustering across resolutions; stability check.
6. Annotate with canonical markers and a reference-based label transfer
   sensitivity.
7. Malignant epithelial identification with CopyKAT/inferCNV and marker context.
8. Score the frozen bulk signature with `scanpy.tl.score_genes`; compare
   malignant vs normal epithelium and stromal/immune compartments.
9. Pseudobulk per patient for differential expression; never treat cells as
   independent replicates.
10. Composition analysis with scCODA or propeller, adjusted for patient.

**Gate:** cluster markers are biologically coherent; sign concordance between
bulk and single-cell scores is reported, not assumed.

### 7.8 Multi-omics integration

**Views:** RNA (top variable genes), methylation (top variable probes), CNV
(gene/arm level); mutations as an optional binary view.

**Method:** MOFA+ for unsupervised factor discovery.

- Match samples across views; document missingness.
- Scale each view; fit with fixed seed and 5-fold cross-validation.
- Report variance explained per factor and per view.
- Associate factors with stage, survival, purity and molecular subtype; FDR
  control.
- Test factor stability across folds.
- Optional supervised integration (DIABLO/mixOmics) only if a clear endpoint is
  pre-specified; do not add it just to increase model count.

**Gate:** factors are interpretable and stable; RNA-only signal is compared with
multi-omic signal.

### 7.9 DepMap and drug–target association

- LUAD cell lines only for the primary analysis.
- Candidate genes: frozen signature plus pathway leading-edge genes.
- Association: expression vs Chronos gene effect; report effect size, confidence
  interval and multiple-testing correction.
- Define selective dependency relative to the pan-cancer distribution.
- Map candidates to Open Targets/ChEMBL targets and approved/experimental drugs.
- Optional PRISM drug-sensitivity correlation for compounds targeting candidate
  genes.
- Adjust for lineage, expression range and CNV where relevant.
- Label all findings as **prioritisation hypotheses**, not mechanisms.

**Gate:** no causal language; every candidate has an explicit evidence chain.

### 7.10 Dashboard

**Stack:** Next.js App Router + TypeScript + Recharts, precomputed JSON. Plotly is
used for static scientific-report figures. The dashboard is deployable on Vercel
and reads only versioned artifacts.

**Pages:**

1. **Overview** — cohorts, QC, signature score, key numbers.
2. **Differential expression** — volcano, MA, heatmap, searchable table.
3. **Enrichment** — dot plots, pathway detail, leading-edge genes.
4. **Single-cell** — UMAP, markers, signature score, composition.
5. **Multi-omics** — MOFA factor variance, loadings, clinical associations.
6. **DepMap** — expression vs dependency, drug–target table.
7. **Reports & methods** — downloadable HTML, data versions, limitations.

**Rules:**

- No raw data upload; the dashboard reads versioned artifacts.
- Every figure has a caption, unit, cohort and sample size.
- Every table has a CSV download.
- The dashboard cannot be used to claim clinical validity.

### 7.11 Scientific report

Quarto report with:

- abstract, question and hypotheses;
- data sources and versions;
- methods with parameters;
- results with effect sizes and CIs;
- negative and unexpected findings;
- limitations and association/causality statement;
- reproducibility commands.

---

## 8. Statistical principles

1. **Pre-specify the primary contrast, filters and signature rule.**
2. **Control FDR** with Benjamini–Hochberg within each analysis family.
3. **Report effect sizes and 95% CIs**, not only p-values.
4. **Lock the signature before validation.** No iterative tuning on validation.
5. **Model confounding explicitly**: purity, site, age, sex, stage.
6. **Sensitivity analyses** for filters, methods, outliers and purity estimates.
7. **No dichotomisation** of continuous survival scores without a pre-specified
   reason.
8. **Cells are not replicates**; use pseudobulk for condition comparisons.
9. **Multiplicity across omics** is reported; exploratory findings are labelled.
10. **Calibration and discrimination** are reported for predictive scores.
11. **Missing data** are reported, not silently imputed.
12. **No causal claims** from observational or cell-line association.

---

## 9. Reproducibility and engineering

### Environments

- Python **3.12** (not 3.14; Bioconductor/Scanpy ecosystem compatibility) via
  `uv`.
- R **4.6.1** with `renv` lockfile and Bioconductor release pinned.
- Docker image with both environments for CI and dashboard.
- Snakemake DAG with per-rule conda/container directives where practical.

### Configuration

- `config/config.yaml`: thresholds, seeds, cohort names.
- `config/datasets.yaml`: URLs, releases, checksums, sample filters.
- No hard-coded paths outside config.
- Every stochastic step has a seed.

### Tests and CI

- `pytest` for Python modules and data contracts.
- `testthat` for R functions.
- Snapshot tests for small fixtures (not real patient data).
- `ruff`, `mypy` (or pyright), `pre-commit`.
- GitHub Actions: lint, unit tests, tiny end-to-end fixture run, Docker build.
- No CI job downloads full TCGA or GEO data; use miniature fixtures.

### Artifact versioning

- `data/manifests/*.json`: source, release, checksum, access date, license.
- `results/manifest.json`: code commit, config hash, data hashes, seeds.
- `signature_v1.json`: genes, weights, annotation version, freeze hash.
- Dashboard reads only artifacts whose manifest matches the deployed version.

### Documentation

- `docs/data_dictionary.md`
- `docs/data_licenses.md`
- `docs/methods.md`
- `docs/limitations.md`
- `docs/reproducibility.md`
- `docs/model_cards/signature_v1.md`
- `docs/model_cards/mofa_v1.md`
- `docs/acceptance.md`

---

## 10. Deliverables

| # | Deliverable | Definition of done |
|---|---|---|
| 1 | Bulk RNA-seq pipeline | QC, normalisation and DESeq2 run from a clean checkout |
| 2 | Differential expression report | Tables, volcano/MA, method concordance |
| 3 | Enrichment report | ORA + GSEA with leading edge and FDR |
| 4 | Frozen signature | Gene list, weights, hash, model card |
| 5 | Independent validation | GEO tumour/normal and exploratory survival results |
| 6 | Single-cell pipeline | QC, integration, annotation, signature localisation |
| 7 | Multi-omics integration | MOFA+ factors and clinical associations |
| 8 | DepMap module | Dependency and drug–target evidence tables |
| 9 | Dashboard | Six analysis pages + downloads, Dockerised |
| 10 | Scientific report | Quarto HTML/PDF with methods, results, limits |
| 11 | Engineering | Tests, CI, Docker, manifests, documentation |
| 12 | Portfolio kit | README, screenshots, demo script, social card |

---

## 11. Phases and timeline

| Phase | Duration | Work | Gate |
|---|---:|---|---|
| **P0 — Feasibility audit** | 2–3 days | TCGA/GEO/DepMap availability, sample counts, licenses, versions; go/no-go memo | **G0 passed** · [audit](phase0_data_audit.md) |
| **P1 — Foundation** | 2–3 days | Repo, uv/renv, Snakemake skeleton, config, manifests, CI | Clean fixture run |
| **P2 — Bulk QC** | 4–5 days | Sample QC, PCA, purity, batch diagnostics, exclusion log | G1: QC signed off |
| **P3 — Differential expression** | 5–6 days | DESeq2 primary, edgeR/limma sensitivity, figures | G2: DE concordance |
| **P4 — Enrichment** | 3–4 days | ORA, GSEA, pathway activity, redundancy | Pathway table complete |
| **P5 — Signature + validation** | 5–6 days | Freeze signature, GSE10072 validation, GSE72094 survival | G3: validation reported |
| **P6 — Single-cell** | 6–8 days | QC, Harmony, clusters, annotation, scoring, pseudobulk | G4: annotation review |
| **P7 — Multi-omics** | 6–8 days | MOFA+ views, factors, clinical associations, stability | G5: factor review |
| **P8 — DepMap / drugs** | 4–5 days | Dependency, selectivity, drug mapping | Evidence table |
| **P9 — Dashboard** | 6–8 days | Six pages, downloads, Docker, deployment | Demo end-to-end |
| **P10 — Report & polish** | 4–5 days | Quarto report, docs, acceptance, portfolio kit | G6: release |

**Total:** approximately **10–12 working weeks** full-time, or **12–14 weeks**
part-time. The order is intentional: no dashboard or deep learning until the
bulk signature and validation are defensible.

---

## 12. Acceptance criteria

1. Data manifest with source, release, checksum, access date and license for
   every dataset.
2. Bulk QC report with per-sample metrics and a written exclusion log.
3. Normalisation and batch strategy documented, with a sensitivity analysis.
4. DESeq2 primary result plus edgeR/limma concordance, effect sizes and FDR.
5. ORA and GSEA results with set sizes, FDR and leading-edge genes.
6. Signature frozen before validation, with genes, weights and hash.
7. Independent tumour/normal validation reported with AUC and 95% CI.
8. Survival analysis reported as exploratory, adjusted for stage/age/sex.
9. Single-cell QC, integration, annotation and signature localisation.
10. Multi-omics MOFA+ factors with variance explained and clinical associations.
11. DepMap dependency and drug–target evidence table with association language.
12. Dashboard with at least six pages and CSV/HTML exports.
13. Scientific report with methods, results, limitations and reproducibility.
14. Tests, CI, Docker and pinned environments.
15. No fabricated metrics; all displayed numbers trace to an artifact.
16. Clear distinction between association, dependency and causality.

---

## 13. Risks and mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| TCGA tumour purity confounds the signature | High | High | Include purity covariate; sensitivity with ESTIMATE; report epithelial-specific signal |
| Batch/site confounding | High | High | Model site; PVCA; sensitivity; no overcorrection |
| GEO platform mapping loses genes | Medium | Medium | Pin platform annotation; report mapped/unmapped genes |
| Signature does not validate | Medium | High | Report negative result; no re-tuning; diagnose biology vs platform |
| Single-cell integration overcorrects | Medium | Medium | Harmony vs scVI sensitivity; marker-based annotation; avoid removing biological signal |
| Multi-omics missing samples | High | Medium | Report matched n; complete-case primary; sensitivity |
| DepMap cell-line mismatch | Medium | Medium | Restrict to LUAD lineage; pan-cancer selectivity; no causal claims |
| Scope creep | High | High | Gates and non-goals; dashboard after validation |
| Compute/storage limits | Medium | Medium | Subset scRNA cells by pre-specified metadata; Parquet; Docker |
| Data license issue | Low | High | Open-tier only; license registry; no redistribution |

---

## 14. Open decisions

Phase 0 has settled the core choices:

1. **Case study:** LUAD confirmed — GO with conditions (see audit).
2. **Validation cohorts:** GSE10072 for tumour/normal; GSE72094 for exploratory
   survival; GSE68465 as sensitivity.
3. **Dashboard:** Next.js/Recharts selected, consistent with the portfolio stack
   and deployable on Vercel. Plotly is reserved for static report figures.
4. **Deployment:** Vercel for the dashboard; Docker for local reproducibility.
5. **Multi-omics scope:** RNA + methylation + CNV as the primary integration;
   mutations optional. Phase 0 found 491 patients with all four.
6. **Single-cell subset:** 26,087 cells selected with cell-type caps; raw UMI
   matrix is 409 MB, so compute is the constraint rather than download.
7. **Repository visibility:** private during development, public at release.
8. **DepMap licence:** 26Q3 is research-use only and cannot be redistributed
   without its terms. The public dependency layer uses **24Q4 (CC BY 4.0)**.

---

## 15. References and inspiration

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
- MOFA+ — Argelaguet et al., *Genome Biology* (2020)
- GSEA — Subramanian et al., *PNAS* (2005)
- Open Targets — <https://platform.opentargets.org/>
- Frontiers article on transcriptomic profiling after aneurysmal subarachnoid
  haemorrhage — methodological inspiration for bulk transcriptomic interpretation
- Archived single-cell RNA-seq clustering workflow — methodological inspiration
- PaintOmics 4 — multi-omics visualisation inspiration

Exact article DOIs and tool versions will be verified and pinned in Phase 0.
