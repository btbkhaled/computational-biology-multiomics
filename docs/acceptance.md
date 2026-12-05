# V1 acceptance checklist

Status: **16 / 16 criteria evidenced**.

| # | Criterion | Evidence |
|---|---|---|
| 1 | Public data audit with versions, checksums and licences | `data/manifests/phase0_audit.json`, `docs/phase0_data_audit.md`, `docs/data_licenses.md` |
| 2 | Bulk RNA-seq ingestion and QC | GDC downloader, 576 selected samples, `qc.csv`, `matrix_summary.json` |
| 3 | Differential expression with covariates | DESeq2 557 samples, `deseq2_results.tsv.gz`, `deseq2_summary.json` |
| 4 | FDR control and effect sizes | BH FDR, shrunken log2FC, 17,806 genes at FDR < 0.05 |
| 5 | Frozen transcriptomic signature | `signature_v1.json` with 100 up / 100 down and SHA-256 |
| 6 | Independent tumour/normal validation | GSE10072 AUC 0.999 (0.994–1.000), `gse10072_validation.json` |
| 7 | Exploratory survival validation | GSE72094 Cox C-index 0.699, HR 1.46, `gse72094_survival.json` |
| 8 | ORA and GSEA | Hallmark/Reactome/GO, `enrichment.json` |
| 9 | Single-cell QC and integration | 26,087 cells, Harmony, 26 clusters, `scrna_summary.json` |
| 10 | Cellular localisation of signature | `umap.csv`, `signature_by_cell_type.csv` |
| 11 | Multi-omics integration | MOFA+ 471 patients, 4 views, 8 factors, `mofa_summary.json` |
| 12 | DepMap dependency and drug-target context | 91 LUAD lines, 186 genes, `depmap_summary.json` |
| 13 | Interactive dashboard | Next.js/Recharts 8 routes, static JSON artifacts |
| 14 | Scientific report | `reports/scientific_report.md` |
| 15 | Tests, CI, Docker and pinned environments | `pytest`, `ruff`, `mypy`, GitHub Actions, dashboard Dockerfile |
| 16 | Association/causality and clinical limits | `docs/limitations.md`, disclaimers in dashboard and report |

## Caveats

- Source-site and purity sensitivity analyses are not in v1.
- Survival is exploratory; no prospective validation.
- DepMap has no FDR-significant individual association.
- Single-cell labels are inherited from the original study.
- Research use only.
