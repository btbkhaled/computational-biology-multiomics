"""Audit the TCGA-LUAD release exposed by the Genomic Data Commons API."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterable
from typing import Any

from multiomics.audit.http import get_json

PAGE_SIZE = 2000


def _project_filter(project_id: str, extra: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    content: list[dict[str, Any]] = [
        {"op": "in", "content": {"field": "cases.project.project_id", "value": [project_id]}}
    ]
    if extra:
        content.extend(extra)
    return {"op": "and", "content": content}


def _facet_counts(payload: dict[str, Any], facet: str) -> dict[str, int]:
    buckets = payload.get("data", {}).get("aggregations", {}).get(facet, {}).get("buckets", [])
    return {str(bucket.get("key")): int(bucket.get("doc_count", 0)) for bucket in buckets}


def _query_facets(
    api: str,
    project_id: str,
    extra: list[dict[str, Any]],
    facets: str,
) -> dict[str, int]:
    payload = get_json(
        f"{api}/files",
        params={
            "filters": json.dumps(_project_filter(project_id, extra)),
            "facets": facets,
            "size": "0",
            "format": "JSON",
        },
    )
    return _facet_counts(payload, facets)


def _iter_files(
    api: str,
    project_id: str,
    extra: list[dict[str, Any]],
    *,
    expand: str | None = None,
    fields: str | None = None,
) -> Iterable[dict[str, Any]]:
    offset = 0
    while True:
        params: dict[str, Any] = {
            "filters": json.dumps(_project_filter(project_id, extra)),
            "from": str(offset),
            "size": str(PAGE_SIZE),
            "format": "JSON",
        }
        if expand:
            params["expand"] = expand
        if fields:
            params["fields"] = fields
        payload = get_json(f"{api}/files", params=params)
        hits = payload.get("data", {}).get("hits", [])
        if not hits:
            break
        yield from hits
        if len(hits) < PAGE_SIZE:
            break
        offset += PAGE_SIZE


def _file_size_gb(api: str, project_id: str, extra: list[dict[str, Any]]) -> tuple[int, float]:
    files = list(_iter_files(api, project_id, extra, fields="file_id,file_size"))
    total_bytes = sum(int(file.get("file_size") or 0) for file in files)
    return len(files), round(total_bytes / 1_000_000_000, 2)


def patient_from_submitter_id(submitter_id: str | None) -> str | None:
    """Convert a TCGA sample barcode (TCGA-44-6147-01A) to a patient barcode."""
    if not submitter_id or not submitter_id.startswith("TCGA-"):
        return None
    parts = submitter_id.split("-")
    if len(parts) < 3:
        return None
    return "-".join(parts[:3])


def _patients_from_files(
    api: str,
    project_id: str,
    extra: list[dict[str, Any]],
) -> tuple[set[str], dict[str, int]]:
    patients: set[str] = set()
    sample_types: dict[str, int] = defaultdict(int)
    for file in _iter_files(api, project_id, extra, expand="cases.samples"):
        for case in file.get("cases", []):
            for sample in case.get("samples", []):
                sample_type = str(sample.get("sample_type") or "unknown").lower()
                sample_types[sample_type] += 1
                patient = patient_from_submitter_id(sample.get("submitter_id"))
                if patient:
                    patients.add(patient)
    return patients, dict(sorted(sample_types.items()))


def _clinical_coverage(api: str, project_id: str) -> dict[str, Any]:
    payload = get_json(
        f"{api}/cases",
        params={
            "filters": json.dumps(
                {
                    "op": "in",
                    "content": {"field": "project.project_id", "value": [project_id]},
                }
            ),
            "fields": (
                "case_id,demographic.vital_status,demographic.days_to_death,"
                "diagnoses.ajcc_pathologic_stage,diagnoses.days_to_last_follow_up"
            ),
            "size": "2000",
            "format": "JSON",
        },
    )
    hits = payload.get("data", {}).get("hits", [])
    vital: dict[str, int] = defaultdict(int)
    stage_available = 0
    with_follow_up = 0
    dead_with_days_to_death = 0
    for case in hits:
        demographic = case.get("demographic") or {}
        status = str(demographic.get("vital_status") or "missing")
        vital[status] += 1
        diagnoses = case.get("diagnoses") or []
        if any(diagnosis.get("ajcc_pathologic_stage") for diagnosis in diagnoses):
            stage_available += 1
        if any(diagnosis.get("days_to_last_follow_up") is not None for diagnosis in diagnoses):
            with_follow_up += 1
        if status == "Dead" and demographic.get("days_to_death") is not None:
            dead_with_days_to_death += 1

    clinical_files, clinical_size_gb = _file_size_gb(
        api,
        project_id,
        [{"op": "in", "content": {"field": "data_type", "value": ["Clinical Supplement"]}}],
    )
    return {
        "cases": len(hits),
        "vital_status_counts": dict(sorted(vital.items())),
        "dead_with_days_to_death": dead_with_days_to_death,
        "stage_available": stage_available,
        "stage_missing": len(hits) - stage_available,
        "cases_with_diagnosis_follow_up": with_follow_up,
        "clinical_supplement_files": clinical_files,
        "clinical_supplement_size_gb": clinical_size_gb,
        "note": (
            "Diagnosis-level follow-up is sparse in the case API; censoring times "
            "for alive patients require parsing the GDC clinical supplement XML "
            "or using TCGAbiolinks. Death dates are available for deceased cases."
        ),
    }


def audit_gdc(config: dict[str, Any]) -> dict[str, Any]:
    """Return a reproducible snapshot of the TCGA-LUAD open data release."""
    api = str(config["api"]).rstrip("/")
    project_id = str(config["project_id"])

    project_payload = get_json(
        f"{api}/projects/{project_id}",
        params={"expand": "summary,summary.data_categories", "format": "JSON"},
    )
    project = project_payload.get("data", {})
    summary = project.get("summary", {})

    rna_config = config["rna"]
    rna_extra: list[dict[str, Any]] = [
        {"op": "in", "content": {"field": "data_type", "value": [rna_config["data_type"]]}},
        {
            "op": "in",
            "content": {
                "field": "experimental_strategy",
                "value": [rna_config["experimental_strategy"]],
            },
        },
    ]
    rna_files, rna_size_gb = _file_size_gb(api, project_id, rna_extra)
    rna_sample_types = _query_facets(
        api,
        project_id,
        rna_extra,
        "cases.samples.sample_type",
    )
    rna_workflows = _query_facets(api, project_id, rna_extra, "analysis.workflow_type")
    rna_patients, _ = _patients_from_files(api, project_id, rna_extra)

    methylation_extra: list[dict[str, Any]] = [
        {
            "op": "in",
            "content": {"field": "data_type", "value": [config["methylation"]["data_type"]]},
        }
    ]
    methylation_files, methylation_size_gb = _file_size_gb(api, project_id, methylation_extra)
    methylation_sample_types = _query_facets(
        api, project_id, methylation_extra, "cases.samples.sample_type"
    )
    methylation_patients, _ = _patients_from_files(api, project_id, methylation_extra)

    mutation_extra: list[dict[str, Any]] = [
        {"op": "in", "content": {"field": "data_type", "value": [config["mutation"]["data_type"]]}}
    ]
    mutation_files, mutation_size_gb = _file_size_gb(api, project_id, mutation_extra)
    mutation_sample_types = _query_facets(
        api, project_id, mutation_extra, "cases.samples.sample_type"
    )
    mutation_patients, _ = _patients_from_files(api, project_id, mutation_extra)

    cnv_config = config["copy_number"]
    cnv_extra: list[dict[str, Any]] = [
        {"op": "in", "content": {"field": "data_type", "value": [cnv_config["data_type"]]}},
        {
            "op": "in",
            "content": {"field": "analysis.workflow_type", "value": [cnv_config["workflow"]]},
        },
    ]
    cnv_files, cnv_size_gb = _file_size_gb(api, project_id, cnv_extra)
    cnv_sample_types = _query_facets(api, project_id, cnv_extra, "cases.samples.sample_type")
    cnv_patients, _ = _patients_from_files(api, project_id, cnv_extra)

    # Compute RNA tumour/normal pairing from sample-level metadata.
    rna_by_patient: dict[str, set[str]] = defaultdict(set)
    for file in _iter_files(api, project_id, rna_extra, expand="cases.samples"):
        for case in file.get("cases", []):
            for sample in case.get("samples", []):
                patient = patient_from_submitter_id(sample.get("submitter_id"))
                if patient:
                    rna_by_patient[patient].add(
                        str(sample.get("sample_type") or "unknown").lower()
                    )
    paired_patients = [
        patient
        for patient, types in rna_by_patient.items()
        if "primary tumor" in types and "solid tissue normal" in types
    ]
    normal_only_patients = sum(
        1 for types in rna_by_patient.values() if types == {"solid tissue normal"}
    )
    tumor_only_patients = sum(
        1 for types in rna_by_patient.values() if types == {"primary tumor"}
    )

    all_four = rna_patients & methylation_patients & mutation_patients & cnv_patients
    rna_meth_cnv = rna_patients & methylation_patients & cnv_patients
    rna_meth = rna_patients & methylation_patients

    return {
        "api": api,
        "project": {
            "project_id": project.get("project_id"),
            "name": project.get("name"),
            "state": project.get("state"),
            "case_count": summary.get("case_count"),
            "file_count": summary.get("file_count"),
            "file_size_tb": round(float(summary.get("file_size") or 0) / 1e12, 1),
        },
        "rna": {
            "files": rna_files,
            "size_gb": rna_size_gb,
            "workflows": rna_workflows,
            "sample_type_counts": rna_sample_types,
            "patients": len(rna_patients),
            "paired_tumour_normal_patients": len(paired_patients),
            "normal_only_patients": normal_only_patients,
            "tumor_only_patients": tumor_only_patients,
        },
        "methylation": {
            "files": methylation_files,
            "size_gb": methylation_size_gb,
            "sample_type_counts": methylation_sample_types,
            "patients": len(methylation_patients),
        },
        "mutation": {
            "files": mutation_files,
            "size_gb": mutation_size_gb,
            "sample_type_associations": mutation_sample_types,
            "patients": len(mutation_patients),
        },
        "copy_number": {
            "workflow": cnv_config["workflow"],
            "files": cnv_files,
            "size_gb": cnv_size_gb,
            "sample_type_associations": cnv_sample_types,
            "patients": len(cnv_patients),
        },
        "clinical": _clinical_coverage(api, project_id),
        "multiomics": {
            "rna_and_methylation_patients": len(rna_meth),
            "rna_methylation_and_cnv_patients": len(rna_meth_cnv),
            "rna_methylation_mutation_and_cnv_patients": len(all_four),
            "note": (
                "Patient counts are derived from TCGA sample barcodes; the all-four "
                "intersection is the primary multi-omics analysis set after matching "
                "and quality control."
            ),
        },
        "storage": {
            "selected_open_data_gb": round(
                rna_size_gb
                + methylation_size_gb
                + mutation_size_gb
                + cnv_size_gb,
                2,
            )
        },
    }
