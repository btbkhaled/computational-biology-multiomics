import Link from "next/link";
import { ArrowLeft, Layers, ShieldCheck } from "lucide-react";

import { HorizontalBarChart } from "@/components/charts/bar-chart";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Stat, TableShell } from "@/components/ui/stat";
import multiomics from "@/data/multiomics.json";

type Loading = { factor: string; view: string; feature: string; loading: number };
type Association = { factor: string; trait: string; statistic: number; p: number; fdr: number };

export default function MultiOmicsPage() {
  const variance = multiomics.variance as { name: string; value: number }[];
  const loadings = multiomics.loadings as Loading[];
  const associations = multiomics.associations as Association[];
  return (
    <div className="mx-auto w-full max-w-[1500px] px-4 py-10 sm:px-6 lg:px-8">
      <Link href="/" className="mb-6 inline-flex items-center gap-1.5 text-[10px] text-muted hover:text-primary">
        <ArrowLeft className="size-3" /> Overview
      </Link>
      <Badge variant="default" className="gap-1.5">
        <Layers className="size-3" /> MOFA+ · matched TCGA-LUAD
      </Badge>
      <h1 className="mt-3 text-3xl font-semibold tracking-tight">Multi-omics factors</h1>
      <p className="mt-2 max-w-2xl text-sm leading-relaxed text-muted">
        Unsupervised integration of RNA, DNA methylation, copy-number and mutation views
        in patients with matched data. Factors are descriptive latent structure; clinical
        associations are exploratory.
      </p>

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="Matched patients" value={multiomics.summary.samples} detail="All four views" />
        <Stat label="Views" value={multiomics.summary.views} detail="RNA · methylation · CNV · mutation" />
        <Stat label="Factors" value={multiomics.summary.factors} detail="MOFA+ latent factors" />
        <Stat label="Mean variance explained" value={`${multiomics.summary.variance.toFixed(1)}%`} detail="Mean R² across views" />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
        <Card className="bg-card/50">
          <CardHeader>
            <h2 className="text-sm font-medium">Variance explained by view</h2>
            <p className="mt-1 text-[10px] text-muted">Sum of R² across retained factors.</p>
          </CardHeader>
          <CardContent>
            <HorizontalBarChart data={variance} height={260} />
          </CardContent>
        </Card>
        <Card className="bg-card/50">
          <CardHeader>
            <h2 className="text-sm font-medium">Top factor loadings</h2>
            <p className="mt-1 text-[10px] text-muted">Absolute loading, one representative feature per factor and view.</p>
          </CardHeader>
          <CardContent>
            <TableShell>
              <table className="w-full min-w-[520px] text-left text-[10px]">
                <thead>
                  <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
                    <th className="pb-2 pr-3 font-medium">Factor</th>
                    <th className="pb-2 pr-3 font-medium">View</th>
                    <th className="pb-2 pr-3 font-medium">Feature</th>
                    <th className="pb-2 font-medium">Loading</th>
                  </tr>
                </thead>
                <tbody>
                  {loadings.slice(0, 16).map((row, index) => (
                    <tr key={`${row.factor}-${row.view}-${row.feature}-${index}`} className="border-b border-border/30 last:border-0">
                      <td className="py-1.5 pr-3 font-mono text-foreground">{row.factor}</td>
                      <td className="py-1.5 pr-3 text-muted">{row.view}</td>
                      <td className="max-w-[220px] truncate py-1.5 pr-3 font-mono text-[9px] text-muted">{row.feature}</td>
                      <td className={`py-1.5 font-mono ${row.loading >= 0 ? "text-primary" : "text-violet"}`}>{row.loading.toFixed(3)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </TableShell>
          </CardContent>
        </Card>
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
        <Card className="bg-card/50">
          <CardHeader>
            <h2 className="text-sm font-medium">Factor–clinical associations</h2>
            <p className="mt-1 text-[10px] text-muted">Spearman correlation with age and stage; FDR across factors and traits.</p>
          </CardHeader>
          <CardContent>
            <TableShell>
              <table className="w-full min-w-[460px] text-left text-[10px]">
                <thead>
                  <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
                    <th className="pb-2 pr-3 font-medium">Factor</th>
                    <th className="pb-2 pr-3 font-medium">Trait</th>
                    <th className="pb-2 pr-3 font-medium">rho</th>
                    <th className="pb-2 font-medium">FDR</th>
                  </tr>
                </thead>
                <tbody>
                  {associations.slice(0, 12).map((row, index) => (
                    <tr key={`${row.factor}-${row.trait}-${index}`} className="border-b border-border/30 last:border-0">
                      <td className="py-1.5 pr-3 font-mono text-foreground">{row.factor}</td>
                      <td className="py-1.5 pr-3 text-muted">{row.trait}</td>
                      <td className={`py-1.5 pr-3 font-mono ${row.statistic >= 0 ? "text-primary" : "text-violet"}`}>{row.statistic.toFixed(3)}</td>
                      <td className="py-1.5 font-mono text-muted">{row.fdr.toExponential(1)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </TableShell>
          </CardContent>
        </Card>
        <Card className="border-amber-500/20 bg-amber-500/5">
          <CardContent className="flex gap-2 pt-5 text-[10px] leading-relaxed text-muted">
            <ShieldCheck className="mt-0.5 size-4 shrink-0 text-amber-400" />
            <div>
              <p className="font-medium text-amber-300">Latent factors are not mechanisms</p>
              <p className="mt-1">
                MOFA+ finds axes of covariation. A factor associated with stage or
                survival is a hypothesis, not a causal pathway. Methylation and CNV
                probes are pruned before integration; the full feature-selection
                rules are in the report.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
