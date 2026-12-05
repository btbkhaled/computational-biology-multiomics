# Phase 0 — LUAD data feasibility audit

**Decision: GO for LUAD**, with three explicit conditions:

1. resolve censoring times for alive TCGA patients from the clinical supplement;
2. obtain DepMap 26Q3 files through the portal after accepting its terms;
3. finalise RNA sample selection and platform probe mapping in Phase 1.

**Audit date:** 5 December 2026  
**Manifest:** [`data/manifests/phase0_audit.json`](../data/manifests/phase0_audit.json)  
**Reproduce:** `uv run python -m multiomics.audit.phase0`

---

## 1. Why this audit matters

The project depends on public data that are large, heterogeneous and versioned.
Before writing a single model, Phase 0 verifies that:

- the discovery cohort has enough tumour and normal samples;
- an independent tumour/normal validation cohort exists;
- survival annotation is usable, or can be made usable;
- a matched multi-omics subset is large enough;
- single-cell data are downloadable and not prohibitively large;
- DepMap, Ensembl and MSigDB versions can be pinned;
- no controlled-access data are required.

This is a feasibility gate, not a results section.

---

## 2. TCGA-LUAD discovery snapshot

Source: GDC API, project `TCGA-LUAD`, accessed 5 December 2026.

| Metric | Value |
|---|---:|
| Cases | **585** |
| Total files in project | 36,740 |
| Total project storage (all raw/derived files) | 349.9 TB |
| Selected open data for this project | **12.46 GB** |
| RNA-seq gene-expression files | **601** |
| RNA-seq workflow | STAR – Counts (601/601) |
| RNA-seq patients | 518 |
| Primary tumour RNA samples | **540** |
| Solid tissue normal RNA samples | **59** |
| Recurrent tumour RNA samples | 2 |
| Paired tumour/normal RNA patients | **58** |
| Tumour-only RNA patients | 457 |
| Normal-only RNA patients | 1 |

The 540 primary-tumour files come from 518 patients: a minority of patients have
more than one tumour aliquot. Phase 1 will define a deterministic one-sample-per-
patient rule (or retain duplicates with a patient random effect in sensitivity).

### Sample-type counts

| Assay | Primary tumour | Solid tissue normal | Recurrent | Files |
|---|---:|---:|---:|---:|
| RNA-seq (STAR counts) | 540 | 59 | 2 | 601 |
| Methylation (450K beta) | 652 | 56 | 2 | 710 |
| Masked somatic mutation | 612 associations | 157 associations | 2 associations | 618 |
| Gene-level CNV (ASCAT3) | 503 | 100 | 0 | 503 |

Mutation and CNV counts are **sample associations**, because files can contain
more than one sample. They are not file counts.

### Multi-omics overlap

Patient barcodes derived from TCGA sample IDs:

| Combination | Patients |
|---|---:|
| RNA + methylation | 516 |
| RNA + methylation + CNV | 500 |
| RNA + methylation + mutation + CNV | **491** |

The primary multi-omics analysis set is therefore approximately **491 patients**
before QC and matched-feature filtering. This is sufficient for MOFA+.

### Clinical coverage

| Field | Value |
|---|---:|
| Cases with vital status | 522 / 585 |
| Alive | 334 |
| Dead | 188 |
| Missing vital status | 63 |
| Dead with `days_to_death` | 184 |
| Stage available | 514 / 585 |
| Stage missing | 71 / 585 |
| Diagnosis-level follow-up available | 17 / 585 |
| Clinical supplement files | 623 (0.02 GB) |

**Caveat:** the case API exposes death days for deceased patients, but censoring
times for alive patients are sparse at diagnosis level. Phase 1 must parse the
GDC clinical supplement XML or use TCGAbiolinks before any survival model. The
survival endpoint remains **exploratory**.

---

## 3. Independent validation cohorts

| Accession | Role | Samples | Platform | PMID |
|---|---|---:|---|---|
| **GSE10072** | Tumour/normal validation | **107** | GPL96 (HG-U133A) | 18297132 |
| **GSE72094** | Survival validation | **442** | GPL15048 | 26477306 |
| **GSE68465** | Survival sensitivity | **462** (442 LUAD in publication) | GPL96 | 18641660 |
| **GSE131907** | Single-cell RNA-seq | **58** | GPL16791 | 32385277, 40517220 |

### GSE10072 composition

Parsed from the series-matrix header:

- **58** lung adenocarcinoma samples
- **49** normal lung samples
- **33** patients with both tumour and normal
- 107 total samples
- Series matrix: 13.0 MB, SHA-256
  `68fc224d6c23b1802ddc2223a0433c8cf25f11cdb9606e33736f4a0c098496af`

This is the primary independent tumour/normal validation cohort. It is not used
to select genes or tune the signature.

### GSE131907 single-cell inventory

The series contains 208,506 cells from 58 samples / 44 patients. Supplementary
files verified by HTTP HEAD:

| File | Size |
|---|---:|
| Raw UMI matrix (`.txt.gz`) | 408.7 MB |
| Raw UMI matrix (`.rds.gz`) | 633.5 MB |
| Normalised log2 TPM matrix (`.txt.gz`) | 3.07 GB |
| Normalised log2 TPM matrix (`.rds.gz`) | 865.8 MB |
| Cell annotation (`.txt.gz`) | 1.9 MB |
| Feature summary (`.xlsx`) | 19.5 KB |

The raw UMI matrix is manageable locally. The project will use the raw counts,
not the pre-normalised matrix, for Scanpy QC.

---

## 4. Annotation and dependency resources

| Resource | Pinned version | Evidence |
|---|---|---|
| Ensembl | **release 116**, GRCh38.p14 | REST `info/software` and `info/assembly` |
| MSigDB | **2026.2.Hs** | Release directory; Hallmark GMT HTTP 200 |
| DepMap | **Public 26Q3** audited (2026-09-30) · **24Q4** used for public dependency layer | No-captcha catalogue / figshare |
| Open Targets | 26.09 (configured) | Platform release notes |
| ChEMBL | 37 (configured) | Open Targets source table |

DepMap file checksums are frozen in the manifest:

| File | MD5 |
|---|---|
| `Model.csv` | `a7423dbf345fcf5a822ab5fc7e854e5c` |
| `CRISPRGeneEffect.csv` | `a0a87b48137996f620437604b8c2eb79` |
| `CRISPRGeneDependency.csv` | `2c55c5a3e7ad07b7361e57a0e8cfb155` |
| `OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv` | `b45585365eb9580bcf4618791ea87f76` |

**Condition:** the no-captcha endpoint publishes metadata and checksums but not
download URLs for the current release. `Model.csv` must be downloaded through
the DepMap portal after accepting its terms. For the public dashboard, the
analysis uses **DepMap 24Q4** under CC BY 4.0; 26Q3 remains the audited current
release and is not redistributed.

---

## 5. Storage and compute estimate

| Item | Estimate |
|---|---:|
| Selected TCGA open data | **12.46 GB** |
| GSE10072 series matrix | 13 MB |
| GSE131907 raw UMI matrix | **409 MB** |
| GSE131907 annotation | 2 MB |
| Working space for derived matrices, intermediates and reports | 30–60 GB |
| Local free disk at audit | 150 GB |

This fits comfortably on the local machine. Docker images and R/Bioconductor
packages will be the larger practical constraint, not the data.

---

## 6. Risks confirmed or reduced by the audit

| Risk | Status | Action |
|---|---|---|
| No independent tumour/normal cohort | **Reduced** | GSE10072 has 58 tumour / 49 normal / 33 paired |
| Too few paired TCGA normals | **Reduced** | 58 paired RNA patients; adequate for a tumour/normal signature |
| No matched multi-omics subset | **Reduced** | 491 patients with RNA + methylation + mutation + CNV |
| Survival annotation unusable | **Open** | 184 deaths with death days; alive censoring requires clinical supplement |
| Stage missingness | **Open** | 71/585 missing stage; report complete-case and multiple-imputation sensitivity |
| scRNA data too large | **Reduced** | 409 MB raw UMI matrix; 208,506 cells |
| DepMap download automation | **Open** | Portal terms and verification required for 26Q3 |
| Platform probe mapping | **Open** | GPL96/GPL15048 annotation must be pinned in Phase 1 |
| Batch confounding | **Open** | TCGA site/source metadata to be audited in Phase 2 |
| Data licence | **Reduced** | Open-tier only; see [`data_licenses.md`](data_licenses.md) |

---

## 7. Decision

### GO for LUAD

The discovery, validation, single-cell and multi-omics layers are all feasible.
The scientific question is answerable with public data, and the cohort sizes are
large enough for the planned analyses.

The GO is **conditional** on:

1. **Clinical supplement harmonisation** before survival analysis.
2. **DepMap 26Q3 portal download** before dependency analysis.
3. **Pinned platform annotations and deterministic sample selection** before
   differential expression.

No NO-GO criterion was triggered.

---

## 8. Phase 1 hand-off

Phase 1 will:

1. create the repository skeleton, `uv`/`renv` environments and CI;
2. download the selected TCGA files through a scripted, checksummed manifest;
3. download GSE10072, GSE72094 and GSE131907 with documented accession rules;
4. build the clinical harmonisation table, including censoring times;
5. pin GPL96/GPL15048 probe-to-gene mappings and GENCODE release 116;
6. implement deterministic one-sample-per-patient selection;
7. run a miniature end-to-end fixture through QC and DESeq2 before scaling.

The Phase 1 gate is a clean fixture run and a signed-off sample sheet — not a
biological result.
