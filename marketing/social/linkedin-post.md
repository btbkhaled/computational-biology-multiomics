# LinkedIn launch post

**Suggested image:** `marketing/assets/social-card.png` or a carousel from the
gallery: overview → DE → single-cell → multi-omics → DepMap.

---

Most multi-omics projects stop at a UMAP and a pathway bar chart.

I wanted to build the part that comes after: a locked signature, independent
validation, cellular localisation, multi-omics factors, dependency evidence — and
a dashboard that says what did **not** work.

**Multi-Omics Intelligence** is a reproducible LUAD platform built from public data.

What is inside:

→ 585 TCGA-LUAD cases / 576 selected RNA samples
→ 23,663 genes tested; 17,806 at FDR < 0.05
→ A frozen 200-gene tumour–normal signature
→ GSE10072 validation: AUC 0.999 (0.994–1.000)
→ GSE72094 exploratory survival: C-index 0.699, HR 1.46
→ 26,087 single cells, Harmony, 26 clusters
→ 471 matched patients, 4 omics views, 8 MOFA+ factors
→ DepMap 24Q4: **no FDR-significant individual expression–dependency association**

That last line matters. It would have been easy to show the “top hit” and move on.
With 51 LUAD lines and 186 signature genes, nothing survived multiple-testing
correction. Reporting that is more useful than hiding it.

Three lessons:

1. **A high AUC can still be unimpressive.** Tumour vs adjacent normal is strong
   tissue context, not a diagnostic test.
2. **Single-cell localisation is not mechanism.** A bulk signature appears across
   epithelial, immune and stromal compartments; labels come from the original study.
3. **Multi-omics factors are not pathways.** CNV dominated variance and sex/age
   dominated clinical associations in my MOFA+ run.

Stack: Python · R/Bioconductor · DESeq2 · Scanpy · Harmony · MOFA+ · DepMap ·
Next.js · TypeScript · Recharts.

Research use only — not a clinical or regulatory tool.

#ComputationalBiology #MultiOmics #Bioinformatics #RNASeq #SingleCell #LUAD
#CancerResearch #DataScience #NextJS #TypeScript
