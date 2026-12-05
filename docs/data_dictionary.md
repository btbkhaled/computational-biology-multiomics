# Data dictionary

All paths are relative to the repository root. Raw data are gitignored; small
processed summaries and dashboard JSON are versioned.

## TCGA-LUAD bulk

### `data/processed/tcga_luad/counts.tsv.gz`

| Column | Definition |
|---|---|
| `gene_id` | GENCODE/Ensembl gene identifier with version |
| `gene_name` | Gene symbol |
| `gene_type` | GENCODE biotype |
| `TCGA-…` | Unstranded STAR counts, one column per selected sample |

One primary tumour sample per patient and one solid tissue normal per patient were
selected deterministically by barcode order.

### `data/processed/tcga_luad/samples.csv`

| Column | Definition |
|---|---|
| `file_id` | GDC file UUID |
| `file_name` | GDC file name |
| `sample` | TCGA sample barcode |
| `patient` | TCGA patient barcode |
| `condition` | `tumor` or `normal` |
| `sample_type` | GDC sample type |
| `sex` | `female` / `male` |
| `age` | Age at diagnosis (years) |
| `vital_status` | `Alive` / `Dead` |
| `days_to_death` | Days from diagnosis to death, when available |
| `stage` | AJCC pathologic stage |
| `primary_diagnosis` | Histology |
| `tissue_source_site` | TCGA source-site code |

### `data/processed/tcga_luad/deseq2_results.tsv.gz`

| Column | Definition |
|---|---|
| `gene_id`, `gene_name` | Gene identifiers |
| `baseMean` | Mean normalised count |
| `log2FoldChange` | Shrunken tumour-vs-normal effect |
| `lfcSE` | Standard error |
| `pvalue`, `padj` | Raw and BH-adjusted p-values |

### `data/processed/signature/signature_v1.json`

| Field | Definition |
|---|---|
| `version` | Signature version |
| `signature_sha256` | Hash of the up/down gene lists |
| `genes.up`, `genes.down` | 100 protein-coding genes each |
| `gene_stats` | log2FC, FDR and baseMean for selected genes |
| `thresholds` | FDR, effect-size and size rules |
| `exclusions` | Sex/ribosomal/mitochondrial/haemoglobin filters |

### Validation JSON

`data/processed/validation/gse10072_validation.json`:

- `auc`, `auc_ci_low`, `auc_ci_high`
- `n_samples`, `n_tumour`, `n_normal`
- `genes_up_present`, `genes_down_present`
- `roc.fpr`, `roc.tpr`, `scores`

`data/processed/validation/gse72094_survival.json`:

- `c_index`, `hazard_ratio`, `hr_lower`, `hr_upper`, `p_value`
- `n_model`, `n_events`
- Cox covariates and limitations note.

## Single-cell

`data/processed/singlecell/`:

| File | Contents |
|---|---|
| `selected_cells.csv` | Pre-specified 26,087-cell subset and metadata |
| `scrna_summary.json` | QC, clusters, parameters, signature coverage |
| `umap.csv` | UMAP coordinates, sample, origin, cell type, cluster, score |
| `composition.csv` | Cell counts by origin and cell type |
| `signature_by_cell_type.csv` | Mean/median score and counts by compartment |
| `signature_pseudobulk.csv` | Mean score by sample, origin and cell type |

## Multi-omics

`data/processed/multiomics/`:

| File | Contents |
|---|---|
| `mofa_summary.json` | Samples, views, features, variance, associations |
| `mofa_variance.csv` | R² per factor and view |
| `mofa_top_loadings.csv` | Top absolute loading per factor and view |
| `mofa_factors.csv` | Factor scores with clinical traits |
| `mofa_associations.csv` | Factor–trait statistics and FDR |

## DepMap

`data/processed/depmap/`:

| File | Contents |
|---|---|
| `depmap_summary.json` | Release, LUAD models, genes, top dependency, FDR summary |
| `depmap_gene_associations.csv` | Gene effect, expression correlation, signature correlation, FDR |
| `depmap_scatter.csv` | Signature score vs Chronos gene effect for the top gene |
| `depmap_drug_targets.csv` | Open Targets drug counts/examples for top signature genes |

## Dashboard JSON

`dashboard/src/data/*.json` are exported, presentation-ready copies of the above.
They contain no raw patient-level data. `dashboard/public/data/phase0_audit.json`
is the Phase 0 manifest.
