"""Exploratory survival validation in GSE72094."""

from __future__ import annotations

import argparse
import gzip
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter


def _read_annotation(path: Path, gene_column: str = "GeneSymbol") -> pd.DataFrame:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    start = (
        next(index for index, line in enumerate(lines) if line.startswith("!platform_table_begin"))
        + 1
    )
    frame = pd.read_csv(path, sep="\t", skiprows=start, comment="!", dtype=str, low_memory=False)
    frame = frame.rename(columns={"ID": "probe", gene_column: "gene"})
    frame = frame[["probe", "gene"]].dropna()
    frame["gene"] = frame["gene"].astype(str).str.strip().str.upper()
    return frame[frame["gene"].ne("")].drop_duplicates("probe")


def _read_characteristics(path: Path) -> pd.DataFrame:
    with gzip.open(path, "rt", errors="replace") as handle:
        lines = [
            line.rstrip("\n") for line in handle if line.startswith("!Sample_characteristics_ch1")
        ]
    parsed: dict[str, list[str]] = {}
    for line in lines:
        values = re.findall(r'"([^"]*)"', line)
        for index, value in enumerate(values):
            if ":" not in value:
                continue
            key, raw = value.split(":", 1)
            key = key.strip().lower().replace(" ", "_")
            parsed.setdefault(key, [""] * len(values))[index] = raw.strip()
    return pd.DataFrame(parsed)


def _expression_matrix(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t", comment="!", index_col=0)


def _gene_matrix(expression: pd.DataFrame, annotation: pd.DataFrame) -> pd.DataFrame:
    mapped = expression.join(annotation.set_index("probe"), how="inner").dropna(subset=["gene"])
    means = mapped.drop(columns=["gene"]).mean(axis=1)
    mapped = mapped.assign(_mean=means).sort_values("_mean", ascending=False)
    mapped = mapped.drop_duplicates("gene", keep="first")
    return mapped.set_index("gene").drop(columns=["_mean"])


def _stage(value: str) -> float:
    if not isinstance(value, str):
        return np.nan
    match = re.search(r"([1-4])", value)
    return float(match.group(1)) if match else np.nan


def analyse(
    expression_path: Path,
    annotation_path: Path,
    signature_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    signature = json.loads(signature_path.read_text(encoding="utf-8"))
    up = signature["genes"]["up"]
    down = signature["genes"]["down"]
    expression = _expression_matrix(expression_path)
    annotation = _read_annotation(annotation_path)
    genes = _gene_matrix(expression, annotation)
    characteristics = _read_characteristics(expression_path)
    characteristics.index = expression.columns

    metadata = pd.DataFrame(
        {
            "time": pd.to_numeric(characteristics.get("survival_time_in_days"), errors="coerce"),
            "event": characteristics.get(
                "vital_status", pd.Series(index=expression.columns, dtype=str)
            )
            .eq("Dead")
            .astype(int),
            "age": pd.to_numeric(characteristics.get("age_at_diagnosis"), errors="coerce"),
            "sex": characteristics.get("gender"),
            "stage": characteristics.get("stage").map(_stage)
            if "stage" in characteristics
            else np.nan,
        },
        index=expression.columns,
    )
    metadata = metadata.dropna(subset=["time", "event"])

    genes = genes.loc[:, metadata.index]
    z = genes.sub(genes.mean(axis=1), axis=0).div(genes.std(axis=1).replace(0, np.nan), axis=0)
    present_up = [gene for gene in up if gene in z.index]
    present_down = [gene for gene in down if gene in z.index]
    score = z.loc[present_up].mean(axis=0) - z.loc[present_down].mean(axis=0)
    metadata["score"] = score

    model = metadata.dropna(subset=["age", "sex", "stage", "score"]).copy()
    model["male"] = (model["sex"].str.upper() == "M").astype(int)
    model = model[["time", "event", "score", "age", "male", "stage"]]
    model = model[model["time"] > 0]

    cph = CoxPHFitter(penalizer=0.1)
    cph.fit(model, duration_col="time", event_col="event")
    row = cph.summary.loc["score"]
    c_index = float(cph.concordance_index_)

    payload = {
        "cohort": "GSE72094",
        "platform": "GPL15048",
        "signature_version": signature["version"],
        "signature_sha256": signature["signature_sha256"],
        "n_samples": int(len(metadata)),
        "n_events": int(metadata["event"].sum()),
        "n_model": int(len(model)),
        "genes_up_present": len(present_up),
        "genes_down_present": len(present_down),
        "c_index": c_index,
        "hazard_ratio": float(np.exp(row["coef"])),
        "hr_lower": float(np.exp(row["coef lower 95%"])),
        "hr_upper": float(np.exp(row["coef upper 95%"])),
        "p_value": float(row["p"]),
        "covariates": ["signature_score", "age", "sex", "stage"],
        "note": (
            "Exploratory overall-survival association. The signature is continuous; "
            "no median split was used. Censoring and stage completeness are documented "
            "in the scientific report."
        ),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Exploratory GSE72094 survival validation.")
    parser.add_argument(
        "--expression",
        type=Path,
        default=Path("data/raw/geo/GSE72094_series_matrix.txt.gz"),
    )
    parser.add_argument(
        "--annotation",
        type=Path,
        default=Path("data/raw/annotations/GPL15048.txt"),
    )
    parser.add_argument(
        "--signature",
        type=Path,
        default=Path("data/processed/signature/signature_v1.json"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/validation/gse72094_survival.json"),
    )
    args = parser.parse_args()
    payload = analyse(args.expression, args.annotation, args.signature, args.output)
    print(
        f"GSE72094: n={payload['n_model']} events={payload['n_events']} "
        f"C-index={payload['c_index']:.3f} HR={payload['hazard_ratio']:.2f} "
        f"p={payload['p_value']:.3g}"
    )


if __name__ == "__main__":
    main()
