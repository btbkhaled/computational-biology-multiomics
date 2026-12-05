"""ORA and GSEA enrichment for the TCGA-LUAD differential-expression result."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

import gseapy as gp
import pandas as pd
from scipy.stats import hypergeom
from statsmodels.stats.multitest import multipletests

COLLECTIONS = {
    "hallmark": "h.all.v2026.2.Hs.symbols.gmt",
    "reactome": "c2.cp.reactome.v2026.2.Hs.symbols.gmt",
    "go_bp": "c5.go.bp.v2026.2.Hs.symbols.gmt",
}


def read_gmt(path: Path) -> dict[str, list[str]]:
    gene_sets: dict[str, list[str]] = {}
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3:
                continue
            gene_sets[parts[0]] = [gene.strip().upper() for gene in parts[2:] if gene.strip()]
    return gene_sets


def ora(
    query: set[str],
    background: set[str],
    gene_sets: dict[str, list[str]],
    *,
    min_size: int = 10,
    max_size: int = 500,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    universe = background
    for term, genes in gene_sets.items():
        members = set(genes) & universe
        if len(members) < min_size or len(members) > max_size:
            continue
        overlap = query & members
        if not overlap:
            continue
        p_value = float(hypergeom.sf(len(overlap) - 1, len(universe), len(members), len(query)))
        rows.append(
            {
                "term": term,
                "overlap": len(overlap),
                "set_size": len(members),
                "query_size": len(query),
                "p_value": p_value,
                "genes": sorted(overlap)[:50],
            }
        )
    if not rows:
        return []
    adjusted = multipletests([row["p_value"] for row in rows], method="fdr_bh")[1]
    for row, fdr in zip(rows, adjusted, strict=True):
        row["fdr"] = float(fdr)
    return sorted(rows, key=lambda row: (row["fdr"], row["p_value"]))


def gsea(
    ranking: pd.DataFrame,
    gene_sets: dict[str, list[str]],
    *,
    seed: int = 42,
) -> list[dict[str, Any]]:
    if ranking.empty:
        return []
    with tempfile.TemporaryDirectory() as temporary:
        result = gp.prerank(
            rnk=ranking,
            gene_sets=gene_sets,
            outdir=temporary,
            permutation_num=1000,
            seed=seed,
            threads=8,
            min_size=15,
            max_size=500,
            verbose=False,
        )
    frame = result.res2d.copy()
    frame.columns = [str(column).strip() for column in frame.columns]
    rename = {
        "Term": "term",
        "ES": "es",
        "NES": "nes",
        "NOM p-val": "nominal_p",
        "FDR q-val": "fdr",
        "Lead_genes": "leading_edge",
        "Tag %": "tag_percent",
        "Gene %": "gene_percent",
    }
    frame = frame.rename(columns=rename)
    keep = [
        column
        for column in ["term", "es", "nes", "nominal_p", "fdr", "leading_edge"]
        if column in frame
    ]
    frame = frame[keep]
    for column in ["es", "nes", "nominal_p", "fdr"]:
        if column in frame:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame.dropna(subset=["fdr"]).sort_values("fdr")
    return frame.head(50).to_dict(orient="records")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ORA and GSEA.")
    parser.add_argument(
        "--results",
        type=Path,
        default=Path("data/processed/tcga_luad/deseq2_results.tsv.gz"),
    )
    parser.add_argument("--gmt-dir", type=Path, default=Path("data/raw/msigdb"))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/enrichment/enrichment.json"),
    )
    args = parser.parse_args()

    results = pd.read_csv(args.results, sep="\t")
    results = results.dropna(subset=["gene_name", "log2FoldChange", "padj"])
    results["gene_name"] = results["gene_name"].astype(str).str.upper()
    results = results.drop_duplicates("gene_name")
    background = set(results.loc[results["baseMean"] > 0, "gene_name"])
    significant = results[(results["padj"] < 0.05) & (results["log2FoldChange"].abs() >= 1)]
    up = set(significant.loc[significant["log2FoldChange"] > 0, "gene_name"])
    down = set(significant.loc[significant["log2FoldChange"] < 0, "gene_name"])

    ranking = (
        results[["gene_name", "log2FoldChange"]]
        .dropna()
        .sort_values("log2FoldChange", ascending=False)
        .rename(columns={"gene_name": "gene", "log2FoldChange": "score"})
    )

    payload: dict[str, Any] = {
        "n_background": len(background),
        "n_up": len(up),
        "n_down": len(down),
        "collections": {},
    }
    for name, filename in COLLECTIONS.items():
        gene_sets = read_gmt(args.gmt_dir / filename)
        payload["collections"][name] = {
            "gene_sets": len(gene_sets),
            "ora_up": ora(up, background, gene_sets),
            "ora_down": ora(down, background, gene_sets),
            "gsea": gsea(ranking, gene_sets),
        }
        print(
            f"{name}: {len(gene_sets)} sets; "
            f"{len(payload['collections'][name]['ora_up'])} ORA up; "
            f"{len(payload['collections'][name]['gsea'])} GSEA terms"
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
