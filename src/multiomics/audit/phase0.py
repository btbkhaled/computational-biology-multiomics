"""Phase 0 data feasibility audit.

Usage:
    uv run python -m multiomics.audit.phase0
    uv run python -m multiomics.audit.phase0 --refresh-geo
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

import yaml

from multiomics.audit.gdc import audit_gdc
from multiomics.audit.geo import audit_geo
from multiomics.audit.resources import audit_resources


def _load_config(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    if not isinstance(config, dict):
        raise ValueError(f"Expected a YAML mapping in {path}")
    return config


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def run_phase0(
    *,
    config_path: Path,
    output_path: Path,
    cache_dir: Path,
    refresh_geo: bool = False,
) -> dict[str, Any]:
    """Run the live Phase 0 audit and return the manifest payload."""
    config = _load_config(config_path)
    generated_at = datetime.now(UTC)

    manifest: dict[str, Any] = {
        "schema_version": "1.0",
        "run_id": str(uuid4()),
        "generated_at": generated_at.isoformat(),
        "access_date": generated_at.date().isoformat(),
        "project": config["project"],
        "config": {
            "path": str(config_path),
            "sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
        },
        "gdc": audit_gdc(config["gdc"]),
        "geo": audit_geo(
            config["geo"],
            cache_dir=cache_dir,
            refresh=refresh_geo,
        ),
        "resources": audit_resources(config["resources"]),
    }
    _write_json(output_path, manifest)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Phase 0 LUAD data audit.")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/datasets.yaml"),
        help="Dataset configuration YAML.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/manifests/phase0_audit.json"),
        help="Output manifest path.",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=Path("data/raw/geo"),
        help="GEO series-matrix cache directory.",
    )
    parser.add_argument(
        "--refresh-geo",
        action="store_true",
        help="Re-download the GEO validation series matrix.",
    )
    args = parser.parse_args()

    manifest = run_phase0(
        config_path=args.config,
        output_path=args.output,
        cache_dir=args.cache_dir,
        refresh_geo=args.refresh_geo,
    )

    gdc = manifest["gdc"]
    print("Phase 0 audit complete")
    print(f"  TCGA-LUAD cases: {gdc['project']['case_count']}")
    print(f"  RNA-seq files: {gdc['rna']['files']} ({gdc['rna']['size_gb']} GB)")
    print(f"  RNA paired tumour/normal patients: {gdc['rna']['paired_tumour_normal_patients']}")
    print(
        "  All-four multi-omics patients: "
        f"{gdc['multiomics']['rna_methylation_mutation_and_cnv_patients']}"
    )
    print(f"  Selected open data: {gdc['storage']['selected_open_data_gb']} GB")
    print(f"  Ensembl release: {manifest['resources']['ensembl']['release']}")
    print(f"  MSigDB release: {manifest['resources']['msigdb']['release']}")
    print(f"  DepMap release: {manifest['resources']['depmap']['release']}")
    print(f"  Manifest: {args.output}")


if __name__ == "__main__":
    main()
