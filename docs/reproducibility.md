# Reproducibility

## Environments

- Python **3.12** via `uv`; analysis extras include Scanpy, GSEApy, MOFA+, lifelines
  and scikit-learn.
- R **4.6.1** with Bioconductor DESeq2, edgeR, limma, apeglm and fgsea.
- Node **22** and pnpm **12** for the dashboard.
- Docker for the dashboard; local R/Python for the analysis.

```bash
uv sync --extra analysis
Rscript -e 'BiocManager::install(c("DESeq2","edgeR","limma","apeglm","fgsea"))'
cd dashboard && pnpm install
```

## Data download

```bash
uv run python -m multiomics.audit.phase0
uv run python -m multiomics.ingest.gdc --datasets rna,clinical
uv run python -m multiomics.ingest.gdc \
  --datasets methylation,mutation,copy_number,clinical \
  --manifest data/manifests/tcga_files_multiomics.json
```

The GDC downloader uses the public `tcga-2-open` S3 mirror first and falls back to
the GDC `/data` endpoint. Files are checksum-verified.

## Bulk pipeline

```bash
uv run python -m multiomics.bulk.clinical
uv run python -m multiomics.bulk.counts
Rscript R/deseq2.R \
  data/processed/tcga_luad/counts.tsv.gz \
  data/processed/tcga_luad/samples.csv \
  data/processed/tcga_luad
uv run python -m multiomics.bulk.signature
uv run python -m multiomics.bulk.enrichment
```

## Validation

```bash
uv run python -m multiomics.validation.gse10072
uv run python -m multiomics.validation.gse72094
```

## Single-cell

```bash
uv run python -m multiomics.singlecell.select
uv run python -m multiomics.singlecell.process
```

## Multi-omics and DepMap

```bash
uv run python -m multiomics.multiomics.build
uv run python -m multiomics.depmap.analysis
```

## Dashboard

```bash
uv run python -m multiomics.export_dashboard
cd dashboard
pnpm build
pnpm start -p 3000
```

## Seeds and versions

| Item | Value |
|---|---|
| Random seed | 42 |
| DESeq2 | 1.54.1 |
| R | 4.6.1 |
| Ensembl | 116 / GRCh38.p14 |
| MSigDB | 2026.2.Hs |
| DepMap | 24Q4 (public dependency layer) |
| GSE10072 | GPL96 |
| GSE72094 | GPL15048 |
| GSE131907 | GPL16791 |

The Phase 0 manifest is `data/manifests/phase0_audit.json`.
