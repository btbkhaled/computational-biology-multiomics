# 90-second demo script

**Goal:** show the evidence chain, not a tour of charts.

**Setup:** dashboard on `http://localhost:3000` or the Vercel URL, desktop viewport,
dark theme. Pre-open the overview.

---

## 0:00–0:10 — Hook

**Screen:** overview hero.

**Say:**
> “This is a LUAD multi-omics platform built from public data. The interesting part
> is not a single AUC — it is the chain: discovery, locked signature, independent
> validation, cellular localisation, multi-omics and dependency evidence.”

---

## 0:10–0:25 — Differential expression

**Click:** *Differential expression*.

**Say:**
> “DESeq2 on 557 TCGA samples tests 23,663 genes. 17,806 pass FDR < 0.05. The design,
> shrinkage, filtering and FDR rule are on the page next to the volcano. The
> signature was selected from this result and hashed before validation.”

---

## 0:25–0:40 — Validation

**Click:** *Overview*.

**Say:**
> “GSE10072 has 107 samples, 58 tumour and 49 normal, with 33 paired patients. The
> frozen signature gets AUC 0.999, CI 0.994–1.000. That is strong tissue context,
> not a diagnostic test — and the page says it.”

---

## 0:40–0:55 — Pathways

**Click:** *Pathways*.

**Say:**
> “Hallmark GSEA shows loss of TNFA, TGF-beta and inflammatory programmes, and gain
> of G2M and E2F proliferation. ORA and GSEA both keep leading-edge genes and FDR.”

---

## 0:55–1:10 — Single-cell

**Click:** *Single-cell*.

**Say:**
> “A 26,087-cell subset from GSE131907, Harmony by sample, 26 Leiden clusters. The
> bulk signature is highest in tumour epithelium, but it appears in other
> compartments too — localisation is not mechanism.”

---

## 1:10–1:25 — Multi-omics

**Click:** *Multi-omics*.

**Say:**
> “MOFA+ on 471 matched patients across RNA, methylation, CNV and mutation. Eight
> factors, mean 29.8% variance per view. CNV dominates, sex and age dominate clinical
> associations. These are latent axes, not pathways.”

---

## 1:25–1:35 — DepMap and close

**Click:** *DepMap*.

**Say:**
> “186 signature genes in 51 LUAD lines. No individual expression–dependency
> association survives FDR. The top mean dependency is HOXC10, but I report it as
> exploratory. That negative result is part of the product. Research use only.”

---

## Backup answers

**Why is AUC 0.999 not suspicious?**
> “Tumour versus adjacent normal lung is a strong tissue contrast. It is not a
> subtype classifier or a prospective clinical test. The high AUC is expected, and
> the limitation is stated.”

**Why no significant DepMap hit?**
> “Because I corrected across 186 genes and 51 cell lines. The honest answer is that
> no individual association survived FDR. I did not select the top p-value and call
> it a vulnerability.”

**Why does CNV dominate MOFA?**
> “Because copy-number variation is a strong, broad axis in TCGA. The factors are
> descriptive; I do not present them as transcriptomic mechanisms.”

**What is the causal claim?**
> “None. The platform separates association, dependency and causality. There is no
> wet-lab or perturbation validation.”
