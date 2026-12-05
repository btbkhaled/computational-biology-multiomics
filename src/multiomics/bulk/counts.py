"""Assemble a TCGA-LUAD gene-count matrix from GDC STAR files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

COUNT_COLUMNS = ["gene_id", "gene_name", "gene_type", "unstranded"]


def _sample_selection(manifest: list[dict[str, Any]]) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for row in manifest:
        if row.get("dataset") != "rna":
            continue
        barcodes = row.get("sample_barcodes") or []
        sample_types = row.get("sample_types") or []
        if not barcodes or not sample_types:
            continue
        sample_type = sample_types[0]
        if sample_type == "Primary Tumor":
            condition = "tumor"
        elif sample_type == "Solid Tissue Normal":
            condition = "normal"
        else:
            continue
        barcode = barcodes[0]
        patient = "-".join(barcode.split("-")[:3])
        candidates.append(
            {
                "file_id": row["file_id"],
                "file_name": row["file_name"],
                "sample": barcode,
                "patient": patient,
                "condition": condition,
                "sample_type": sample_type,
            }
        )

    # Deterministic one-sample-per-patient-per-condition rule.
    chosen: dict[tuple[str, str], dict[str, Any]] = {}
    for row in sorted(candidates, key=lambda item: item["sample"]):
        key = (row["patient"], row["condition"])
        chosen.setdefault(key, row)
    return sorted(chosen.values(), key=lambda item: item["sample"])


def _read_count_file(path: Path, sample: str) -> pd.DataFrame:
    frame = pd.read_csv(path, sep="\t", comment="#", usecols=COUNT_COLUMNS)
    frame = frame[~frame["gene_id"].str.startswith("N_")]
    frame = frame.drop_duplicates("gene_id")
    frame = frame.rename(columns={"unstranded": sample})
    return frame.set_index(["gene_id", "gene_name", "gene_type"])[[sample]]


def build_matrix(
    manifest_path: Path,
    raw_root: Path,
    clinical_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    selected = _sample_selection(manifest)
    if not selected:
        raise ValueError("No RNA samples selected")

    matrices: list[pd.DataFrame] = []
    for index, row in enumerate(selected, start=1):
        path = raw_root / "rna" / str(row["file_name"])
        if not path.exists():
            raise FileNotFoundError(path)
        matrices.append(_read_count_file(path, str(row["sample"])))
        if index % 100 == 0:
            print(f"  read {index}/{len(selected)} count files")

    counts = pd.concat(matrices, axis=1)
    counts = counts.sort_index()
    counts = counts.reset_index()

    clinical = pd.read_csv(clinical_path)
    samples = pd.DataFrame(selected)
    samples = samples.merge(clinical, on="patient", how="left")
    samples["sample"] = samples["sample"].astype(str)
    samples["condition"] = samples["condition"].astype(str)

    library_sizes = counts.drop(columns=["gene_id", "gene_name", "gene_type"]).sum(axis=0)
    detected = (counts.drop(columns=["gene_id", "gene_name", "gene_type"]) > 0).sum(axis=0)
    qc = pd.DataFrame(
        {
            "sample": library_sizes.index,
            "library_size": library_sizes.values,
            "detected_genes": detected.values,
        }
    )
    qc = qc.merge(samples[["sample", "patient", "condition"]], on="sample", how="left")

    output_dir.mkdir(parents=True, exist_ok=True)
    counts.to_csv(output_dir / "counts.tsv.gz", sep="\t", index=False, compression="gzip")
    samples.to_csv(output_dir / "samples.csv", index=False)
    qc.to_csv(output_dir / "qc.csv", index=False)

    summary = {
        "samples": int(len(samples)),
        "patients": int(samples["patient"].nunique()),
        "tumour_samples": int((samples["condition"] == "tumor").sum()),
        "normal_samples": int((samples["condition"] == "normal").sum()),
        "genes": int(len(counts)),
        "selected_samples": len(selected),
        "candidate_samples": sum(
            1
            for row in manifest
            if row.get("dataset") == "rna"
            and row.get("sample_types")
            and row["sample_types"][0] in {"Primary Tumor", "Solid Tissue Normal"}
        ),
        "dropped_duplicate_samples": sum(
            1
            for row in manifest
            if row.get("dataset") == "rna"
            and row.get("sample_types")
            and row["sample_types"][0] in {"Primary Tumor", "Solid Tissue Normal"}
        )
        - len(selected),
    }
    (output_dir / "matrix_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the TCGA-LUAD count matrix.")
    parser.add_argument("--manifest", type=Path, default=Path("data/manifests/tcga_files.json"))
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/tcga"))
    parser.add_argument(
        "--clinical", type=Path, default=Path("data/processed/tcga_luad/clinical.csv")
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/tcga_luad"))
    args = parser.parse_args()

    summary = build_matrix(args.manifest, args.raw_root, args.clinical, args.output_dir)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
