import Link from "next/link";
import {
  ArrowRight,
  BarChart3,
  Braces,
  CheckCircle2,
  Clock3,
  Database,
  Dna,
  GitCompareArrows,
  Layers,
  Microscope,
  ShieldCheck,
} from "lucide-react";

import { RocCurve } from "@/components/charts/roc-curve";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Stat } from "@/components/ui/stat";
import overview from "@/data/overview.json";

const evidence = [
  {
    href: "/differential-expression",
    icon: GitCompareArrows,
    title: "Tumour–normal signature",
    detail: "DESeq2 on TCGA-LUAD, locked before independent validation.",
    metric: `${overview.de.significant.toLocaleString()} genes at FDR < 0.05`,
  },
  {
    href: "/enrichment",
    icon: BarChart3,
    title: "Pathways and programs",
    detail: "ORA and GSEA against Hallmark, Reactome and GO.",
    metric: overview.enrichment.top_term,
  },
  {
    href: "/single-cell",
    icon: Microscope,
    title: "Cellular localisation",
    detail: "Scanpy/Harmony atlas of tumour and normal lung.",
    metric: `${overview.singlecell.cells.toLocaleString()} cells`,
  },
  {
    href: "/multi-omics",
    icon: Layers,
    title: "Multi-omics factors",
    detail: "MOFA+ across RNA, methylation, CNV and mutations.",
    metric: `${overview.multiomics.samples} matched patients`,
  },
  {
    href: "/depmap",
    icon: Dna,
    title: "Dependency translation",
    detail: "DepMap CRISPR dependencies for signature genes.",
    metric: `${overview.depmap.models} LUAD models`,
  },
];

export default function HomePage() {
  return (
    <div>
      <section className="relative overflow-hidden border-b border-border/60">
        <div className="absolute inset-0 bg-grid mask-fade-bottom opacity-50" />
        <div className="absolute inset-0 bg-radial-teal" />
        <div className="relative mx-auto grid w-full max-w-[1500px] gap-10 px-4 pb-16 pt-14 sm:px-6 lg:grid-cols-[1.05fr_0.95fr] lg:items-center lg:px-8 lg:pb-24 lg:pt-20">
          <div>
            <Badge variant="default" className="mb-5 px-3 py-1 text-[9px] uppercase tracking-[0.16em]">
              Signature Project 02 · Computational Biology
            </Badge>
            <h1 className="text-balance text-4xl font-semibold leading-[1.04] tracking-tight sm:text-5xl lg:text-6xl">
              From tumours
              <span className="block text-gradient">to mechanisms.</span>
            </h1>
            <p className="mt-5 max-w-2xl text-pretty text-sm leading-relaxed text-muted sm:text-base">
              A reproducible multi-omics platform for lung adenocarcinoma. One
              tumour–normal signature, independent validation, single-cell
              localisation, multi-omics factors and DepMap dependency evidence.
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link
                href="/differential-expression"
                className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-3 text-sm font-semibold text-slate-950 transition-colors hover:bg-primary-soft"
              >
                Explore the signature
                <ArrowRight className="size-4" />
              </Link>
              <Link
                href="/methods"
                className="inline-flex items-center gap-2 rounded-xl border border-border bg-card px-5 py-3 text-sm font-medium text-foreground transition-colors hover:border-primary/30"
              >
                Read the protocol
              </Link>
            </div>
            <div className="mt-7 flex flex-wrap gap-x-5 gap-y-2 text-[10px] text-muted">
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="size-3 text-emerald-400" />
                Phase 0 GO
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="size-3 text-emerald-400" />
                Signature locked before validation
              </span>
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck className="size-3 text-amber-400" />
                Research use only
              </span>
            </div>
          </div>

          <Card className="relative overflow-hidden border-primary/20 bg-card/80">
            <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-primary/60 to-transparent" />
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <p className="font-mono text-[9px] uppercase tracking-[0.18em] text-primary">
                  Independent validation
                </p>
                <p className="mt-1 text-sm font-medium">GSE10072 · tumour vs normal</p>
              </div>
              <Badge variant="success">Locked</Badge>
            </CardHeader>
            <CardContent>
              <div className="flex items-end justify-between gap-4">
                <div>
                  <p className="text-[10px] uppercase tracking-[0.14em] text-muted">ROC-AUC</p>
                  <p className="mt-1 font-mono text-5xl font-semibold tracking-tight text-foreground">
                    {overview.signature.auc.toFixed(3)}
                  </p>
                  <p className="mt-1 text-[10px] text-muted">
                    95% CI {overview.signature.ci_low.toFixed(3)}–{overview.signature.ci_high.toFixed(3)}
                  </p>
                </div>
                <div className="text-right text-[10px] leading-relaxed text-muted">
                  <p>{overview.cohort.validation} samples</p>
                  <p>
                    {overview.signature.genes_up_present}/{overview.signature.n_up} up ·{" "}
                    {overview.signature.genes_down_present}/{overview.signature.n_down} down
                  </p>
                  <p>genes recovered</p>
                </div>
              </div>
              <div className="mt-3">
                <RocCurve data={overview.roc} />
              </div>
              <p className="mt-1 text-[9px] leading-relaxed text-muted/70">
                No validation sample was used to select genes, thresholds or weights.
              </p>
            </CardContent>
          </Card>
        </div>
      </section>

      <section className="mx-auto w-full max-w-[1500px] px-4 py-10 sm:px-6 lg:px-8">
        <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
          <Stat label="TCGA-LUAD cases" value={overview.cohort.patients.toLocaleString()} detail="Discovery cohort" />
          <Stat label="RNA-seq samples" value={overview.cohort.rna_samples.toLocaleString()} detail={`${overview.cohort.tumor} tumour · ${overview.cohort.normal} normal`} />
          <Stat label="Paired patients" value={overview.cohort.paired.toLocaleString()} detail="Tumour + adjacent normal" />
          <Stat label="Multi-omics" value={overview.cohort.multiomics.toLocaleString()} detail="RNA · methylation · CNV · mutation" />
          <Stat label="Single cells" value={overview.singlecell.cells.toLocaleString()} detail="QC-passed subset" />
          <Stat label="Validation" value={overview.cohort.validation.toLocaleString()} detail="GSE10072 samples" />
        </div>
      </section>

      <section className="mx-auto w-full max-w-[1500px] px-4 pb-14 sm:px-6 lg:px-8">
        <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-primary">The evidence chain</p>
            <h2 className="mt-2 text-xl font-semibold tracking-tight">One question, six checks.</h2>
          </div>
          <Link href="/methods" className="text-[11px] text-muted transition-colors hover:text-primary">
            Read the full protocol →
          </Link>
        </div>
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
          {evidence.map((item) => {
            const Icon = item.icon;
            return (
              <Link key={item.href} href={item.href} className="group">
                <Card className="card-hover h-full bg-card/60">
                  <CardContent className="pt-5">
                    <span className="grid size-9 place-items-center rounded-xl border border-primary/20 bg-primary/10 text-primary">
                      <Icon className="size-4" strokeWidth={1.6} />
                    </span>
                    <h3 className="mt-4 text-sm font-medium text-foreground">{item.title}</h3>
                    <p className="mt-1.5 text-[10px] leading-relaxed text-muted">{item.detail}</p>
                    <p className="mt-3 font-mono text-[9px] text-primary">{item.metric}</p>
                  </CardContent>
                </Card>
              </Link>
            );
          })}
        </div>

        <Card className="mt-6 border-violet/20 bg-violet/5">
          <CardContent className="grid gap-4 pt-5 sm:grid-cols-[1.2fr_0.8fr] sm:items-center">
            <div className="flex items-start gap-3">
              <span className="grid size-9 shrink-0 place-items-center rounded-xl border border-violet/20 bg-violet/10 text-violet">
                <Clock3 className="size-4" />
              </span>
              <div>
                <p className="text-sm font-medium">Exploratory survival signal · {overview.survival.cohort}</p>
                <p className="mt-1 text-[10px] leading-relaxed text-muted">
                  Continuous signature score in a Cox model adjusted for age, sex and stage.
                  This is an exploratory association, not a prognostic test.
                </p>
              </div>
            </div>
            <div className="grid grid-cols-3 gap-2 text-center">
              <div>
                <p className="font-mono text-lg font-semibold text-violet">{overview.survival.c_index.toFixed(3)}</p>
                <p className="text-[9px] uppercase tracking-[0.1em] text-muted">C-index</p>
              </div>
              <div>
                <p className="font-mono text-lg font-semibold text-foreground">{overview.survival.hazard_ratio.toFixed(2)}</p>
                <p className="text-[9px] uppercase tracking-[0.1em] text-muted">HR</p>
              </div>
              <div>
                <p className="font-mono text-lg font-semibold text-foreground">{overview.survival.p_value.toExponential(1)}</p>
                <p className="text-[9px] uppercase tracking-[0.1em] text-muted">p-value</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </section>

      <section className="border-y border-border/60 bg-card/20">
        <div className="mx-auto grid w-full max-w-[1500px] gap-6 px-4 py-12 sm:px-6 lg:grid-cols-[0.9fr_1.1fr] lg:px-8">
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-primary">What makes it different</p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight">
              A result is only as good as the evidence behind it.
            </h2>
            <p className="mt-3 max-w-xl text-sm leading-relaxed text-muted">
              The dashboard does not show a model in isolation. It shows the cohort,
              the confounding checks, the lock file, the validation, the cellular
              context and the dependency evidence — including what failed.
            </p>
            <div className="mt-5 flex flex-wrap gap-2">
              <Badge variant="outline"><Database className="size-3" /> 12.46 GB audited TCGA data</Badge>
              <Badge variant="outline"><Braces className="size-3" /> machine-readable manifests</Badge>
              <Badge variant="outline"><ShieldCheck className="size-3" /> association ≠ causality</Badge>
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            {[
              [overview.de.tested.toLocaleString(), "genes tested", "DESeq2 primary model"],
              ["FDR", "controlled", "BH across every family"],
              [String(overview.cohort.paired), "paired tumours", "adjacent normal lung"],
            ].map(([value, label, detail]) => (
              <Card key={label} className="bg-background/40">
                <CardContent className="pt-5">
                  <p className="font-mono text-2xl font-semibold text-foreground">{value}</p>
                  <p className="mt-1 text-[11px] font-medium text-muted-strong">{label}</p>
                  <p className="mt-1 text-[9px] leading-relaxed text-muted">{detail}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
