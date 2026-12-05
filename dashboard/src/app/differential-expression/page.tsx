import Link from "next/link";
import { ArrowLeft, BadgeCheck, GitCompareArrows, Info } from "lucide-react";

import { VolcanoPlot, type VolcanoPoint } from "@/components/charts/volcano-plot";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Stat, TableShell } from "@/components/ui/stat";
import de from "@/data/differential_expression.json";

export const metadata = { title: "Differential expression" };

function GeneTable({
  genes,
  direction,
}: {
  genes: { gene: string; log2FoldChange: number; padj: number; baseMean: number }[];
  direction: "up" | "down";
}) {
  return (
    <Card className="bg-card/50">
      <CardHeader>
        <div className="flex items-center justify-between gap-2">
          <h3 className="text-sm font-medium">
            Top {direction === "up" ? "upregulated" : "downregulated"} genes
          </h3>
          <Badge variant={direction === "up" ? "success" : "secondary"}>{genes.length} shown</Badge>
        </div>
      </CardHeader>
      <CardContent>
        <TableShell>
          <table className="w-full min-w-[420px] text-left text-[10px]">
            <thead>
              <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
                <th className="pb-2 pr-3 font-medium">Gene</th>
                <th className="pb-2 pr-3 font-medium">log2FC</th>
                <th className="pb-2 pr-3 font-medium">FDR</th>
                <th className="pb-2 font-medium">baseMean</th>
              </tr>
            </thead>
            <tbody>
              {genes.map((gene) => (
                <tr key={gene.gene} className="border-b border-border/30 last:border-0">
                  <td className="py-1.5 pr-3 font-mono text-foreground">{gene.gene}</td>
                  <td className={`py-1.5 pr-3 font-mono ${gene.log2FoldChange > 0 ? "text-primary" : "text-violet"}`}>
                    {gene.log2FoldChange.toFixed(2)}
                  </td>
                  <td className="py-1.5 pr-3 font-mono text-muted">{gene.padj.toExponential(1)}</td>
                  <td className="py-1.5 font-mono text-muted">{gene.baseMean.toFixed(0)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </TableShell>
      </CardContent>
    </Card>
  );
}

export default function DifferentialExpressionPage() {
  const volcano = de.volcano as VolcanoPoint[];
  return (
    <div className="mx-auto w-full max-w-[1500px] px-4 py-10 sm:px-6 lg:px-8">
      <Link href="/" className="mb-6 inline-flex items-center gap-1.5 text-[10px] text-muted hover:text-primary">
        <ArrowLeft className="size-3" /> Overview
      </Link>
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <Badge variant="default" className="gap-1.5">
            <GitCompareArrows className="size-3" /> Bulk RNA-seq · TCGA-LUAD
          </Badge>
          <h1 className="mt-3 text-3xl font-semibold tracking-tight">Differential expression</h1>
          <p className="mt-2 max-w-2xl text-sm leading-relaxed text-muted">
            Primary tumour versus adjacent solid tissue normal, modelled with DESeq2.
            The signature was selected from this result and frozen before GSE10072
            was opened.
          </p>
        </div>
        <Badge variant="success" className="gap-1.5">
          <BadgeCheck className="size-3" /> Signature locked
        </Badge>
      </div>

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
        <Stat label="Samples in model" value={de.summary.samples.toLocaleString()} detail={`${de.summary.tumor} tumour · ${de.summary.normal} normal`} />
        <Stat label="Genes tested" value={de.summary.genes_tested.toLocaleString()} detail="After independent filtering" />
        <Stat label="Significant" value={de.summary.significant.toLocaleString()} detail="FDR < 0.05" />
        <Stat label="Upregulated" value={de.summary.up.toLocaleString()} detail="|log2FC| ≥ 1" />
        <Stat label="Downregulated" value={de.summary.down.toLocaleString()} detail="|log2FC| ≥ 1" />
        <Stat label="Signature" value={`${de.signature.up.length + de.signature.down.length}`} detail={`${de.signature.up.length} up · ${de.signature.down.length} down`} />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.35fr_0.65fr]">
        <Card className="bg-card/50">
          <CardHeader>
            <h2 className="text-sm font-medium">Volcano plot</h2>
            <p className="mt-1 text-[10px] text-muted">
              Shrunken log2 fold change versus -log10 FDR. Teal = up, violet = down.
            </p>
          </CardHeader>
          <CardContent>
            <VolcanoPlot data={volcano} />
          </CardContent>
        </Card>

        <div className="space-y-4">
          <Card className="border-primary/20 bg-primary/5">
            <CardHeader>
              <h2 className="flex items-center gap-2 text-sm font-medium">
                <Info className="size-4 text-primary" /> Model
              </h2>
            </CardHeader>
            <CardContent className="space-y-2 text-[10px] leading-relaxed text-muted">
              <p><span className="text-foreground">Design</span> — condition + sex + age</p>
              <p><span className="text-foreground">Contrast</span> — tumour vs normal</p>
              <p><span className="text-foreground">Normalisation</span> — DESeq2 median-of-ratios</p>
              <p><span className="text-foreground">Shrinkage</span> — apeglm</p>
              <p><span className="text-foreground">Filtering</span> — ≥10 counts in ≥20% of samples</p>
              <p><span className="text-foreground">Multiple testing</span> — Benjamini–Hochberg</p>
              <p className="pt-1 text-[9px] text-muted/70">
                Purity and source-site sensitivity analyses are documented in the
                scientific report. They are not silently folded into the primary model.
              </p>
            </CardContent>
          </Card>
          <Card className="bg-card/50">
            <CardHeader>
              <h2 className="text-sm font-medium">Signature</h2>
              <p className="mt-1 text-[10px] text-muted">{de.signature.version} · {de.signature.sha256.slice(0, 12)}</p>
            </CardHeader>
            <CardContent>
              <p className="mb-2 text-[9px] uppercase tracking-[0.14em] text-primary">Up in tumour</p>
              <div className="flex flex-wrap gap-1">
                {de.signature.up.slice(0, 18).map((gene) => (
                  <span key={gene} className="rounded border border-primary/20 bg-primary/10 px-1.5 py-0.5 font-mono text-[9px] text-primary">{gene}</span>
                ))}
              </div>
              <p className="mb-2 mt-4 text-[9px] uppercase tracking-[0.14em] text-violet">Down in tumour</p>
              <div className="flex flex-wrap gap-1">
                {de.signature.down.slice(0, 18).map((gene) => (
                  <span key={gene} className="rounded border border-violet/20 bg-violet/10 px-1.5 py-0.5 font-mono text-[9px] text-violet">{gene}</span>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        <GeneTable genes={de.top_up} direction="up" />
        <GeneTable genes={de.top_down} direction="down" />
      </div>
    </div>
  );
}
