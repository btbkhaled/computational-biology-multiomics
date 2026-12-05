"""Process the selected GSE131907 subset with Scanpy."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import anndata as ad
import harmonypy
import numpy as np
import pandas as pd
import scanpy as sc
import scipy.sparse as sp


def read_subset(path: Path, cells_path: Path) -> ad.AnnData:
    chunks: list[sp.csr_matrix] = []
    genes: list[str] = []
    cell_names: list[str] = []
    reader = pd.read_csv(
        path,
        sep="\t",
        index_col=0,
        chunksize=1000,
    )
    for chunk in reader:
        if not cell_names:
            cell_names = chunk.columns.astype(str).tolist()
        genes.extend(chunk.index.astype(str).tolist())
        chunks.append(sp.csr_matrix(chunk.to_numpy(dtype=np.int32)))
    matrix = sp.vstack(chunks, format="csr").T.tocsr()
    cells = pd.read_csv(cells_path).set_index("Index")
    cells = cells.reindex(cell_names)
    adata = ad.AnnData(X=matrix, obs=cells, var=pd.DataFrame(index=genes))
    adata.obs_names = cell_names
    adata.var_names = genes
    return adata


def process(
    input_path: Path,
    cells_path: Path,
    signature_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    adata = read_subset(input_path, cells_path)
    cells_input = int(adata.n_obs)
    genes_input = int(adata.n_vars)
    adata.var["mt"] = adata.var_names.str.upper().str.startswith("MT-")
    adata.var["ribo"] = adata.var_names.str.upper().str.startswith(("RPS", "RPL"))
    sc.pp.calculate_qc_metrics(adata, qc_vars=["mt", "ribo"], inplace=True, percent_top=None)

    sc.pp.filter_cells(adata, min_genes=200)
    sc.pp.filter_cells(adata, min_counts=500)
    adata = adata[adata.obs["pct_counts_mt"] < 20].copy()
    sc.pp.filter_genes(adata, min_cells=3)

    sc.pp.normalize_total(adata, target_sum=1e4)
    sc.pp.log1p(adata)

    signature = json.loads(signature_path.read_text(encoding="utf-8"))
    up = [gene for gene in signature["genes"]["up"] if gene in adata.var_names]
    down = [gene for gene in signature["genes"]["down"] if gene in adata.var_names]
    sc.tl.score_genes(adata, up, score_name="signature_up", random_state=42)
    sc.tl.score_genes(adata, down, score_name="signature_down", random_state=42)
    adata.obs["signature_score"] = adata.obs["signature_up"] - adata.obs["signature_down"]

    sc.pp.highly_variable_genes(adata, n_top_genes=2000, flavor="seurat")
    adata = adata[:, adata.var["highly_variable"]].copy()
    sc.pp.scale(adata, max_value=10)
    sc.tl.pca(adata, n_comps=50, svd_solver="arpack", random_state=42)
    harmony = harmonypy.run_harmony(
        adata.obsm["X_pca"],
        adata.obs,
        "Sample",
        random_state=42,
        verbose=False,
    )
    adata.obsm["X_pca_harmony"] = harmony.Z_corr
    sc.pp.neighbors(adata, n_neighbors=20, n_pcs=30, use_rep="X_pca_harmony")
    sc.tl.umap(adata, random_state=42)
    sc.tl.leiden(adata, resolution=0.8, key_added="leiden", random_state=42, flavor="igraph")

    output_dir.mkdir(parents=True, exist_ok=True)
    umap = pd.DataFrame(
        {
            "cell": adata.obs_names,
            "umap_1": adata.obsm["X_umap"][:, 0],
            "umap_2": adata.obsm["X_umap"][:, 1],
            "sample": adata.obs["Sample"].to_numpy(),
            "origin": adata.obs["Sample_Origin"].to_numpy(),
            "cell_type": adata.obs["Cell_type"].to_numpy(),
            "leiden": adata.obs["leiden"].to_numpy(),
            "signature_score": adata.obs["signature_score"].to_numpy(),
        }
    )
    umap.to_csv(output_dir / "umap.csv", index=False)

    composition = (
        adata.obs.groupby(["Sample_Origin", "Cell_type"], observed=True)
        .size()
        .reset_index(name="cells")
    )
    composition.to_csv(output_dir / "composition.csv", index=False)

    by_type = (
        adata.obs.groupby(["Sample_Origin", "Cell_type"], observed=True)["signature_score"]
        .agg(["mean", "median", "count"])
        .reset_index()
    )
    by_type.to_csv(output_dir / "signature_by_cell_type.csv", index=False)

    pseudobulk = (
        adata.obs.groupby(["Sample", "Sample_Origin", "Cell_type"], observed=True)[
            "signature_score"
        ]
        .mean()
        .reset_index()
    )
    pseudobulk.to_csv(output_dir / "signature_pseudobulk.csv", index=False)

    summary = {
        "cells_input": cells_input,
        "genes_input": genes_input,
        "cells_after_qc": int(adata.n_obs),
        "genes_after_qc": int(adata.n_vars),
        "samples": int(adata.obs["Sample"].nunique()),
        "origins": adata.obs["Sample_Origin"].value_counts().to_dict(),
        "cell_types": adata.obs["Cell_type"].value_counts().to_dict(),
        "clusters": int(adata.obs["leiden"].nunique()),
        "signature_up_present": len(up),
        "signature_down_present": len(down),
        "mean_signature_score": float(adata.obs["signature_score"].mean()),
        "median_signature_score": float(adata.obs["signature_score"].median()),
        "parameters": {
            "min_genes": 200,
            "min_counts": 500,
            "max_pct_mt": 20,
            "hvg": 2000,
            "pcs": 50,
            "harmony_key": "Sample",
            "neighbors": 20,
            "leiden_resolution": 0.8,
            "seed": 42,
        },
    }
    (output_dir / "scrna_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Process the GSE131907 subset.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/processed/singlecell/subset_counts.txt.gz"),
    )
    parser.add_argument(
        "--cells",
        type=Path,
        default=Path("data/processed/singlecell/selected_cells.csv"),
    )
    parser.add_argument(
        "--signature",
        type=Path,
        default=Path("data/processed/signature/signature_v1.json"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/processed/singlecell"),
    )
    args = parser.parse_args()
    summary = process(args.input, args.cells, args.signature, args.output_dir)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
