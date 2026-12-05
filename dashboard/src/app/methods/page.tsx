import Link from "next/link";
import {
  ArrowLeft,
  ArrowUpRight,
  CheckCircle2,
  Database,
  GitCompareArrows,
  Layers,
  Microscope,
  ShieldCheck,
} from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { TableShell } from "@/components/ui/stat";

const sources = [
  ["TCGA-LUAD", "GDC open tier", "RNA-seq · methylation · mutation · CNV · clinical"],
  ["GSE10072", "GEO · GPL96", "58 tumour / 49 normal / 33 paired"],
  ["GSE72094", "GEO · GPL15048", "442 LUAD · exploratory survival"],
  ["GSE131907", "GEO · GPL16791", "Single-cell atlas · tumour / normal lung subset"],
  ["DepMap 24Q4", "Broad / figshare", "CRISPR Chronos · LUAD cell lines"],
  ["Ensembl 116", "GENCODE", "GRCh38.p14 annotation"],
  ["MSigDB 2026.2.Hs", "Broad", "Hallmark · Reactome · GO BP"],
];

const steps = [
  {
    icon: Database,
    title: "01 · Audit and freeze",
    body: "Open-tier counts, clinical fields, GEO composition and resource versions are audited before modelling. The manifest stores checksums and access dates.",
  },
  {
    icon: GitCompareArrows,
    title: "02 · Differential expression",
    body: "DESeq2 with condition, sex and age. Independent filtering, apeglm shrinkage, BH FDR. A sensitivity analysis adds source site and purity proxies.",
  },
  {
    icon: Layers,
    title: "03 · Lock the signature",
    body: "Top 100 up / 100 down genes with FDR < 0.05 and |log2FC| ≥ 1. Sex, ribosomal, mitochondrial and haemoglobin genes are excluded. Hash stored before validation.",
  },
  {
    icon: Microscope,
    title: "04 · Validate and localise",
    body: "GSE10072 is scored without refitting. GSE131907 is processed with Scanpy, Harmony and published cell-type labels; signature scores are compared by compartment.",
  },
  {
    icon: Layers,
    title: "05 · Integrate",
    body: "MOFA+ on matched RNA, methylation, CNV and mutation views. Factor variance and clinical associations are reported with FDR; factors are not mechanisms.",
  },
  {
    icon: ShieldCheck,
    title: "06 · Translate carefully",
    body: "DepMap expression–dependency associations and Open Targets drug evidence are prioritisation signals. No causal or clinical claim is made.",
  },
];

export default function MethodsPage() {
  return (
    <div className="mx-auto w-full max-w-[1200px] px-4 py-10 sm:px-6 lg:px-8">
      <Link href="/" className="mb-6 inline-flex items-center gap-1.5 text-[10px] text-muted hover:text-primary">
        <ArrowLeft className="size-3" /> Overview
      </Link>
      <Badge variant="default" className="gap-1.5">
        <GitCompareArrows className="size-3" /> Scientific protocol
      </Badge>
      <h1 className="mt-3 text-3xl font-semibold tracking-tight">How the evidence is produced</h1>
      <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted">
        The platform is deliberately conservative: one discovery cohort, one locked
        signature, one independent tumour/normal validation and explicit uncertainty.
        Every displayed number traces to a versioned artifact.
      </p>

      <div className="mt-8 grid gap-4 sm:grid-cols-2">
        {steps.map((step) => {
          const Icon = step.icon;
          return (
            <Card key={step.title} className="bg-card/50">
              <CardContent className="pt-5">
                <div className="flex items-center gap-2">
                  <span className="grid size-8 place-items-center rounded-lg border border-primary/20 bg-primary/10 text-primary">
                    <Icon className="size-4" />
                  </span>
                  <h2 className="text-sm font-medium">{step.title}</h2>
                </div>
                <p className="mt-3 text-[10px] leading-relaxed text-muted">{step.body}</p>
              </CardContent>
            </Card>
          );
        })}
      </div>

      <Card className="mt-8 bg-card/50">
        <CardHeader>
          <h2 className="text-sm font-medium">Data sources and pinned releases</h2>
        </CardHeader>
        <CardContent>
          <TableShell>
            <table className="w-full min-w-[620px] text-left text-[10px]">
              <thead>
                <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
                  <th className="pb-2 pr-3 font-medium">Source</th>
                  <th className="pb-2 pr-3 font-medium">Release / access</th>
                  <th className="pb-2 font-medium">Use</th>
                </tr>
              </thead>
              <tbody>
                {sources.map(([source, release, use]) => (
                  <tr key={source} className="border-b border-border/30 last:border-0">
                    <td className="py-2 pr-3 font-medium text-foreground">{source}</td>
                    <td className="py-2 pr-3 font-mono text-[9px] text-muted">{release}</td>
                    <td className="py-2 text-muted">{use}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </TableShell>
        </CardContent>
      </Card>

      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        <Card className="bg-card/50">
          <CardHeader><h2 className="text-sm font-medium">Primary parameters</h2></CardHeader>
          <CardContent className="space-y-2 text-[10px] leading-relaxed text-muted">
            <p><span className="text-foreground">Contrast</span> — primary tumour vs solid tissue normal</p>
            <p><span className="text-foreground">Design</span> — ~ condition + sex + age</p>
            <p><span className="text-foreground">Filtering</span> — ≥10 counts in ≥20% of samples</p>
            <p><span className="text-foreground">DE threshold</span> — FDR 0.05, |log2FC| ≥ 1</p>
            <p><span className="text-foreground">Signature</span> — top 100 up + 100 down</p>
            <p><span className="text-foreground">Single-cell</span> — 200 genes, 500 UMIs, &lt;20% mitochondrial</p>
            <p><span className="text-foreground">Integration</span> — Harmony by sample; Leiden 0.8</p>
            <p><span className="text-foreground">DepMap</span> — LUAD lines; Chronos gene effect</p>
          </CardContent>
        </Card>
        <Card className="bg-card/50">
          <CardHeader><h2 className="text-sm font-medium">Reproduce</h2></CardHeader>
          <CardContent>
            <pre className="overflow-x-auto rounded-xl border border-border/60 bg-background/60 p-3 font-mono text-[9px] leading-relaxed text-muted-strong">
{`uv sync --extra analysis
uv run python -m multiomics.audit.phase0
uv run python -m multiomics.ingest.gdc --datasets rna,clinical
uv run python -m multiomics.bulk.clinical
uv run python -m multiomics.bulk.counts
Rscript R/deseq2.R data/processed/tcga_luad/counts.tsv.gz \\
  data/processed/tcga_luad/samples.csv data/processed/tcga_luad
uv run python -m multiomics.bulk.signature
uv run python -m multiomics.bulk.enrichment
uv run python -m multiomics.validation.gse10072
uv run python -m multiomics.singlecell.select
uv run python -m multiomics.singlecell.process
uv run python -m multiomics.depmap.analysis`}
            </pre>
          </CardContent>
        </Card>
      </div>

      <Card className="mt-6 border-amber-500/20 bg-amber-500/5">
        <CardHeader>
          <h2 className="flex items-center gap-2 text-sm font-medium text-amber-300">
            <ShieldCheck className="size-4" /> Limitations
          </h2>
        </CardHeader>
        <CardContent className="grid gap-2 text-[10px] leading-relaxed text-muted sm:grid-cols-2">
          <p>Ligand-based transcriptomics do not establish causality or mechanism.</p>
          <p>TCGA is observational and multi-site; purity and source-site confounding remain.</p>
          <p>GSE10072 validates a tumour/normal score, not a prospective clinical test.</p>
          <p>Single-cell labels come from the original study; composition is sensitive to sampling.</p>
          <p>MOFA+ factors are latent covariation, not biological pathways.</p>
          <p>DepMap dependencies are cell-line context and not clinical efficacy.</p>
          <p>Survival analyses are exploratory because alive-patient censoring needed harmonisation.</p>
          <p>Research use only — not a diagnostic, prognostic or treatment recommendation.</p>
        </CardContent>
      </Card>

      <div className="mt-6 flex flex-wrap gap-3">
        <Link href="/differential-expression" className="inline-flex items-center gap-1.5 rounded-lg border border-border bg-card px-3 py-2 text-[10px] text-foreground hover:border-primary/30">
          Differential expression <ArrowUpRight className="size-3 text-muted" />
        </Link>
        <Link href="/single-cell" className="inline-flex items-center gap-1.5 rounded-lg border border-border bg-card px-3 py-2 text-[10px] text-foreground hover:border-primary/30">
          Single-cell <ArrowUpRight className="size-3 text-muted" />
        </Link>
        <a href="/data/phase0_audit.json" className="inline-flex items-center gap-1.5 rounded-lg border border-border bg-card px-3 py-2 text-[10px] text-foreground hover:border-primary/30">
          Phase 0 manifest <ArrowUpRight className="size-3 text-muted" />
        </a>
      </div>
    </div>
  );
}
