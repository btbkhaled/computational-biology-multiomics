"""Validate the frozen signature in the independent GSE10072 cohort."""

from __future__ import annotations

import argparse
import gzip
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve


def _read_series_metadata(path: Path) -> pd.DataFrame:
    fields = {
        "title": "!Sample_title",
        "source": "!Sample_source_name_ch1",
        "geo": "!Sample_geo_accession",
    }
    values: dict[str, list[str]] = {}
    with gzip.open(path, "rt", errors="replace") as handle:
        for line in handle:
            for name, prefix in fields.items():
                if line.startswith(prefix):
                    values[name] = re.findall(r'"([^"]*)"', line)
            if line.startswith("!series_matrix_table_begin"):
                break
    frame = pd.DataFrame(values)
    frame["condition"] = np.where(
        frame["title"].str.contains("tumor", case=False, na=False),
        "tumor",
        np.where(frame["title"].str.contains("normal", case=False, na=False), "normal", "other"),
    )
    return frame


def _read_probe_map(annotation_path: Path) -> pd.DataFrame:
    lines = annotation_path.read_text(encoding="utf-8", errors="replace").splitlines()
    start = (
        next(index for index, line in enumerate(lines) if line.startswith("!platform_table_begin"))
        + 1
    )
    annotation = pd.read_csv(
        annotation_path,
        sep="\t",
        skiprows=start,
        comment="!",
        dtype=str,
        low_memory=False,
    )
    annotation = annotation.rename(columns={"ID": "probe", "Gene Symbol": "gene"})
    annotation = annotation[["probe", "gene"]].dropna()
    annotation["gene"] = (
        annotation["gene"].astype(str).str.split("///").str[0].str.strip().str.upper()
    )
    annotation = annotation[annotation["gene"].ne("") & annotation["gene"].ne("---")]
    return annotation.drop_duplicates("probe")


def _read_expression(path: Path) -> pd.DataFrame:
    expression = pd.read_csv(path, sep="\t", comment="!", index_col=0)
    expression.index.name = "probe"
    return expression


def _gene_matrix(expression: pd.DataFrame, probe_map: pd.DataFrame) -> pd.DataFrame:
    mapped = expression.join(probe_map.set_index("probe"), how="inner")
    mapped = mapped.dropna(subset=["gene"])
    means = mapped.drop(columns=["gene"]).mean(axis=1)
    mapped = mapped.assign(_mean=means).sort_values("_mean", ascending=False)
    mapped = mapped.drop_duplicates("gene", keep="first")
    matrix = mapped.set_index("gene").drop(columns=["_mean"])
    return matrix


def validate(
    expression_path: Path,
    annotation_path: Path,
    signature_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    signature = json.loads(signature_path.read_text(encoding="utf-8"))
    up_genes = signature["genes"]["up"]
    down_genes = signature["genes"]["down"]

    expression = _read_expression(expression_path)
    probe_map = _read_probe_map(annotation_path)
    genes = _gene_matrix(expression, probe_map)
    metadata = _read_series_metadata(expression_path)
    metadata = metadata[metadata["condition"].isin(["tumor", "normal"])].copy()
    metadata = metadata.set_index("geo").reindex(genes.columns).dropna(subset=["condition"])

    genes = genes.loc[:, metadata.index]
    z = genes.sub(genes.mean(axis=1), axis=0).div(genes.std(axis=1).replace(0, np.nan), axis=0)
    present_up = [gene for gene in up_genes if gene in z.index]
    present_down = [gene for gene in down_genes if gene in z.index]
    if not present_up or not present_down:
        raise ValueError("Signature genes are absent from the validation platform")

    score = z.loc[present_up].mean(axis=0) - z.loc[present_down].mean(axis=0)
    y = (metadata["condition"] == "tumor").astype(int).to_numpy()
    auc = float(roc_auc_score(y, score.to_numpy()))
    fpr, tpr, _ = roc_curve(y, score.to_numpy())

    rng = np.random.default_rng(42)
    bootstrap = []
    for _ in range(1000):
        indices = rng.integers(0, len(y), len(y))
        if len(np.unique(y[indices])) < 2:
            continue
        bootstrap.append(roc_auc_score(y[indices], score.to_numpy()[indices]))
    lower, upper = np.percentile(bootstrap, [2.5, 97.5])

    tumour_scores = score[metadata["condition"] == "tumor"]
    normal_scores = score[metadata["condition"] == "normal"]

    payload = {
        "cohort": "GSE10072",
        "platform": "GPL96",
        "signature_version": signature["version"],
        "signature_sha256": signature["signature_sha256"],
        "n_samples": int(len(metadata)),
        "n_tumour": int((metadata["condition"] == "tumor").sum()),
        "n_normal": int((metadata["condition"] == "normal").sum()),
        "genes_up_present": len(present_up),
        "genes_down_present": len(present_down),
        "genes_up_total": len(up_genes),
        "genes_down_total": len(down_genes),
        "auc": auc,
        "auc_ci_low": float(lower),
        "auc_ci_high": float(upper),
        "tumour_score_mean": float(tumour_scores.mean()),
        "normal_score_mean": float(normal_scores.mean()),
        "score_difference": float(tumour_scores.mean() - normal_scores.mean()),
        "roc": {"fpr": fpr.tolist(), "tpr": tpr.tolist()},
        "scores": [
            {
                "sample": sample,
                "condition": row["condition"],
                "score": float(score[sample]),
            }
            for sample, row in metadata.iterrows()
        ],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate signature in GSE10072.")
    parser.add_argument(
        "--expression",
        type=Path,
        default=Path("data/raw/geo/GSE10072_series_matrix.txt.gz"),
    )
    parser.add_argument(
        "--annotation",
        type=Path,
        default=Path("data/raw/annotations/GPL96.txt"),
    )
    parser.add_argument(
        "--signature",
        type=Path,
        default=Path("data/processed/signature/signature_v1.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/validation/gse10072_validation.json"),
    )
    args = parser.parse_args()
    payload = validate(args.expression, args.annotation, args.signature, args.output)
    print(
        f"GSE10072: n={payload['n_samples']} AUC={payload['auc']:.3f} "
        f"({payload['auc_ci_low']:.3f}-{payload['auc_ci_high']:.3f})"
    )


if __name__ == "__main__":
    main()
