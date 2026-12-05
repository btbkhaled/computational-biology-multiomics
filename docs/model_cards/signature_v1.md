# Model card — LUAD tumour–normal signature v1

## Intended use

Research prioritisation of a tumour–normal transcriptomic program in lung
adenocarcinoma. The signature is not a diagnostic, prognostic or treatment
decision tool.

## Training data

- TCGA-LUAD open-tier STAR counts.
- 557 samples in the DESeq2 model: 498 primary tumours and 59 solid tissue normals.
- One sample per patient per condition; clinical covariates sex and age.
- 23,663 genes tested after independent filtering.
- Ensembl 116 / GRCh38.p14; MSigDB 2026.2.Hs.

## Selection

- DESeq2 tumour vs normal, apeglm shrinkage, BH FDR.
- Protein-coding genes only.
- Exclude sex-chromosome, ribosomal, mitochondrial and haemoglobin genes.
- FDR < 0.05, |log2FC| ≥ 1.
- Top 100 up and 100 down by shrunken log2FC.
- Frozen SHA-256: `83f8be578c2f169871818dd80af2b4a558560e42057f033261d309bf61424261`.

## Validation

| Cohort | n | AUC | 95% CI | Genes recovered |
|---|---:|---:|---|---:|
| GSE10072 | 107 (58 tumour / 49 normal) | **0.999** | 0.994–1.000 | 67 up / 68 down |

The AUC reflects tumour-versus-normal tissue context, not subtype discrimination or
prospective clinical performance.

## Survival association (exploratory)

GSE72094, continuous score, Cox adjusted for age, sex and stage: C-index 0.699,
HR 1.46 (1.16–1.83), p = 0.001, 393 patients / 113 events. Not a validated
prognostic model.

## Limitations

- Single discovery cohort; one independent tumour/normal cohort.
- Older Affymetrix platform loses one third of genes.
- Source-site and purity sensitivity analyses are not included in this release.
- DESeq2 outlier warnings are documented.
- Bulk signature is not cell-type-specific; single-cell scores are highest in
  tumour epithelium but appear across compartments.

## Ethical / clinical statement

Research use only. No clinical validation, regulatory review or prospective
evidence. Do not use for patient management.
