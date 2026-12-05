# Contributing

This is a local-first scientific portfolio project. The runtime is Next.js/React/
TypeScript; the analysis pipeline is Python and R.

## Local checks

```bash
uv sync --extra analysis
uv run ruff check .
uv run mypy src
uv run pytest

cd dashboard
pnpm install
pnpm build
```

## Scientific rules

- Never tune on validation/test data.
- Freeze the signature before validation.
- Use FDR control and report effect sizes/confidence intervals.
- Do not treat cells as independent replicates.
- Keep association, dependency and causality separate.
- No fabricated metrics; every number needs an artifact.
- Research use only.

## Repository boundaries

- `src/multiomics` — Python analysis modules.
- `R/` — DESeq2 and Bioconductor code.
- `data/raw`, `data/processed` — gitignored.
- `dashboard/` — Next.js app and exported JSON.
- `docs/`, `reports/` — scientific documentation.
- `marketing/` — screenshots and launch assets.
