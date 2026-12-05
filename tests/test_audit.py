from __future__ import annotations

import gzip
from pathlib import Path

from multiomics.audit.gdc import patient_from_submitter_id
from multiomics.audit.geo import parse_series_matrix_metadata
from multiomics.audit.resources import latest_depmap_release, latest_msigdb_release


def test_patient_from_tcga_barcode() -> None:
    assert patient_from_submitter_id("TCGA-44-6147-01A") == "TCGA-44-6147"
    assert patient_from_submitter_id("TCGA-44-6147-11A") == "TCGA-44-6147"
    assert patient_from_submitter_id("not-a-tcga-barcode") is None
    assert patient_from_submitter_id(None) is None


def test_latest_msigdb_release() -> None:
    html = """
    <a href="2025.1.Hs/">2025.1.Hs/</a>
    <a href="2026.1.Hs/">2026.1.Hs/</a>
    <a href="2026.2.Hs/">2026.2.Hs/</a>
    <a href="2026.2.Mm/">2026.2.Mm/</a>
    """
    assert latest_msigdb_release(html) == "2026.2.Hs"


def test_latest_depmap_release() -> None:
    rows = [
        {
            "release": "DepMap Public 26Q1",
            "release_date": "2026-04-01",
            "filename": "Model.csv",
            "url": "",
            "md5_hash": "old",
        },
        {
            "release": "DepMap Public 26Q3",
            "release_date": "2026-09-30",
            "filename": "Model.csv",
            "url": "",
            "md5_hash": "new",
        },
        {
            "release": "DepMap Public 26Q3",
            "release_date": "2026-09-30",
            "filename": "CRISPRGeneEffect.csv",
            "url": "",
            "md5_hash": "crispr",
        },
    ]
    selected = latest_depmap_release(rows)
    assert selected["release"] == "DepMap Public 26Q3"
    assert selected["files"]["Model.csv"]["md5"] == "new"
    assert "CRISPRGeneEffect.csv" in selected["files"]


def test_parse_series_matrix_metadata(tmp_path: Path) -> None:
    matrix = tmp_path / "GSE_TEST_series_matrix.txt.gz"
    header = "\n".join(
        [
            "!Sample_title\t"
            '"Lung Tumor_GT001"\t"Normal Lung_GT001"\t'
            '"Lung Tumor_GT002"\t"Normal Lung_GT002"',
            "!Sample_source_name_ch1\t"
            '"Adenocarcinoma of the Lung"\t"Normal Lung Tissue"\t'
            '"Adenocarcinoma of the Lung"\t"Normal Lung Tissue"',
            "!Sample_characteristics_ch1\t"
            '"Gender: Male"\t"Gender: Male"\t'
            '"Gender: Female"\t"Gender: Female"',
            "!series_matrix_table_begin",
            '"ID_REF"\t"GSM1"\t"GSM2"\t"GSM3"\t"GSM4"',
            '"gene"\t1\t2\t3\t4',
            "!series_matrix_table_end",
        ]
    )
    with gzip.open(matrix, "wt", encoding="utf-8") as handle:
        handle.write(header)

    metadata = parse_series_matrix_metadata(matrix)
    assert metadata["samples"] == 4
    assert metadata["tumour_samples"] == 2
    assert metadata["normal_samples"] == 2
    assert metadata["paired_patients"] == 2
    assert metadata["source_counts"]["Adenocarcinoma of the Lung"] == 2
    assert metadata["matrix_size_bytes"] > 0
    assert metadata["matrix_size_mb"] >= 0
    assert len(metadata["matrix_sha256"]) == 64
