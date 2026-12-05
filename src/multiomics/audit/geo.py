"""Audit the GEO cohorts used for validation and single-cell work."""

from __future__ import annotations

import gzip
import hashlib
import re
from collections import Counter
from pathlib import Path
from typing import Any

import httpx

from multiomics.audit.http import get_json, get_text, head_status

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
GEO_TEXT = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi"
GEO_FTP = "https://ftp.ncbi.nlm.nih.gov/geo/series"


def _esearch(accession: str) -> str:
    payload = get_json(
        f"{EUTILS}/esearch.fcgi",
        params={"db": "gds", "term": f"{accession}[Accession]", "retmode": "json"},
    )
    ids = payload.get("esearchresult", {}).get("idlist", [])
    if not ids:
        raise ValueError(f"GEO accession not found: {accession}")
    return str(ids[0])


def _esummary(uid: str) -> dict[str, Any]:
    payload = get_json(
        f"{EUTILS}/esummary.fcgi",
        params={"db": "gds", "id": uid, "retmode": "json"},
    )
    result = payload.get("result", {})
    summary = result.get(uid)
    if not isinstance(summary, dict):
        raise ValueError(f"GEO summary not found for UID {uid}")
    return summary


def _self_text(accession: str) -> str:
    return get_text(
        GEO_TEXT,
        params={
            "acc": accession,
            "targ": "self",
            "form": "text",
            "view": "full",
        },
    )


def _series_field(text: str, field: str) -> str | None:
    match = re.search(rf"^!Series_{field} = (.+)$", text, flags=re.MULTILINE)
    return match.group(1).strip() if match else None


def _series_fields(text: str, field: str) -> list[str]:
    return [
        match.group(1).strip()
        for match in re.finditer(rf"^!Series_{field} = (.+)$", text, flags=re.MULTILINE)
    ]


def series_matrix_url(accession: str) -> str:
    prefix = f"{accession[:-3]}nnn"
    return f"{GEO_FTP}/{prefix}/{accession}/matrix/{accession}_series_matrix.txt.gz"


def supplementary_file_inventory(accession: str) -> list[dict[str, Any]]:
    """List supplementary files and their sizes without downloading them."""
    prefix = f"{accession[:-3]}nnn"
    listing_url = f"{GEO_FTP}/{prefix}/{accession}/suppl/"
    html = get_text(listing_url)
    names = sorted(
        {
            match.group(1)
            for match in re.finditer(r'href="([^"]+\.(?:gz|rds|xlsx|txt))"', html)
        }
    )
    files: list[dict[str, Any]] = []
    for name in names:
        file_url = f"{listing_url}{name}"
        metadata = head_status(file_url)
        length = metadata.get("content_length")
        files.append(
            {
                "filename": name,
                "url": file_url,
                "size_bytes": int(length) if length and str(length).isdigit() else None,
                "status_code": metadata.get("status_code"),
            }
        )
    return files


def download_series_matrix(
    accession: str,
    cache_dir: Path,
    *,
    refresh: bool = False,
) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    destination = cache_dir / f"{accession}_series_matrix.txt.gz"
    if destination.exists() and not refresh:
        return destination

    temporary = destination.with_suffix(".tmp")
    url = series_matrix_url(accession)
    with (
        httpx.Client(follow_redirects=True, timeout=120.0) as client,
        client.stream("GET", url) as response,
        temporary.open("wb") as handle,
    ):
        response.raise_for_status()
        for chunk in response.iter_bytes():
            handle.write(chunk)
    temporary.replace(destination)
    return destination


def parse_series_matrix_metadata(path: Path) -> dict[str, Any]:
    """Parse tumour/normal composition from a GEO series matrix header."""
    with gzip.open(path, "rt", errors="replace") as handle:
        title_line = next((line for line in handle if line.startswith("!Sample_title")), "")
        source_line = next(
            (line for line in handle if line.startswith("!Sample_source_name_ch1")),
            "",
        )

    titles = re.findall(r'"([^"]*)"', title_line)
    sources = re.findall(r'"([^"]*)"', source_line)
    tumour_titles = [title for title in titles if "tumor" in title.lower()]
    normal_titles = [title for title in titles if "normal" in title.lower()]

    patients: dict[str, set[str]] = {}
    for title in titles:
        parts = title.split("_")
        if len(parts) < 2:
            continue
        patient = parts[-1]
        patients.setdefault(patient, set()).add(parts[0].lower())
    paired = sum(
        1
        for sample_types in patients.values()
        if {"lung tumor", "normal lung"}.issubset(sample_types)
    )

    return {
        "samples": len(titles),
        "tumour_samples": len(tumour_titles),
        "normal_samples": len(normal_titles),
        "paired_patients": paired,
        "source_counts": dict(Counter(sources)),
        "matrix_path": str(path),
        "matrix_size_bytes": path.stat().st_size,
        "matrix_size_mb": round(path.stat().st_size / 1_000_000, 1),
        "matrix_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def audit_geo(
    config: dict[str, Any],
    *,
    cache_dir: Path,
    refresh: bool = False,
) -> dict[str, Any]:
    """Return a snapshot of the GEO cohorts used in the project."""
    roles = {
        "tumour_normal_validation": config["tumour_normal_validation"],
        "survival_validation": config["survival_validation"],
        "survival_sensitivity": config["survival_sensitivity"],
        "single_cell": config["single_cell"],
    }
    cohorts: dict[str, Any] = {}
    for role, accession in roles.items():
        uid = _esearch(accession)
        summary = _esummary(uid)
        text = _self_text(accession)
        cohorts[accession] = {
            "role": role,
            "title": summary.get("title"),
            "n_samples": int(summary.get("n_samples") or 0),
            "platform": _series_field(text, "platform_id"),
            "pubmed_ids": _series_fields(text, "pubmed_id"),
            "summary": summary.get("summary"),
            "uid": uid,
        }

    validation_accession = str(config["tumour_normal_validation"])
    matrix_path = download_series_matrix(validation_accession, cache_dir, refresh=refresh)
    cohorts[validation_accession]["composition"] = parse_series_matrix_metadata(matrix_path)

    single_cell_accession = str(config["single_cell"])
    cohorts[single_cell_accession]["supplementary_files"] = supplementary_file_inventory(
        single_cell_accession
    )

    return {
        "cohorts": cohorts,
        "cache_dir": str(cache_dir),
        "note": (
            "GSE10072 composition is computed from the series matrix header. "
            "Other cohort compositions are verified in Phase 1 against sample metadata."
        ),
    }
