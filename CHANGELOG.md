# Changelog

## v1.0.0 — 2026-12-05

- Phase 0 LUAD feasibility audit: TCGA-LUAD, GSE10072, GSE72094, GSE131907,
  DepMap, Ensembl 116 and MSigDB 2026.2.Hs.
- Reproducible GDC downloader via the public TCGA S3 mirror with checksum checks.
- DESeq2 tumour–normal analysis on 557 samples and 23,663 tested genes.
- Frozen 200-gene signature with SHA-256.
- Independent GSE10072 validation: AUC 0.999 (0.994–1.000).
- Exploratory GSE72094 Cox model: C-index 0.699, HR 1.46.
- Hallmark/Reactome/GO ORA and GSEA.
- Single-cell GSE131907 subset: 26,087 cells, Harmony, 26 clusters, signature
  localisation.
- MOFA+ integration: 471 patients, 4 views, 8 factors.
- DepMap 24Q4 LUAD dependency analysis and Open Targets drug context.
- Next.js/Recharts dashboard with 8 routes, static JSON artifacts and Dockerfile.
- Scientific report, model cards, data dictionary, limitations and acceptance
  checklist.

## v0.1.0 — 2026-12-05

- Initial project plan, README and Phase 0 scaffold.
