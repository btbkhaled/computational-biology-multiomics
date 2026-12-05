"""Export compact JSON artifacts for the Next.js dashboard."""

from __future__ import annotations

import ast
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data" / "processed"
DASHBOARD_DATA = ROOT / "dashboard" / "src" / "data"
DASHBOARD_PUBLIC = ROOT / "dashboard" / "public" / "data"


def _load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _sig_genes(signature: dict[str, Any]) -> dict[str, Any]:
    return {
        "version": signature.get("version", "signature_v1"),
        "sha256": signature.get("signature_sha256", ""),
        "up": signature.get("genes", {}).get("up", []),
        "down": signature.get("genes", {}).get("down", []),
    }


def export_overview() -> dict[str, Any]:
    matrix = _load_json(PROCESSED / "tcga_luad" / "matrix_summary.json", {})
    deseq = _load_json(PROCESSED / "tcga_luad" / "deseq2_summary.json", {})
    signature = _load_json(PROCESSED / "signature" / "signature_v1.json", {})
    validation = _load_json(PROCESSED / "validation" / "gse10072_validation.json", {})
    enrichment = _load_json(PROCESSED / "enrichment" / "enrichment.json", {})
    singlecell = _load_json(PROCESSED / "singlecell" / "scrna_summary.json", {})
    multiomics = _load_json(PROCESSED / "multiomics" / "mofa_summary.json", {})
    depmap = _load_json(PROCESSED / "depmap" / "depmap_summary.json", {})
    survival = _load_json(PROCESSED / "validation" / "gse72094_survival.json", {})

    hallmark = enrichment.get("collections", {}).get("hallmark", {})
    gsea = hallmark.get("gsea", [])
    top_term = gsea[0]["term"].replace("_", " ") if gsea else "—"
    variance_by_view = multiomics.get("variance_by_view", {})
    variance_pct = (
        float(sum(variance_by_view.values()) / len(variance_by_view) * 100)
        if variance_by_view
        else multiomics.get("variance_pct", 0)
    )
    return {
        "generated_at": datetime.now(UTC).isoformat(),
        "cohort": {
            "patients": 585,
            "rna_samples": matrix.get("samples", 0),
            "tumor": matrix.get("tumour_samples", 0),
            "normal": matrix.get("normal_samples", 0),
            "paired": 58,
            "multiomics": multiomics.get("samples", 0),
            "validation": validation.get("n_samples", 0),
            "singlecell_cells": singlecell.get("cells_after_qc", 0),
        },
        "signature": {
            "version": signature.get("version", "signature_v1"),
            "n_up": len(signature.get("genes", {}).get("up", [])),
            "n_down": len(signature.get("genes", {}).get("down", [])),
            "auc": validation.get("auc", 0),
            "ci_low": validation.get("auc_ci_low", 0),
            "ci_high": validation.get("auc_ci_high", 0),
            "score_difference": validation.get("score_difference", 0),
            "genes_up_present": validation.get("genes_up_present", 0),
            "genes_down_present": validation.get("genes_down_present", 0),
        },
        "de": {
            "tested": deseq.get("n_genes_tested", 0),
            "significant": deseq.get("n_significant_fdr_0_05", 0),
            "up": deseq.get("n_up_fdr_0_05_abs_lfc_1", 0),
            "down": deseq.get("n_down_fdr_0_05_abs_lfc_1", 0),
        },
        "enrichment": {
            "hallmark_terms": len(gsea),
            "top_term": top_term,
            "top_nes": gsea[0]["nes"] if gsea else 0,
        },
        "singlecell": {
            "cells": singlecell.get("cells_after_qc", 0),
            "cell_types": len(singlecell.get("cell_types", {})),
            "samples": singlecell.get("samples", 0),
        },
        "multiomics": {
            "samples": multiomics.get("samples", 0),
            "factors": multiomics.get("factors", 0),
            "variance": variance_pct,
        },
        "depmap": {
            "models": depmap.get("luad_models", 0),
            "genes": depmap.get("genes_analysed", 0),
            "top_gene": depmap.get("top_gene", "—"),
            "top_effect": depmap.get("top_gene_mean_effect", 0),
        },
        "survival": {
            "cohort": survival.get("cohort", "GSE72094"),
            "c_index": survival.get("c_index", 0),
            "hazard_ratio": survival.get("hazard_ratio", 0),
            "p_value": survival.get("p_value", 1),
            "n_model": survival.get("n_model", 0),
            "n_events": survival.get("n_events", 0),
        },
        "roc": [
            {"fpr": float(fpr), "tpr": float(tpr)}
            for fpr, tpr in zip(
                validation.get("roc", {}).get("fpr", []),
                validation.get("roc", {}).get("tpr", []),
                strict=False,
            )
        ],
    }


def export_de() -> dict[str, Any]:
    results = pd.read_csv(PROCESSED / "tcga_luad" / "deseq2_results.tsv.gz", sep="\t")
    summary = _load_json(PROCESSED / "tcga_luad" / "deseq2_summary.json", {})
    signature = _load_json(PROCESSED / "signature" / "signature_v1.json", {})
    results = results.dropna(subset=["gene_name", "log2FoldChange", "padj"])
    results["neg_log10_padj"] = -np.log10(results["padj"].clip(lower=1e-300))
    results["direction"] = np.where(
        (results["padj"] < 0.05) & (results["log2FoldChange"] >= 1),
        "up",
        np.where((results["padj"] < 0.05) & (results["log2FoldChange"] <= -1), "down", "ns"),
    )
    significant = results[results["direction"] != "ns"]
    nonsignificant = results[results["direction"] == "ns"]
    volcano = pd.concat(
        [
            significant.sort_values("neg_log10_padj", ascending=False).head(3000),
            nonsignificant.sample(min(1000, len(nonsignificant)), random_state=42),
        ]
    )
    volcano = volcano.sort_values("neg_log10_padj", ascending=False)
    top_up = (
        results[results["direction"] == "up"]
        .sort_values("log2FoldChange", ascending=False)
        .head(20)
    )
    top_down = results[results["direction"] == "down"].sort_values("log2FoldChange").head(20)

    def gene_rows(frame: pd.DataFrame) -> list[dict[str, Any]]:
        return [
            {
                "gene": row["gene_name"],
                "log2FoldChange": float(row["log2FoldChange"]),
                "padj": float(row["padj"]),
                "baseMean": float(row["baseMean"]),
            }
            for _, row in frame.iterrows()
        ]

    return {
        "summary": {
            "samples": summary.get("n_samples", 0),
            "tumor": summary.get("n_tumour", 0),
            "normal": summary.get("n_normal", 0),
            "genes_tested": summary.get("n_genes_tested", 0),
            "significant": summary.get("n_significant_fdr_0_05", 0),
            "up": summary.get("n_up_fdr_0_05_abs_lfc_1", 0),
            "down": summary.get("n_down_fdr_0_05_abs_lfc_1", 0),
        },
        "volcano": [
            {
                "gene": row["gene_name"],
                "log2FoldChange": float(row["log2FoldChange"]),
                "negLog10Padj": float(row["neg_log10_padj"]),
                "direction": row["direction"],
            }
            for _, row in volcano.iterrows()
        ],
        "top_up": gene_rows(top_up),
        "top_down": gene_rows(top_down),
        "signature": _sig_genes(signature),
    }


def export_enrichment() -> dict[str, Any]:
    data = _load_json(PROCESSED / "enrichment" / "enrichment.json", {})
    collections = data.get("collections", {})
    for collection in collections.values():
        collection["ora_up"] = collection.get("ora_up", [])[:30]
        collection["ora_down"] = collection.get("ora_down", [])[:30]
        collection["gsea"] = collection.get("gsea", [])[:30]
    return {
        "n_up": data.get("n_up", 0),
        "n_down": data.get("n_down", 0),
        "collections": collections,
    }


def export_singlecell() -> dict[str, Any]:
    summary = _load_json(PROCESSED / "singlecell" / "scrna_summary.json", {})
    summary = {
        "cells_input": summary.get("cells_input", 0),
        "genes_input": summary.get("genes_input", 0),
        "cells_after_qc": summary.get("cells_after_qc", 0),
        "genes_after_qc": summary.get("genes_after_qc", 0),
        "samples": summary.get("samples", 0),
        "clusters": summary.get("clusters", 0),
        "signature_up_present": summary.get("signature_up_present", 0),
        "signature_down_present": summary.get("signature_down_present", 0),
    }
    umap_path = PROCESSED / "singlecell" / "umap.csv"
    composition_path = PROCESSED / "singlecell" / "composition.csv"
    signature_path = PROCESSED / "singlecell" / "signature_by_cell_type.csv"
    if not umap_path.exists():
        return {"summary": summary, "umap": [], "composition": [], "signature_by_cell_type": []}
    umap = pd.read_csv(umap_path)
    # Keep the dashboard responsive while preserving rare cell types.
    sampled = []
    for _, group in umap.groupby("cell_type"):
        sampled.append(group.sample(min(len(group), 900), random_state=42))
    umap = pd.concat(sampled).sample(frac=1.0, random_state=42)
    composition = pd.read_csv(composition_path)
    composition = (
        composition.pivot_table(
            index="Cell_type", columns="Sample_Origin", values="cells", fill_value=0
        )
        .reset_index()
        .rename(columns={"Cell_type": "cellType", "tLung": "tumor", "nLung": "normal"})
    )
    signature = pd.read_csv(signature_path)
    signature = signature.pivot_table(
        index="Cell_type",
        columns="Sample_Origin",
        values=["mean", "count"],
        fill_value=0,
    )
    signature_rows = []
    for cell_type in signature.index:
        signature_rows.append(
            {
                "cellType": cell_type,
                "tumor": float(signature.loc[cell_type, ("mean", "tLung")]),
                "normal": float(signature.loc[cell_type, ("mean", "nLung")]),
                "tumorN": int(signature.loc[cell_type, ("count", "tLung")]),
                "normalN": int(signature.loc[cell_type, ("count", "nLung")]),
            }
        )
    return {
        "summary": summary,
        "umap": [
            {
                "x": float(row["umap_1"]),
                "y": float(row["umap_2"]),
                "cellType": row["cell_type"],
                "origin": row["origin"],
                "score": float(row["signature_score"]),
            }
            for _, row in umap.iterrows()
        ],
        "composition": composition.to_dict(orient="records"),
        "signature_by_cell_type": signature_rows,
    }


def export_multiomics() -> dict[str, Any]:
    summary = _load_json(PROCESSED / "multiomics" / "mofa_summary.json", {})
    summary = {
        "samples": summary.get("samples", 0),
        "views": summary.get("views", 0),
        "factors": summary.get("factors", 0),
        "variance": summary.get("variance_pct", 0),
        "variance_pct": summary.get("variance_pct", 0),
    }
    variance_path = PROCESSED / "multiomics" / "mofa_variance.csv"
    loadings_path = PROCESSED / "multiomics" / "mofa_top_loadings.csv"
    associations_path = PROCESSED / "multiomics" / "mofa_associations.csv"
    if not variance_path.exists():
        return {"summary": summary, "variance": [], "loadings": [], "associations": []}
    variance = pd.read_csv(variance_path)
    by_view = variance.groupby("view")["r2"].sum().reset_index(name="value")
    loadings = pd.read_csv(loadings_path)
    loadings = loadings.groupby("view", group_keys=False).head(4)
    associations = pd.read_csv(associations_path).head(20)
    summary["variance_pct"] = float(by_view["value"].mean() * 100)
    summary["variance"] = summary["variance_pct"]
    return {
        "summary": summary,
        "variance": by_view.rename(columns={"view": "name"}).to_dict(orient="records"),
        "loadings": loadings.to_dict(orient="records"),
        "associations": associations.to_dict(orient="records"),
    }


def _parse_drugs(value: Any) -> list[str]:
    if isinstance(value, list):
        return value
    if not isinstance(value, str) or not value.strip():
        return []
    try:
        parsed = ast.literal_eval(value)
        return [str(item) for item in parsed] if isinstance(parsed, list) else [str(parsed)]
    except (ValueError, SyntaxError):
        return [part.strip() for part in value.split("|") if part.strip()]


def export_depmap() -> dict[str, Any]:
    summary = _load_json(PROCESSED / "depmap" / "depmap_summary.json", {})
    summary["models_with_data"] = summary.get("models_with_crispr_and_expression", 0)
    summary["genes"] = summary.get("genes_analysed", 0)
    summary["top_effect"] = summary.get("top_gene_mean_effect", 0)
    scatter_path = PROCESSED / "depmap" / "depmap_scatter.csv"
    genes_path = PROCESSED / "depmap" / "depmap_gene_associations.csv"
    targets_path = PROCESSED / "depmap" / "depmap_drug_targets.csv"
    if not scatter_path.exists():
        return {"summary": summary, "scatter": [], "genes": [], "drug_targets": []}
    scatter = pd.read_csv(scatter_path)
    genes = pd.read_csv(genes_path)
    genes = (
        genes[genes["n_models"] >= 20].sort_values(["mean_gene_effect", "signature_fdr"]).head(30)
    )
    targets = pd.read_csv(targets_path)
    targets = targets[targets["drug_count"] > 0].head(12)
    targets["drugs"] = targets["drugs"].map(_parse_drugs)
    return {
        "summary": summary,
        "scatter": [
            {
                "signatureScore": float(row["signature_score"]),
                "geneEffect": float(row["gene_effect"]),
                "cellLine": row["cell_line"],
                "model": row["model"],
            }
            for _, row in scatter.iterrows()
        ],
        "genes": genes.to_dict(orient="records"),
        "drug_targets": targets.to_dict(orient="records"),
    }


def main() -> None:
    DASHBOARD_DATA.mkdir(parents=True, exist_ok=True)
    DASHBOARD_PUBLIC.mkdir(parents=True, exist_ok=True)
    payloads = {
        "overview.json": export_overview(),
        "differential_expression.json": export_de(),
        "enrichment.json": export_enrichment(),
        "singlecell.json": export_singlecell(),
        "multiomics.json": export_multiomics(),
        "depmap.json": export_depmap(),
    }
    for filename, payload in payloads.items():
        (DASHBOARD_DATA / filename).write_text(
            json.dumps(payload, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"wrote {filename}")
    manifest = ROOT / "data" / "manifests" / "phase0_audit.json"
    if manifest.exists():
        shutil.copy2(manifest, DASHBOARD_PUBLIC / "phase0_audit.json")
        print("copied phase0_audit.json")


if __name__ == "__main__":
    main()
