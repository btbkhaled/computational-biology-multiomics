"""Download the selected TCGA-LUAD open-tier files from the GDC."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any
from urllib.parse import quote

import httpx

GDC_API = "https://api.gdc.cancer.gov"
PAGE_SIZE = 2000
DATASET_SPECS: dict[str, dict[str, Any]] = {
    "rna": {
        "data_type": "Gene Expression Quantification",
        "experimental_strategy": "RNA-Seq",
        "workflow": "STAR - Counts",
        "slug": "rna",
    },
    "methylation": {
        "data_type": "Methylation Beta Value",
        "slug": "methylation",
    },
    "mutation": {
        "data_type": "Masked Somatic Mutation",
        "workflow": "Aliquot Ensemble Somatic Variant Merging and Masking",
        "slug": "mutation",
    },
    "copy_number": {
        "data_type": "Gene Level Copy Number",
        "workflow": "ASCAT3",
        "slug": "copy_number",
    },
    "clinical": {
        "data_type": "Clinical Supplement",
        "slug": "clinical",
    },
}


def _filters(dataset: str) -> dict[str, Any]:
    spec = DATASET_SPECS[dataset]
    content: list[dict[str, Any]] = [
        {"op": "in", "content": {"field": "cases.project.project_id", "value": ["TCGA-LUAD"]}},
        {"op": "in", "content": {"field": "data_type", "value": [spec["data_type"]]}},
    ]
    if "experimental_strategy" in spec:
        content.append(
            {
                "op": "in",
                "content": {
                    "field": "experimental_strategy",
                    "value": [spec["experimental_strategy"]],
                },
            }
        )
    if "workflow" in spec:
        content.append(
            {
                "op": "in",
                "content": {"field": "analysis.workflow_type", "value": [spec["workflow"]]},
            }
        )
    return {"op": "and", "content": content}


def _get_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    with httpx.Client(follow_redirects=True, timeout=120.0) as client:
        response = client.get(url, params=params)
        response.raise_for_status()
        payload = response.json()
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object from {url}")
    return payload


def fetch_file_manifest(datasets: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for dataset in datasets:
        spec = DATASET_SPECS[dataset]
        offset = 0
        while True:
            payload = _get_json(
                f"{GDC_API}/files",
                {
                    "filters": json.dumps(_filters(dataset)),
                    "expand": "cases.samples",
                    "from": str(offset),
                    "size": str(PAGE_SIZE),
                    "format": "JSON",
                },
            )
            hits = payload.get("data", {}).get("hits", [])
            if not hits:
                break
            for hit in hits:
                samples = [
                    sample for case in hit.get("cases", []) for sample in case.get("samples", [])
                ]
                sample_barcodes = [
                    str(sample.get("submitter_id"))
                    for sample in samples
                    if sample.get("submitter_id")
                ]
                patients = sorted(
                    {
                        "-".join(barcode.split("-")[:3])
                        for barcode in sample_barcodes
                        if barcode.startswith("TCGA-")
                    }
                )
                rows.append(
                    {
                        "dataset": dataset,
                        "data_type": spec["data_type"],
                        "file_id": hit.get("file_id") or hit.get("id"),
                        "file_name": hit.get("file_name"),
                        "file_size": hit.get("file_size"),
                        "md5sum": hit.get("md5sum"),
                        "workflow": hit.get("analysis", {}).get("workflow_type"),
                        "sample_barcodes": sample_barcodes,
                        "sample_types": sorted(
                            {
                                str(sample.get("sample_type"))
                                for sample in samples
                                if sample.get("sample_type")
                            }
                        ),
                        "patients": patients,
                    }
                )
            if len(hits) < PAGE_SIZE:
                break
            offset += PAGE_SIZE
            time.sleep(0.2)
    return rows


def _safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value)


def _md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_one(row: dict[str, Any], root: Path) -> dict[str, Any]:
    dataset = str(row["dataset"])
    row["destination"] = str(
        root / DATASET_SPECS[dataset]["slug"] / _safe_name(str(row["file_name"]))
    )
    destination = Path(row["destination"])
    destination.parent.mkdir(parents=True, exist_ok=True)
    expected_size = int(row.get("file_size") or 0)

    if (
        destination.exists()
        and destination.stat().st_size > 0
        and (not expected_size or destination.stat().st_size == expected_size)
    ):
        return {"status": "skipped", "file_id": row["file_id"], "path": str(destination)}

    temporary = destination.with_suffix(destination.suffix + ".part")
    last_error = ""
    s3_url = f"https://tcga-2-open.s3.amazonaws.com/{row['file_id']}/{quote(str(row['file_name']))}"
    sources = [
        ("GET", s3_url, None),
        ("POST", f"{GDC_API}/data", {"ids": [row["file_id"]]}),
    ]
    for attempt in range(1, 4):
        try:
            with httpx.Client(follow_redirects=True, timeout=600.0) as client:
                last_source_error: Exception | None = None
                for method, url, body in sources:
                    try:
                        with client.stream(method, url, json=body) as response:
                            response.raise_for_status()
                            content_type = response.headers.get("content-type", "")
                            if "application/json" in content_type:
                                raise RuntimeError(f"Received JSON for {row['file_id']}")
                            with temporary.open("wb") as handle:
                                for chunk in response.iter_bytes(chunk_size=1024 * 1024):
                                    handle.write(chunk)
                        last_source_error = None
                        break
                    except Exception as exc:  # noqa: BLE001 - try the next source
                        last_source_error = exc
                        temporary.unlink(missing_ok=True)
                if last_source_error is not None:
                    raise last_source_error
            if expected_size and temporary.stat().st_size != expected_size:
                raise RuntimeError(
                    f"Size mismatch for {row['file_id']}: "
                    f"{temporary.stat().st_size} != {expected_size}"
                )
            if row.get("md5sum"):
                digest = _md5(temporary)
                if digest != row["md5sum"]:
                    raise RuntimeError(f"MD5 mismatch for {row['file_id']}: {digest}")
            temporary.replace(destination)
            return {"status": "downloaded", "file_id": row["file_id"], "path": str(destination)}
        except Exception as exc:  # noqa: BLE001 - reported per file
            last_error = str(exc)
            temporary.unlink(missing_ok=True)
            time.sleep(2 * attempt)
    return {"status": "failed", "file_id": row["file_id"], "error": last_error}


def download_manifest(
    rows: list[dict[str, Any]],
    root: Path,
    *,
    workers: int = 6,
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(download_one, row, root): row for row in rows}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            if result["status"] == "failed":
                print(f"FAILED {result['file_id']}: {result.get('error')}", file=sys.stderr)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Download TCGA-LUAD GDC files.")
    parser.add_argument(
        "--datasets",
        default="rna,clinical",
        help="Comma-separated subset of rna, methylation, mutation, copy_number, clinical.",
    )
    parser.add_argument("--root", type=Path, default=Path("data/raw/tcga"))
    parser.add_argument("--manifest", type=Path, default=Path("data/manifests/tcga_files.json"))
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()

    datasets = [value.strip() for value in args.datasets.split(",") if value.strip()]
    unknown = [value for value in datasets if value not in DATASET_SPECS]
    if unknown:
        raise SystemExit(f"Unknown datasets: {unknown}")

    manifest = fetch_file_manifest(datasets)
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Manifest: {len(manifest)} files -> {args.manifest}")

    results = download_manifest(manifest, args.root, workers=args.workers)
    failures = [result for result in results if result["status"] == "failed"]
    print(f"Downloaded/skipped: {len(results) - len(failures)}; failed: {len(failures)}")
    if failures:
        failure_path = args.manifest.with_name("download_failures.json")
        failure_path.write_text(json.dumps(failures, indent=2) + "\n", encoding="utf-8")
        print(f"Failures written to {failure_path}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
