"""Build matched multi-omics views and fit MOFA+."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from mofapy2.run.entry_point import entry_point
from scipy.stats import mannwhitneyu, spearmanr
from statsmodels.stats.multitest import multipletests

VIEW_NAMES = ["RNA", "Methylation", "CNV", "Mutation"]
NON_SYNONYMOUS = {
    "Missense_Mutation",
    "Nonsense_Mutation",
    "Frame_Shift_Del",
    "Frame_Shift_Ins",
    "Splice_Site",
    "In_Frame_Del",
    "In_Frame_Ins",
    "Nonstop_Mutation",
    "Translation_Start_Site",
    "Start_Codon_SNP",
}


def _manifest_files(manifest_path: Path, dataset: str) -> dict[str, dict[str, Any]]:
    rows = json.loads(manifest_path.read_text(encoding="utf-8"))
    selected: dict[str, dict[str, Any]] = {}
    for row in rows:
        if row.get("dataset") != dataset:
            continue
        sample_types = {str(value).lower() for value in row.get("sample_types", [])}
        if "primary tumor" not in sample_types:
            continue
        for patient in row.get("patients", []):
            selected.setdefault(patient, row)
    return selected


def _read_methylation(path: Path) -> pd.Series:
    frame = pd.read_csv(
        path,
        sep="\t",
        header=None,
        names=["probe", "beta"],
        dtype={"probe": str, "beta": float},
    )
    return frame.drop_duplicates("probe").set_index("probe")["beta"]


def build_methylation_view(
    files: dict[str, dict[str, Any]],
    patients: list[str],
    raw_root: Path,
    *,
    pilot_size: int = 40,
    n_probes: int = 8000,
) -> pd.DataFrame:
    pilot_patients = patients[:: max(1, len(patients) // pilot_size)][:pilot_size]
    pilot = pd.concat(
        {
            patient: _read_methylation(raw_root / "methylation" / files[patient]["file_name"])
            for patient in pilot_patients
        },
        axis=1,
    )
    coverage = pilot.notna().mean(axis=1)
    variance = pilot.var(axis=1, skipna=True)
    selected = variance[coverage >= 0.8].sort_values(ascending=False).head(n_probes).index
    print(f"  methylation pilot {pilot.shape}; selected {len(selected)} probes")

    columns: dict[str, pd.Series] = {}
    for index, patient in enumerate(patients, start=1):
        series = _read_methylation(raw_root / "methylation" / files[patient]["file_name"])
        columns[patient] = series.reindex(selected)
        if index % 100 == 0:
            print(f"  methylation {index}/{len(patients)}")
    view = pd.DataFrame(columns)
    view = view.fillna(view.mean(axis=1))
    return view.T


def build_cnv_view(
    files: dict[str, dict[str, Any]],
    patients: list[str],
    raw_root: Path,
    *,
    n_genes: int = 5000,
) -> pd.DataFrame:
    columns: dict[str, pd.Series] = {}
    for index, patient in enumerate(patients, start=1):
        path = raw_root / "copy_number" / files[patient]["file_name"]
        frame = pd.read_csv(path, sep="\t", usecols=["gene_name", "copy_number"])
        frame = frame.dropna(subset=["copy_number"]).drop_duplicates("gene_name")
        columns[patient] = frame.set_index("gene_name")["copy_number"]
        if index % 100 == 0:
            print(f"  CNV {index}/{len(patients)}")
    view = pd.DataFrame(columns).T
    view = view.fillna(view.median(axis=0))
    variance = view.var(axis=0)
    selected = variance.sort_values(ascending=False).head(n_genes).index
    return view[selected]


def build_mutation_view(
    files: dict[str, dict[str, Any]],
    patients: list[str],
    raw_root: Path,
    *,
    n_genes: int = 400,
) -> pd.DataFrame:
    mutations: dict[str, set[str]] = {}
    for index, patient in enumerate(patients, start=1):
        path = raw_root / "mutation" / files[patient]["file_name"]
        frame = pd.read_csv(
            path,
            sep="\t",
            comment="#",
            compression="gzip",
            usecols=["Hugo_Symbol", "Variant_Classification"],
            dtype=str,
            low_memory=False,
        )
        frame = frame[
            frame["Variant_Classification"].isin(NON_SYNONYMOUS) & frame["Hugo_Symbol"].notna()
        ]
        mutations[patient] = set(frame["Hugo_Symbol"].str.upper())
        if index % 100 == 0:
            print(f"  mutation {index}/{len(patients)}")
    all_genes = sorted({gene for genes in mutations.values() for gene in genes})
    frequency = {
        gene: sum(gene in mutations[patient] for patient in patients) / len(patients)
        for gene in all_genes
    }
    selected = [
        gene
        for gene, value in sorted(frequency.items(), key=lambda item: item[1], reverse=True)
        if 0.03 <= value <= 0.8
    ][:n_genes]
    return pd.DataFrame(
        {
            patient: [1.0 if gene in mutations[patient] else 0.0 for gene in selected]
            for patient in patients
        },
        index=selected,
    ).T


def _clinical_frame(samples_path: Path, patients: list[str]) -> pd.DataFrame:
    samples = pd.read_csv(samples_path)
    samples = samples[samples["condition"] == "tumor"].drop_duplicates("patient")
    samples = samples.set_index("patient").reindex(patients)
    stage_map = {
        "Stage IA": 1,
        "Stage IB": 1,
        "Stage I": 1,
        "Stage IIA": 2,
        "Stage IIB": 2,
        "Stage II": 2,
        "Stage IIIA": 3,
        "Stage IIIB": 3,
        "Stage III": 3,
        "Stage IV": 4,
    }
    return pd.DataFrame(
        {
            "age": pd.to_numeric(samples["age"], errors="coerce"),
            "sex": samples["sex"],
            "stage": samples["stage"].map(stage_map),
        },
        index=patients,
    )


def fit_mofa(
    views: dict[str, pd.DataFrame],
    patients: list[str],
    clinical: pd.DataFrame,
    output_dir: Path,
    *,
    factors: int = 8,
) -> dict[str, Any]:
    matrices = []
    features = []
    likelihoods = []
    for name in VIEW_NAMES:
        view = views[name].reindex(patients).copy()
        if name == "RNA" or name in {"Methylation", "CNV"}:
            view = view.sub(view.mean(axis=0), axis=1).div(
                view.std(axis=0).replace(0, np.nan), axis=1
            )
        view = view.fillna(0.0)
        matrices.append([view.to_numpy(dtype=np.float32)])
        features.append([f"{name}:{feature}" for feature in view.columns])
        likelihoods.append("bernoulli" if name == "Mutation" else "gaussian")

    ent = entry_point()
    ent.set_data_matrix(
        matrices,
        likelihoods=likelihoods,
        views_names=VIEW_NAMES,
        groups_names=["LUAD"],
        samples_names=[patients],
        features_names=features,
    )
    ent.set_model_options(factors=factors, spikeslab_weights=True, ard_weights=True)
    ent.set_train_options(
        iter=500,
        convergence_mode="fast",
        seed=42,
        verbose=False,
        quiet=True,
    )
    ent.build()
    ent.run()
    ent.save(str(output_dir / "mofa_model.hdf5"))

    expectations = ent.model.getExpectations()
    factor_scores = np.asarray(expectations["Z"]["E"], dtype=float)
    weights = [
        np.asarray(expectations["W"][index]["E"], dtype=float) for index in range(len(VIEW_NAMES))
    ]
    variance = np.asarray(ent.model.calculate_variance_explained()[0], dtype=float)
    factor_names = [f"Factor {index + 1}" for index in range(factor_scores.shape[1])]
    if variance.shape[0] == len(VIEW_NAMES) and variance.shape[1] == len(factor_names):
        variance = variance.T
    factor_frame = pd.DataFrame(factor_scores, index=patients, columns=factor_names)
    factor_frame = factor_frame.join(clinical)

    variance_rows = []
    for factor_index, factor_name in enumerate(factor_names):
        for view_index, view_name in enumerate(VIEW_NAMES):
            variance_rows.append(
                {
                    "factor": factor_name,
                    "view": view_name,
                    "r2": float(variance[factor_index, view_index]),
                }
            )
    variance_frame = pd.DataFrame(variance_rows)
    variance_frame.to_csv(output_dir / "mofa_variance.csv", index=False)

    loading_rows = []
    for view_index, view_name in enumerate(VIEW_NAMES):
        view_weight = weights[view_index]
        view_features = features[view_index]
        for factor_index, factor_name in enumerate(factor_names):
            column = view_weight[:, factor_index]
            top_index = int(np.argmax(np.abs(column)))
            loading_rows.append(
                {
                    "factor": factor_name,
                    "view": view_name,
                    "feature": view_features[top_index],
                    "loading": float(column[top_index]),
                }
            )
    loading_frame = pd.DataFrame(loading_rows)
    loading_frame.to_csv(output_dir / "mofa_top_loadings.csv", index=False)

    association_rows = []
    for factor_name in factor_names:
        for trait in ["age", "stage"]:
            pair = factor_frame[[factor_name, trait]].dropna()
            if len(pair) >= 10:
                test = spearmanr(pair[factor_name], pair[trait])
                association_rows.append(
                    {
                        "factor": factor_name,
                        "trait": trait,
                        "statistic": float(test.statistic),
                        "p": float(test.pvalue),
                    }
                )
        pair = factor_frame[[factor_name, "sex"]].dropna()
        if pair["sex"].nunique() == 2:
            groups = [
                pair.loc[pair["sex"] == value, factor_name].to_numpy()
                for value in pair["sex"].unique()
            ]
            test = mannwhitneyu(groups[0], groups[1], alternative="two-sided")
            association_rows.append(
                {
                    "factor": factor_name,
                    "trait": "sex",
                    "statistic": float(test.statistic),
                    "p": float(test.pvalue),
                }
            )
    association_frame = pd.DataFrame(association_rows)
    association_frame["fdr"] = multipletests(association_frame["p"], method="fdr_bh")[1]
    association_frame = association_frame.sort_values("fdr")
    association_frame.to_csv(output_dir / "mofa_associations.csv", index=False)

    factor_frame.to_csv(output_dir / "mofa_factors.csv")
    variance_totals = variance_frame.groupby("view")["r2"].sum().sort_values(ascending=False)
    summary = {
        "samples": len(patients),
        "views": len(VIEW_NAMES),
        "features": {name: int(views[name].shape[1]) for name in VIEW_NAMES},
        "factors": int(factor_scores.shape[1]),
        "variance": float(variance_totals.iloc[0]),
        "variance_by_view": {name: float(value) for name, value in variance_totals.items()},
        "top_factor": str(variance_frame.groupby("factor")["r2"].sum().idxmax()),
        "associations": int(len(association_frame)),
        "significant_associations_fdr_0_05": int((association_frame["fdr"] < 0.05).sum()),
        "note": (
            "MOFA+ factors are latent axes of multi-omics covariation. "
            "Clinical associations are exploratory and do not establish causality."
        ),
    }
    (output_dir / "mofa_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Build multi-omics views and fit MOFA+.")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("data/manifests/tcga_files_multiomics.json"),
    )
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw/tcga"))
    parser.add_argument(
        "--samples",
        type=Path,
        default=Path("data/processed/tcga_luad/samples.csv"),
    )
    parser.add_argument(
        "--vst",
        type=Path,
        default=Path("data/processed/tcga_luad/vst_top2000.tsv.gz"),
    )
    parser.add_argument(
        "--counts",
        type=Path,
        default=Path("data/processed/tcga_luad/counts.tsv.gz"),
        help="Count matrix used to map Ensembl gene IDs to symbols.",
    )
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/multiomics"))
    args = parser.parse_args()

    samples = pd.read_csv(args.samples)
    tumor = samples[samples["condition"] == "tumor"].drop_duplicates("patient")
    vst = pd.read_csv(args.vst, sep="\t").set_index("gene_id")
    patient_to_sample = tumor.set_index("patient")["sample"]
    rna_patients = {
        patient for patient, sample in patient_to_sample.items() if sample in vst.columns
    }
    methylation_files = _manifest_files(args.manifest, "methylation")
    cnv_files = _manifest_files(args.manifest, "copy_number")
    mutation_files = _manifest_files(args.manifest, "mutation")
    common = sorted(rna_patients & set(methylation_files) & set(cnv_files) & set(mutation_files))
    print(f"Matched patients: {len(common)}")

    rna_samples = patient_to_sample.loc[common].tolist()
    rna_view = vst[rna_samples].T
    rna_view.index = common
    gene_map = (
        pd.read_csv(args.counts, sep="\t", usecols=["gene_id", "gene_name"])
        .dropna()
        .drop_duplicates("gene_id")
        .set_index("gene_id")["gene_name"]
        .to_dict()
    )
    rna_view = rna_view.rename(columns=gene_map)
    rna_view = rna_view.loc[:, ~rna_view.columns.duplicated()]
    rna_view.columns = [str(column) for column in rna_view.columns]
    print(f"RNA view: {rna_view.shape}")

    print("Building methylation view...")
    methylation = build_methylation_view(methylation_files, common, args.raw_root)
    print(f"Methylation view: {methylation.shape}")
    print("Building CNV view...")
    cnv = build_cnv_view(cnv_files, common, args.raw_root)
    print(f"CNV view: {cnv.shape}")
    print("Building mutation view...")
    mutations = build_mutation_view(mutation_files, common, args.raw_root)
    print(f"Mutation view: {mutations.shape}")

    clinical = _clinical_frame(args.samples, common)
    views = {
        "RNA": rna_view,
        "Methylation": methylation,
        "CNV": cnv,
        "Mutation": mutations,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary = fit_mofa(views, common, clinical, args.output_dir)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
