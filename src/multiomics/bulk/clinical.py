"""Build the TCGA-LUAD clinical table from the GDC case API."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Any

from multiomics.audit.http import get_json

CASE_FIELDS = (
    "submitter_id,demographic.sex_at_birth,demographic.age_at_index,"
    "demographic.vital_status,demographic.days_to_death,"
    "diagnoses.ajcc_pathologic_stage,diagnoses.primary_diagnosis"
)


def fetch_clinical(api: str, project_id: str) -> list[dict[str, Any]]:
    payload = get_json(
        f"{api.rstrip('/')}/cases",
        params={
            "filters": (
                '{"op":"in","content":{"field":"project.project_id","value":["'
                + project_id
                + '"]}}'
            ),
            "expand": "diagnoses,demographic,tissue_source_site",
            "size": "2000",
            "format": "JSON",
        },
    )
    hits = payload.get("data", {}).get("hits", [])
    rows: list[dict[str, Any]] = []
    for case in hits:
        demographic = case.get("demographic") or {}
        diagnoses = case.get("diagnoses") or []
        stage = next(
            (
                diagnosis.get("ajcc_pathologic_stage")
                for diagnosis in diagnoses
                if diagnosis.get("ajcc_pathologic_stage")
            ),
            None,
        )
        primary_diagnosis = next(
            (
                diagnosis.get("primary_diagnosis")
                for diagnosis in diagnoses
                if diagnosis.get("primary_diagnosis")
            ),
            None,
        )
        site = case.get("tissue_source_site") or {}
        rows.append(
            {
                "patient": case.get("submitter_id"),
                "case_id": case.get("case_id") or case.get("id"),
                "sex": demographic.get("sex_at_birth"),
                "age": demographic.get("age_at_index"),
                "vital_status": demographic.get("vital_status"),
                "days_to_death": demographic.get("days_to_death"),
                "stage": stage,
                "primary_diagnosis": primary_diagnosis,
                "tissue_source_site": site.get("code") or site.get("name"),
            }
        )
    return rows


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = (
        list(rows[0].keys())
        if rows
        else [
            "patient",
            "case_id",
            "sex",
            "age",
            "vital_status",
            "days_to_death",
            "stage",
            "primary_diagnosis",
            "tissue_source_site",
        ]
    )
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch TCGA-LUAD clinical data.")
    parser.add_argument("--api", default="https://api.gdc.cancer.gov")
    parser.add_argument("--project", default="TCGA-LUAD")
    parser.add_argument(
        "--output", type=Path, default=Path("data/processed/tcga_luad/clinical.csv")
    )
    args = parser.parse_args()

    rows = fetch_clinical(args.api, args.project)
    write_csv(rows, args.output)
    print(f"Wrote {len(rows)} clinical records to {args.output}")


if __name__ == "__main__":
    main()
