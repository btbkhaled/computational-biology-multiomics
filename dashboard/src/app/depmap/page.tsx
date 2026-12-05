import Link from "next/link";
import { ArrowLeft, Dna, ShieldCheck, Target } from "lucide-react";

import { DepmapScatter } from "@/components/charts/depmap-scatter";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Stat, TableShell } from "@/components/ui/stat";
import depmap from "@/data/depmap.json";

type GeneRow = {
  gene: string;
  mean_gene_effect: number;
  fraction_dependent: number;
  signature_rho: number;
  signature_fdr: number;
  n_models: number;
};
type DrugTarget = {
  gene: string;
  ensembl_id: string | null;
  drug_count: number;
  drugs: string[] | string;
};

export default function DepmapPage() {
  const genes = depmap.genes as GeneRow[];
  const targets = depmap.drug_targets as DrugTarget[];
  return (
    <div className="mx-auto w-full max-w-[1500px] px-4 py-10 sm:px-6 lg:px-8">
      <Link href="/" className="mb-6 inline-flex items-center gap-1.5 text-[10px] text-muted hover:text-primary">
        <ArrowLeft className="size-3" /> Overview
      </Link>
      <Badge variant="default" className="gap-1.5">
        <Dna className="size-3" /> DepMap Public 24Q4 · CRISPR Chronos
      </Badge>
      <h1 className="mt-3 text-3xl font-semibold tracking-tight">Dependency translation</h1>
      <p className="mt-2 max-w-2xl text-sm leading-relaxed text-muted">
        Do the signature genes matter for LUAD cancer cell lines? Signature–dependency
        associations and drug-target evidence are presented as prioritisation hypotheses,
        not as mechanisms or clinical efficacy.
      </p>

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="LUAD models" value={depmap.summary.luad_models} detail="Oncotree LUAD" />
        <Stat label="With CRISPR + RNA" value={depmap.summary.models_with_data} detail="Matched models" />
        <Stat label="Signature genes tested" value={depmap.summary.genes} detail="Present in DepMap" />
        <Stat label="Top dependency" value={depmap.summary.top_gene} detail={`mean effect ${depmap.summary.top_effect.toFixed(2)}`} />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <Card className="bg-card/50">
          <CardHeader>
            <h2 className="text-sm font-medium">Signature score vs dependency · {depmap.summary.top_gene}</h2>
            <p className="mt-1 text-[10px] text-muted">
              Each point is a LUAD cell line. Negative Chronos effect indicates a dependency.
              The frozen signature score is shown on the x-axis; no individual association
              passed FDR, so this is exploratory.
            </p>
          </CardHeader>
          <CardContent>
            <DepmapScatter data={depmap.scatter} gene={depmap.summary.top_gene} />
          </CardContent>
        </Card>
        <Card className="bg-card/50">
          <CardHeader>
            <h2 className="flex items-center gap-2 text-sm font-medium">
              <Target className="size-4 text-primary" /> Drug-target evidence
            </h2>
          </CardHeader>
          <CardContent>
            <TableShell>
              <table className="w-full min-w-[360px] text-left text-[10px]">
                <thead>
                  <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
                    <th className="pb-2 pr-3 font-medium">Gene</th>
                    <th className="pb-2 pr-3 font-medium">Drugs</th>
                    <th className="pb-2 font-medium">Examples</th>
                  </tr>
                </thead>
                <tbody>
                  {targets.slice(0, 10).map((row) => {
                    const drugs = Array.isArray(row.drugs) ? row.drugs : String(row.drugs || "").split("|");
                    return (
                      <tr key={row.gene} className="border-b border-border/30 last:border-0">
                        <td className="py-1.5 pr-3 font-mono text-foreground">{row.gene}</td>
                        <td className="py-1.5 pr-3 font-mono text-muted">{row.drug_count}</td>
                        <td className="max-w-[200px] truncate py-1.5 text-[9px] text-muted">{drugs.filter(Boolean).slice(0, 3).join(", ") || "—"}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </TableShell>
          </CardContent>
        </Card>
      </div>

      <Card className="mt-6 bg-card/50">
        <CardHeader>
          <h2 className="text-sm font-medium">Signature-gene dependency table</h2>
        </CardHeader>
        <CardContent>
          <TableShell>
            <table className="w-full min-w-[680px] text-left text-[10px]">
              <thead>
                <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
                  <th className="pb-2 pr-3 font-medium">Gene</th>
                  <th className="pb-2 pr-3 font-medium">Mean effect</th>
                  <th className="pb-2 pr-3 font-medium">Fraction dependent</th>
                  <th className="pb-2 pr-3 font-medium">Signature rho</th>
                  <th className="pb-2 pr-3 font-medium">Signature FDR</th>
                  <th className="pb-2 font-medium">Models</th>
                </tr>
              </thead>
              <tbody>
                {genes.slice(0, 24).map((row) => (
                  <tr key={row.gene} className="border-b border-border/30 last:border-0">
                    <td className="py-1.5 pr-3 font-mono text-foreground">{row.gene}</td>
                    <td className="py-1.5 pr-3 font-mono text-violet">{row.mean_gene_effect.toFixed(2)}</td>
                    <td className="py-1.5 pr-3 font-mono text-muted">{(row.fraction_dependent * 100).toFixed(0)}%</td>
                    <td className="py-1.5 pr-3 font-mono text-muted">{row.signature_rho.toFixed(2)}</td>
                    <td className="py-1.5 pr-3 font-mono text-muted">{row.signature_fdr.toExponential(1)}</td>
                    <td className="py-1.5 font-mono text-muted">{row.n_models}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </TableShell>
        </CardContent>
      </Card>

      <Card className="mt-6 border-amber-500/20 bg-amber-500/5">
        <CardContent className="flex gap-2 pt-5 text-[10px] leading-relaxed text-muted">
          <ShieldCheck className="mt-0.5 size-4 shrink-0 text-amber-400" />
          <p>
            DepMap 24Q4 is used under CC BY 4.0 for this public dependency layer. A
            dependency in a cell line is not a clinical biomarker, and expression–
            dependency correlation is not proof of mechanism. Raw DepMap files are not
            redistributed in this repository.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
