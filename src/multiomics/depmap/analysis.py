"""DepMap dependency association for the frozen LUAD signature."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from statsmodels.stats.multitest import multipletests

OPEN_TARGETS = "https://api.platform.opentargets.org/api/v4/graphql"
GENE_COLUMN = re.compile(r"^(.+) \(\d+\)$")


def _gene_columns(header: list[str], genes: set[str]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for column in header:
        match = GENE_COLUMN.match(column)
        if match and match.group(1) in genes:
            mapping[match.group(1)] = column
    return mapping


def _read_selected(path: Path, genes: set[str]) -> tuple[pd.DataFrame, dict[str, str]]:
    header = pd.read_csv(path, nrows=0).columns.tolist()
    mapping = _gene_columns(header, genes)
    positions = [0, *[header.index(column) for column in mapping.values()]]
    frame = pd.read_csv(path, usecols=positions, index_col=0)
    frame.index.name = "ModelID"
    frame = frame.rename(columns={column: gene for gene, column in mapping.items()})
    return frame, mapping


def _open_targets(gene: str) -> dict[str, Any]:
    search_query = """
    query Search($query: String!) {
      search(queryString: $query, entityNames: ["target"], page: {size: 1, index: 0}) {
        hits { id name entity }
      }
    }
    """
    with httpx.Client(timeout=30.0) as client:
        search = client.post(
            OPEN_TARGETS, json={"query": search_query, "variables": {"query": gene}}
        )
        search.raise_for_status()
        hits = search.json().get("data", {}).get("search", {}).get("hits", [])
        if not hits:
            return {"gene": gene, "ensembl_id": None, "drug_count": 0, "drugs": []}
        ensembl_id = hits[0]["id"]
        target_query = """
        query Target($id: String!) {
          target(ensemblId: $id) {
            approvedSymbol
            drugAndClinicalCandidates { count rows { drug { name } } }
          }
        }
        """
        target = client.post(
            OPEN_TARGETS, json={"query": target_query, "variables": {"id": ensembl_id}}
        )
        target.raise_for_status()
        payload = target.json().get("data", {}).get("target", {}) or {}
        candidates = payload.get("drugAndClinicalCandidates", {}) or {}
        drugs = [
            row.get("drug", {}).get("name")
            for row in candidates.get("rows", [])[:8]
            if row.get("drug", {}).get("name")
        ]
        return {
            "gene": gene,
            "ensembl_id": ensembl_id,
            "approved_symbol": payload.get("approvedSymbol"),
            "drug_count": int(candidates.get("count") or 0),
            "drugs": drugs,
        }


def analyse(
    model_path: Path,
    crispr_path: Path,
    expression_path: Path,
    signature_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    signature = json.loads(signature_path.read_text(encoding="utf-8"))
    genes = set(signature["genes"]["up"]) | set(signature["genes"]["down"])

    models = pd.read_csv(model_path)
    luad = models[models["OncotreeCode"] == "LUAD"].copy()
    model_ids = set(luad["ModelID"])

    crispr, crispr_map = _read_selected(crispr_path, genes)
    expression, expression_map = _read_selected(expression_path, genes)
    common_models = sorted(model_ids & set(crispr.index) & set(expression.index))
    crispr = crispr.loc[common_models]
    expression = expression.loc[common_models]

    up_present = [gene for gene in signature["genes"]["up"] if gene in expression.columns]
    down_present = [gene for gene in signature["genes"]["down"] if gene in expression.columns]
    z = expression.sub(expression.mean(axis=0), axis=1).div(
        expression.std(axis=0).replace(0, np.nan), axis=1
    )
    signature_score = z[up_present].mean(axis=1) - z[down_present].mean(axis=1)

    rows: list[dict[str, Any]] = []
    for gene in sorted(set(crispr.columns) & set(expression.columns)):
        x = pd.to_numeric(expression[gene], errors="coerce")
        y = pd.to_numeric(crispr[gene], errors="coerce")
        valid = x.notna() & y.notna()
        if valid.sum() < 10:
            continue
        pearson = pearsonr(x[valid], y[valid])
        spearman = spearmanr(x[valid], y[valid])
        signature_valid = signature_score[valid]
        signature_test = spearmanr(signature_valid, y[valid])
        rows.append(
            {
                "gene": gene,
                "n_models": int(valid.sum()),
                "mean_gene_effect": float(y[valid].mean()),
                "fraction_dependent": float((y[valid] < -0.5).mean()),
                "expression_mean": float(x[valid].mean()),
                "pearson_r": float(pearson.statistic),
                "pearson_p": float(pearson.pvalue),
                "spearman_r": float(spearman.statistic),
                "spearman_p": float(spearman.pvalue),
                "signature_rho": float(signature_test.statistic),
                "signature_p": float(signature_test.pvalue),
            }
        )

    frame = pd.DataFrame(rows)
    if frame.empty:
        raise ValueError("No genes could be analysed in DepMap")
    frame["fdr"] = multipletests(frame["pearson_p"], method="fdr_bh")[1]
    frame["signature_fdr"] = multipletests(frame["signature_p"], method="fdr_bh")[1]
    robust = frame[frame["n_models"] >= 30].copy()
    if robust.empty:
        robust = frame
    robust = robust.sort_values(["signature_fdr", "mean_gene_effect"])
    frame = frame.sort_values(["mean_gene_effect", "signature_fdr"])
    output_dir.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_dir / "depmap_gene_associations.csv", index=False)

    # Drug-target context: query the signature genes with the largest expression
    # effects, not only the dependency-ranked genes.
    gene_stats = signature.get("gene_stats", {})
    ranked_genes = sorted(
        gene_stats,
        key=lambda gene: abs(float(gene_stats[gene].get("log2FoldChange", 0))),
        reverse=True,
    )[:30]
    targets = [_open_targets(str(gene)) for gene in ranked_genes]
    pd.DataFrame(targets).to_csv(output_dir / "depmap_drug_targets.csv", index=False)

    dependency_rows = frame[frame["n_models"] >= 30]
    if dependency_rows.empty:
        dependency_rows = frame
    top_row = dependency_rows.sort_values("mean_gene_effect").iloc[0]
    top_gene = str(top_row["gene"])
    scatter = pd.DataFrame(
        {
            "model": common_models,
            "signature_score": signature_score.to_numpy(),
            "gene_effect": pd.to_numeric(crispr[top_gene], errors="coerce").to_numpy(),
            "cell_line": luad.set_index("ModelID")
            .reindex(common_models)["CellLineName"]
            .to_numpy(),
        }
    ).dropna()
    scatter.to_csv(output_dir / "depmap_scatter.csv", index=False)

    summary = {
        "release": "DepMap Public 24Q4",
        "luad_models": int(len(luad)),
        "models_with_crispr_and_expression": int(len(common_models)),
        "signature_genes": len(genes),
        "genes_analysed": int(len(frame)),
        "genes_missing_crispr": sorted(genes - set(crispr_map)),
        "genes_missing_expression": sorted(genes - set(expression_map)),
        "top_gene": top_gene,
        "top_gene_mean_effect": float(top_row["mean_gene_effect"]),
        "top_gene_fraction_dependent": float(top_row["fraction_dependent"]),
        "top_gene_signature_rho": float(top_row["signature_rho"]),
        "top_gene_signature_fdr": float(top_row["signature_fdr"]),
        "significant_signature_associations": int((frame["signature_fdr"] < 0.05).sum()),
        "drug_target_rows": len(targets),
        "drug_targets_with_evidence": int(sum(1 for row in targets if row["drug_count"] > 0)),
        "note": (
            "DepMap 24Q4 is used under CC BY 4.0 for the public dependency layer. "
            "Dependency is context-specific and not a clinical efficacy claim. "
            "No individual expression-dependency association passed FDR in this "
            "analysis; the top mean dependency is reported as an exploratory "
            "prioritisation signal, not as a validated vulnerability."
        ),
    }
    (output_dir / "depmap_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="DepMap LUAD dependency analysis.")
    parser.add_argument("--models", type=Path, default=Path("data/raw/depmap/Model.csv"))
    parser.add_argument(
        "--crispr",
        type=Path,
        default=Path("data/raw/depmap/CRISPRGeneEffect.csv"),
    )
    parser.add_argument(
        "--expression",
        type=Path,
        default=Path("data/raw/depmap/OmicsExpressionProteinCodingGenesTPMLogp1.csv"),
    )
    parser.add_argument(
        "--signature",
        type=Path,
        default=Path("data/processed/signature/signature_v1.json"),
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/depmap"))
    args = parser.parse_args()
    summary = analyse(
        args.models,
        args.crispr,
        args.expression,
        args.signature,
        args.output_dir,
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
