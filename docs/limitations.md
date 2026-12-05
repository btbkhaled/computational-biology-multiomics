# Limitations

## Scientific

- **Tissue-context AUC.** The signature separates LUAD tumour from adjacent normal
  lung. This is not evidence of subtype discrimination, early detection or
  prospective clinical performance.
- **One discovery cohort.** TCGA-LUAD is observational and multi-site. Source-site
  and tumour-purity sensitivity analyses are not included in v1.
- **Outlier warnings.** DESeq2 flagged many rows with large Cook's distance, typical
  of TCGA heterogeneity. Default outlier replacement was used.
- **Platform loss.** GSE10072 uses GPL96; only 67/100 up and 68/100 down signature
  genes were recoverable.
- **Survival is exploratory.** GSE72094 Cox model is complete-case, adjusted for
  age/sex/stage, and not a validated prognostic model.
- **Single-cell labels are inherited.** Cell-type labels come from the original
  GSE131907 study. The 26,087-cell subset is cell-type-capped, not a full atlas.
- **Bulk signature is not cell-type-specific.** Single-cell scores are highest in
  tumour epithelium but appear across immune, stromal and endothelial compartments.
- **MOFA+ factors are not mechanisms.** CNV dominates variance; sex and age dominate
  clinical associations.
- **DepMap is a negative result.** No individual expression–dependency association
  survived FDR in 51 LUAD lines. HOXC10 is the strongest mean dependency but is not
  correlated with the signature.
- **Drug-target context is not a repurposing recommendation.** Open Targets rows
  describe available drugs, not efficacy in LUAD.

## Engineering

- Raw and intermediate data are gitignored; the repository ships scripts and
  compact artifacts, not a full data bundle.
- Pipeline execution requires network access to GDC, GEO, figshare and Open Targets.
- The dashboard is static. It does not run models or accept patient data.
- The current Docker image targets the dashboard; the full R/Bioconductor pipeline
  is reproducible through `uv` and `renv`/BiocManager but is not packaged in a
  single image yet.
- Version drift is possible if upstream resources change; manifests pin releases and
  checksums.

## Clinical / ethical

**Research use only.** The platform is not a medical device, diagnostic, prognostic
or treatment tool. It must not be used for patient management. All associations are
hypotheses generated from public data.
