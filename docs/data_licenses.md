# Data licences and attribution

**Status:** Phase 0 registry. Verify every entry again before public release or
redistribution. This is not legal advice.

No raw or patient-level data is committed to this repository.

---

## TCGA / GDC

- **Data:** TCGA-LUAD open-tier RNA-seq, methylation, mutation, copy number and
  clinical data.
- **Access:** open tier through the Genomic Data Commons; no controlled-access
  raw sequences are used.
- **Terms:** NIH Genomic Data Sharing Policy and the TCGA data usage policy.
- **Attribution:** cite TCGA Research Network and the GDC.
- **Redistribution:** derived, non-identifiable summary results may be published;
  raw files are downloaded by the user, not rehosted.

Links:

- <https://www.cancer.gov/tcga>
- <https://portal.gdc.cancer.gov/>
- <https://gdc.cancer.gov/access-data/data-access-processes-and-tools>

---

## NCBI GEO

- **Data:** GSE10072, GSE72094, GSE68465, GSE131907.
- **Access:** public.
- **Terms:** individual series and platforms may carry their own conditions; the
  project cites the series accession and associated publication.
- **Redistribution:** raw series matrices and single-cell matrices are not
  committed. Derived summaries may be published with accession-level attribution.

Links:

- <https://www.ncbi.nlm.nih.gov/geo/>
- GSE10072: <https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE10072>
- GSE72094: <https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE72094>
- GSE68465: <https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE68465>
- GSE131907: <https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE131907>

---

## DepMap

**Important:** the licence changed after 24Q4.

- **Audited release:** DepMap Public **26Q3** (2026-09-30).
- **Analysis release:** DepMap Public **24Q4** (CC BY 4.0) for the public
  dependency layer, because 26Q3 is not redistributable under CC BY 4.0.
- **Terms for 26Q3:** research use only; commercial use is excluded without a
  separate licence. The current terms restrict direct sale, incorporation into a
  product, and use to train or enhance models other than for internal research or
  non-profit research sharing.
- **Attribution:** acknowledge the Broad Institute and cite the exact DepMap
  release.
- **Redistribution:** do not commit raw DepMap files. If DepMap data are rehosted,
  the full terms must be reposted and users required to follow them.
- **Public-repository fallback:** if the final repository needs a clearly
  redistributable dependency layer, use **DepMap Public 24Q4** (CC BY 4.0) or
  provide download-only scripts for 26Q3.

Links:

- <https://depmap.org/portal/>
- <https://depmap.org/portal/terms/>
- <https://forum.depmap.org/t/announcing-the-26q3-release/4692>

---

## MSigDB

- **Pinned release:** **2026.2.Hs**.
- **Terms:** MSigDB releases from v2022.1 onward are generally available under
  CC BY 4.0, with additional restrictions for some collections (notably KEGG and
  BioCarta-derived sets).
- **Planned collections:** Hallmark, Reactome and GO Biological Process. Avoid
  KEGG legacy and restricted sub-collections unless their terms are reviewed.
- **Attribution:** cite the Broad Institute and the exact MSigDB release.

Links:

- <https://www.gsea-msigdb.org/gsea/msigdb/>
- <https://www.gsea-msigdb.org/gsea/msigdb_license_terms.jsp>

---

## Ensembl / GENCODE

- **Pinned release:** Ensembl **116**, GRCh38.p14.
- **Terms:** Ensembl data are open; cite Ensembl and the GENCODE release used for
  gene models.
- **Redistribution:** annotation extracts may be included with attribution.

Links:

- <https://www.ensembl.org/>
- <https://www.gencodegenes.org/>

---

## Open Targets and ChEMBL

- **Open Targets:** release 26.09 configured for drug–target evidence.
- **ChEMBL:** release 37, via Open Targets and/or the ChEMBL API.
- **Terms:** cite the platform and release; check the current Open Targets and
  ChEMBL licences before redistributing derived tables.
- **Redistribution:** store only the fields needed for the candidate evidence
  table, with source attribution.

Links:

- <https://platform.opentargets.org/>
- <https://www.ebi.ac.uk/chembl/>

---

## Code

- **Planned licence:** MIT for original code.
- **Excluded:** third-party data, model weights and gene sets retain their own
  terms and are not relicensed by the project.

---

## Public-release checklist

- [ ] Re-check every resource release and licence.
- [ ] Confirm no raw data, credentials or patient-level files are tracked.
- [ ] Confirm DepMap-derived tables comply with the current terms.
- [ ] Include the required attribution and release citations.
- [ ] Include the research-use-only disclaimer.
