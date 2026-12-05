"""Freeze a transcriptomic signature from the TCGA differential-expression result."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

EXCLUDED_PREFIXES = ("RPL", "RPS", "MT-", "HBA", "HBB", "HBD", "HBM")
EXCLUDED_GENES = {
    "XIST",
    "RPS4Y1",
    "RPS4Y2",
    "DDX3Y",
    "KDM5D",
    "UTY",
    "EIF1AY",
    "NLGN4Y",
    "USP9Y",
    "ZFY",
}


def _excluded(gene: str) -> bool:
    upper = gene.upper()
    return upper in EXCLUDED_GENES or upper.startswith(EXCLUDED_PREFIXES)


def _protein_coding_genes(counts_path: Path) -> set[str]:
    counts = pd.read_csv(
        counts_path,
        sep="\t",
        usecols=["gene_name", "gene_type"],
    )
    return set(
        counts.loc[counts["gene_type"] == "protein_coding", "gene_name"]
        .dropna()
        .astype(str)
        .str.upper()
    )


def build_signature(
    results_path: Path,
    output_path: Path,
    *,
    counts_path: Path | None = None,
    fdr: float = 0.05,
    min_abs_log2fc: float = 1.0,
    n_up: int = 100,
    n_down: int = 100,
) -> dict[str, Any]:
    results = pd.read_csv(results_path, sep="\t")
    results = results.dropna(subset=["gene_name", "log2FoldChange", "padj"])
    results["gene_name"] = results["gene_name"].astype(str).str.upper()
    results = results[~results["gene_name"].duplicated(keep="first")]
    results = results[~results["gene_name"].map(_excluded)]
    if counts_path is not None:
        protein_coding = _protein_coding_genes(counts_path)
        results = results[results["gene_name"].isin(protein_coding)]

    significant = results[
        (results["padj"] < fdr) & (results["log2FoldChange"].abs() >= min_abs_log2fc)
    ].copy()
    significant = significant.sort_values("log2FoldChange", ascending=False)

    up = significant.head(n_up)
    down = significant.tail(n_down).iloc[::-1]
    up_genes = up["gene_name"].tolist()
    down_genes = down["gene_name"].tolist()

    if not up_genes or not down_genes:
        raise ValueError("Signature selection produced an empty up or down set")

    payload: dict[str, Any] = {
        "version": "signature_v1",
        "generated_at": datetime.now(UTC).isoformat(),
        "source": "TCGA-LUAD DESeq2 tumour vs normal",
        "thresholds": {
            "fdr": fdr,
            "min_abs_log2fc": min_abs_log2fc,
            "n_up": len(up_genes),
            "n_down": len(down_genes),
        },
        "exclusions": {
            "prefixes": list(EXCLUDED_PREFIXES),
            "genes": sorted(EXCLUDED_GENES),
        },
        "genes": {"up": up_genes, "down": down_genes},
        "gene_stats": {
            row["gene_name"]: {
                "log2FoldChange": float(row["log2FoldChange"]),
                "padj": float(row["padj"]),
                "baseMean": float(row["baseMean"]),
            }
            for _, row in pd.concat([up, down]).iterrows()
        },
    }
    digest = hashlib.sha256(
        json.dumps({"up": up_genes, "down": down_genes}, sort_keys=True).encode()
    ).hexdigest()
    payload["signature_sha256"] = digest

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Freeze the LUAD signature.")
    parser.add_argument(
        "--results",
        type=Path,
        default=Path("data/processed/tcga_luad/deseq2_results.tsv.gz"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/signature/signature_v1.json"),
    )
    parser.add_argument(
        "--counts",
        type=Path,
        default=Path("data/processed/tcga_luad/counts.tsv.gz"),
        help="Count matrix used to restrict the signature to protein-coding genes.",
    )
    args = parser.parse_args()
    payload = build_signature(
        args.results,
        args.output,
        counts_path=args.counts if args.counts.exists() else None,
    )
    print(
        f"Signature {payload['version']}: "
        f"{len(payload['genes']['up'])} up / {len(payload['genes']['down'])} down "
        f"({payload['signature_sha256'][:12]})"
    )


if __name__ == "__main__":
    main()
