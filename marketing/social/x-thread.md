# X / Twitter thread

**Image:** `marketing/assets/social-card.png` for post 1, then one screenshot per
feature post.

---

**1/9**

Most multi-omics projects stop at a UMAP and a pathway bar chart.

I built the rest: locked signature → independent validation → single-cell
localisation → MOFA+ → DepMap → a Next.js dashboard.

And I kept the negative result.

---

**2/9**

The question: in LUAD, which transcriptomic programmes distinguish tumour from
adjacent normal lung, are they reproducible, where are they expressed, and do the
genes matter in cancer cell lines?

One question. One evidence chain.

---

**3/9**

TCGA-LUAD discovery:
• 585 cases
• 576 selected RNA samples (517 tumour / 59 normal)
• DESeq2: 23,663 genes tested
• 17,806 at FDR < 0.05
• 4,284 up / 2,246 down at |log2FC| ≥ 1

The signature was frozen before validation.

---

**4/9**

GSE10072 validation:
• 107 samples: 58 tumour / 49 normal
• 33 paired patients
• AUC 0.999 (0.994–1.000)
• 67/100 up and 68/100 down genes recovered on GPL96

Tumour vs normal is strong tissue context — not a diagnostic test.

---

**5/9**

Exploratory survival in GSE72094:
• 393 patients / 113 events
• continuous signature score
• Cox adjusted for age, sex, stage
• C-index 0.699
• HR 1.46 (1.16–1.83), p = 0.001

Exploratory, not a prognostic model.

---

**6/9**

Single-cell GSE131907:
• 26,087-cell pre-specified subset
• 22 samples
• Harmony + Leiden → 26 clusters
• 87/100 up and 94/100 down signature genes present

Highest score in tumour epithelium, but present across immune/stromal compartments.
Localisation ≠ mechanism.

---

**7/9**

Multi-omics:
• 471 matched patients
• RNA + methylation + CNV + mutation
• MOFA+ 8 factors
• mean variance 29.8%
• CNV 56.4% / methylation 43.1% / RNA 16.6% / mutation 3.0%

Sex and age dominate clinical associations. Factors are not pathways.

---

**8/9**

DepMap 24Q4:
• 91 LUAD lines
• 51 with matched CRISPR + expression
• 186 signature genes
• **0 FDR-significant individual associations**
• top mean dependency HOXC10 (−0.32)

A negative result I chose to keep.

---

**9/9**

The dashboard:
• Overview
• Differential expression
• Pathways
• Single-cell
• Multi-omics
• DepMap
• Methods

Next.js + TypeScript + Recharts. Static data, no patient upload.

Research use only.

---

**Alt text:** Dark launch card for Multi-Omics Intelligence. Headline “From tumours
to mechanisms.” Metrics: 17,806 FDR < 0.05 genes, 0.999 validation AUC, 26,087
single cells, 471 multi-omics patients.
