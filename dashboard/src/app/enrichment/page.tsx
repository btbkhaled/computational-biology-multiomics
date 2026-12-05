import Link from "next/link";
import { ArrowLeft, BarChart3, FlaskConical, Layers } from "lucide-react";

import { HorizontalBarChart } from "@/components/charts/bar-chart";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Stat, TableShell } from "@/components/ui/stat";
import enrichment from "@/data/enrichment.json";

type Gsea = { term: string; nes: number; fdr: number; leading_edge?: string };
type Ora = { term: string; overlap: number; set_size: number; fdr: number; genes?: string[] };
type Collection = { gene_sets: number; gsea: Gsea[]; ora_up: Ora[]; ora_down: Ora[] };

const collectionLabels: Record<string, string> = {
  hallmark: "Hallmark",
  reactome: "Reactome",
  go_bp: "GO Biological Process",
};

function GseaTable({ rows }: { rows: Gsea[] }) {
  return (
    <TableShell>
      <table className="w-full min-w-[520px] text-left text-[10px]">
        <thead>
          <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
            <th className="pb-2 pr-3 font-medium">Term</th>
            <th className="pb-2 pr-3 font-medium">NES</th>
            <th className="pb-2 pr-3 font-medium">FDR</th>
            <th className="pb-2 font-medium">Leading edge</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 12).map((row) => (
            <tr key={row.term} className="border-b border-border/30 last:border-0">
              <td className="max-w-[280px] py-1.5 pr-3 text-foreground">{row.term.replaceAll("_", " ")}</td>
              <td className={`py-1.5 pr-3 font-mono ${row.nes > 0 ? "text-primary" : "text-violet"}`}>{row.nes.toFixed(2)}</td>
              <td className="py-1.5 pr-3 font-mono text-muted">{row.fdr.toExponential(1)}</td>
              <td className="max-w-[220px] truncate py-1.5 font-mono text-[9px] text-muted" title={row.leading_edge}>
                {row.leading_edge?.split(",").slice(0, 4).join(", ") ?? "—"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </TableShell>
  );
}

function OraTable({ rows }: { rows: Ora[] }) {
  return (
    <TableShell>
      <table className="w-full min-w-[440px] text-left text-[10px]">
        <thead>
          <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
            <th className="pb-2 pr-3 font-medium">Term</th>
            <th className="pb-2 pr-3 font-medium">Overlap</th>
            <th className="pb-2 pr-3 font-medium">FDR</th>
            <th className="pb-2 font-medium">Genes</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 8).map((row) => (
            <tr key={row.term} className="border-b border-border/30 last:border-0">
              <td className="max-w-[260px] py-1.5 pr-3 text-foreground">{row.term.replaceAll("_", " ")}</td>
              <td className="py-1.5 pr-3 font-mono text-muted">{row.overlap}/{row.set_size}</td>
              <td className="py-1.5 pr-3 font-mono text-muted">{row.fdr.toExponential(1)}</td>
              <td className="max-w-[230px] truncate py-1.5 font-mono text-[9px] text-muted">
                {row.genes?.slice(0, 4).join(", ") ?? "—"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </TableShell>
  );
}

export default function EnrichmentPage() {
  const collections = enrichment.collections as Record<string, Collection>;
  const hallmark = collections.hallmark;
  const chartData = hallmark.gsea.slice(0, 12).map((row) => ({
    name: row.term.replaceAll("_", " ").slice(0, 42),
    value: Math.abs(row.nes),
  }));
  return (
    <div className="mx-auto w-full max-w-[1500px] px-4 py-10 sm:px-6 lg:px-8">
      <Link href="/" className="mb-6 inline-flex items-center gap-1.5 text-[10px] text-muted hover:text-primary">
        <ArrowLeft className="size-3" /> Overview
      </Link>
      <Badge variant="default" className="gap-1.5">
        <BarChart3 className="size-3" /> ORA + GSEA · MSigDB 2026.2.Hs
      </Badge>
      <h1 className="mt-3 text-3xl font-semibold tracking-tight">Pathways and programs</h1>
      <p className="mt-2 max-w-2xl text-sm leading-relaxed text-muted">
        Over-representation and ranked enrichment on the full differential-expression
        result, not only on the frozen signature. Leading-edge genes are retained for
        every reported term.
      </p>

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat label="ORA up genes" value={enrichment.n_up.toLocaleString()} detail="Unique symbols in background" />
        <Stat label="ORA down genes" value={enrichment.n_down.toLocaleString()} detail="Unique symbols in background" />
        <Stat label="Hallmark sets" value={hallmark.gene_sets} detail="MSigDB collection" />
        <Stat label="Top Hallmark" value={hallmark.gsea[0]?.nes.toFixed(2) ?? "—"} detail={hallmark.gsea[0]?.term.replaceAll("_", " ") ?? "—"} />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <Card className="bg-card/50">
          <CardHeader>
            <h2 className="text-sm font-medium">Hallmark enrichment</h2>
            <p className="mt-1 text-[10px] text-muted">Absolute normalized enrichment score, top 12 terms.</p>
          </CardHeader>
          <CardContent>
            <HorizontalBarChart data={chartData} height={330} />
          </CardContent>
        </Card>
        <Card className="bg-card/50">
          <CardHeader>
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-medium">GSEA · Hallmark</h2>
              <Badge variant="outline"><FlaskConical className="size-3" /> preranked</Badge>
            </div>
          </CardHeader>
          <CardContent>
            <GseaTable rows={hallmark.gsea} />
          </CardContent>
        </Card>
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        <Card className="bg-card/50">
          <CardHeader><h2 className="text-sm font-medium">ORA · up in tumour</h2></CardHeader>
          <CardContent><OraTable rows={hallmark.ora_up} /></CardContent>
        </Card>
        <Card className="bg-card/50">
          <CardHeader><h2 className="text-sm font-medium">ORA · down in tumour</h2></CardHeader>
          <CardContent><OraTable rows={hallmark.ora_down} /></CardContent>
        </Card>
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        {(["reactome", "go_bp"] as const).map((key) => (
          <Card key={key} className="bg-card/50">
            <CardHeader>
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-medium">{collectionLabels[key]} · GSEA</h2>
                <Badge variant="secondary"><Layers className="size-3" /> {collections[key].gene_sets} sets</Badge>
              </div>
            </CardHeader>
            <CardContent><GseaTable rows={collections[key].gsea} /></CardContent>
          </Card>
        ))}
      </div>

      <Card className="mt-6 border-amber-500/20 bg-amber-500/5">
        <CardContent className="flex gap-2 pt-5 text-[10px] leading-relaxed text-muted">
          <FlaskConical className="mt-0.5 size-4 shrink-0 text-amber-400" />
          <p>
            Enrichment is descriptive. It does not prove that a pathway is causal, and
            MSigDB gene-set overlap can create redundant terms. The scientific report
            describes the Jaccard redundancy filter and the sensitivity analysis.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
