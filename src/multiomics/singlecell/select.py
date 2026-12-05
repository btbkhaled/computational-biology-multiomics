"""Select a reproducible single-cell subset from GSE131907."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

CAPS = {
    "Epithelial cells": 12000,
    "T lymphocytes": 6000,
    "Myeloid cells": 4500,
    "B lymphocytes": 2500,
    "NK cells": 1500,
    "Fibroblasts": 1200,
    "Endothelial cells": 800,
    "MAST cells": 500,
    "Oligodendrocytes": 100,
    "Undetermined": 200,
}


def select_cells(annotation_path: Path, seed: int = 42) -> pd.DataFrame:
    annotation = pd.read_csv(annotation_path, sep="\t")
    annotation = annotation[annotation["Sample_Origin"].isin(["tLung", "nLung"])].copy()
    rng = np.random.default_rng(seed)
    selected: list[pd.DataFrame] = []
    for (_origin, cell_type), group in annotation.groupby(["Sample_Origin", "Cell_type"]):
        cap = CAPS.get(cell_type, 200)
        per_origin_cap = max(1, cap // 2)
        take = min(len(group), per_origin_cap)
        if take < len(group):
            indices = rng.choice(group.index.to_numpy(), size=take, replace=False)
            selected.append(group.loc[indices])
        else:
            selected.append(group)
    result = pd.concat(selected, ignore_index=True)
    return result.sort_values("Index").reset_index(drop=True)


def extract_matrix(matrix_path: Path, cells: pd.DataFrame, output_path: Path) -> None:
    with __import__("gzip").open(matrix_path, "rt", errors="replace") as handle:
        header = handle.readline().rstrip("\n").split("\t")
    positions = {cell: index for index, cell in enumerate(header) if index > 0}
    selected = [cell for cell in cells["Index"].tolist() if cell in positions]
    fields = [1] + [positions[cell] + 1 for cell in selected]
    field_list = ",".join(str(field) for field in fields)
    command = f"gzip -dc {matrix_path} | cut -f{field_list} | gzip > {output_path}"
    subprocess.run(command, shell=True, check=True, executable="/bin/bash")
    selected_cells = cells[cells["Index"].isin(selected)].copy()
    selected_cells.to_csv(output_path.with_name("selected_cells.csv"), index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Select and extract GSE131907 cells.")
    parser.add_argument(
        "--annotation",
        type=Path,
        default=Path("data/raw/geo/GSE131907_cell_annotation.txt.gz"),
    )
    parser.add_argument(
        "--matrix",
        type=Path,
        default=Path("data/raw/geo/GSE131907_Lung_Cancer_raw_UMI_matrix.txt.gz"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/singlecell/subset_counts.txt.gz"),
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    cells = select_cells(args.annotation, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    print(f"Selected {len(cells)} cells")
    print(cells.groupby(["Sample_Origin", "Cell_type"]).size().to_string())
    extract_matrix(args.matrix, cells, args.output)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
