"""Audit annotation and dependency resources pinned for the project."""

from __future__ import annotations

import csv
import io
import re
from typing import Any

from multiomics.audit.http import get_json, get_text, head_status

MSIGDB_RELEASES = re.compile(r'href="(\d{4}\.\d+\.Hs)/"')


def latest_msigdb_release(directory_html: str) -> str:
    """Return the newest human MSigDB release from a directory listing."""
    releases: list[str] = MSIGDB_RELEASES.findall(directory_html)
    if not releases:
        raise ValueError("No human MSigDB releases found in directory listing")
    selected: str = max(
        releases,
        key=lambda value: tuple(int(part) for part in value.split(".")[:2]),
    )
    return selected


def depmap_release_rows(catalogue_csv: str) -> list[dict[str, str]]:
    """Parse the DepMap no-captcha file catalogue."""
    return list(csv.DictReader(io.StringIO(catalogue_csv)))


def latest_depmap_release(rows: list[dict[str, str]]) -> dict[str, Any]:
    """Select the newest DepMap Public release and a few key files."""
    public_rows = [row for row in rows if (row.get("release") or "").startswith("DepMap Public")]
    if not public_rows:
        raise ValueError("No DepMap Public releases found")
    latest_release = max(public_rows, key=lambda row: row.get("release_date") or "")
    release_rows = [row for row in public_rows if row["release"] == latest_release["release"]]
    wanted = {
        "Model.csv",
        "CRISPRGeneEffect.csv",
        "CRISPRGeneDependency.csv",
        "OmicsExpressionTPMLogp1HumanProteinCodingGenes.csv",
    }
    files = {
        row["filename"]: {
            "md5": row.get("md5_hash"),
            "url": row.get("url") or None,
        }
        for row in release_rows
        if row.get("filename") in wanted
    }
    return {
        "release": latest_release["release"],
        "release_date": latest_release["release_date"],
        "files": files,
        "note": (
            "The no-captcha catalogue provides release metadata and checksums but "
            "not download URLs for the current release. Model.csv must be obtained "
            "through the DepMap portal after accepting its terms."
        ),
    }


def audit_resources(config: dict[str, Any]) -> dict[str, Any]:
    """Return the pinned versions of annotation and dependency resources."""
    ensembl = get_json(str(config["ensembl_software_api"]))
    assembly = get_json(str(config["ensembl_assembly_api"]))

    msigdb_html = get_text(str(config["msigdb_release_index"]))
    msigdb_release = latest_msigdb_release(msigdb_html)
    hallmark_url = (
        "https://data.broadinstitute.org/gsea-msigdb/msigdb/release/"
        f"{msigdb_release}/h.all.v{msigdb_release}.symbols.gmt"
    )

    depmap_rows = depmap_release_rows(get_text(str(config["depmap_catalogue"])))
    depmap = latest_depmap_release(depmap_rows)

    return {
        "ensembl": {
            "release": ensembl.get("release"),
            "assembly": assembly.get("assembly_name"),
            "assembly_accession": assembly.get("assembly_accession"),
        },
        "msigdb": {
            "release": msigdb_release,
            "hallmark_url": hallmark_url,
            "hallmark_head": head_status(hallmark_url),
        },
        "depmap": depmap,
        "configured": {
            "open_targets_release": config.get("open_targets_release"),
            "chembl_release": config.get("chembl_release"),
        },
        "note": (
            "Versions are pinned at audit time. Resource versions are re-checked "
            "before every release and stored with the analysis manifest."
        ),
    }
