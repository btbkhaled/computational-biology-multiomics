import Link from "next/link";
import { ArrowLeft, Microscope, ShieldCheck } from "lucide-react";

import { CompositionBar } from "@/components/charts/composition-bar";
import { UmapPlot, type UmapPoint } from "@/components/charts/umap-plot";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Stat, TableShell } from "@/components/ui/stat";
import singlecell from "@/data/singlecell.json";

type SignatureRow = {
  cellType: string;
  tumor: number;
  normal: number;
  tumorN: number;
  normalN: number;
};

export default function SingleCellPage() {
  const umap = singlecell.umap as UmapPoint[];
  const composition = singlecell.composition as { cellType: string; tumor: number; normal: number }[];
  const signature = singlecell.signature_by_cell_type as SignatureRow[];
  return (
    <div className="mx-auto w-full max-w-[1500px] px-4 py-10 sm:px-6 lg:px-8">
      <Link href="/" className="mb-6 inline-flex items-center gap-1.5 text-[10px] text-muted hover:text-primary">
        <ArrowLeft className="size-3" /> Overview
      </Link>
      <Badge variant="default" className="gap-1.5">
        <Microscope className="size-3" /> Single-cell RNA-seq · GSE131907
      </Badge>
      <h1 className="mt-3 text-3xl font-semibold tracking-tight">Cellular localisation</h1>
      <p className="mt-2 max-w-2xl text-sm leading-relaxed text-muted">
        A pre-specified tumour/normal subset, processed with Scanpy, Harmony and Leiden.
        Cell-type labels come from the original study and are used to ask where the bulk
        signature is expressed — not to re-annotate the atlas from scratch.
      </p>

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
        <Stat label="Cells after QC" value={singlecell.summary.cells_after_qc.toLocaleString()} detail={`${singlecell.summary.cells_input.toLocaleString()} selected`} />
        <Stat label="Genes" value={singlecell.summary.genes_after_qc.toLocaleString()} detail="After min-cell filter" />
        <Stat label="Samples" value={singlecell.summary.samples} detail="Tumour + normal lung" />
        <Stat label="Clusters" value={singlecell.summary.clusters} detail="Leiden 0.8" />
        <Stat label="Signature up" value={singlecell.summary.signature_up_present} detail={`${singlecell.summary.signature_down_present} down genes present`} />
        <Stat label="Integration" value="Harmony" detail="Patient-aware batch correction" />
      </div>

      <div className="mt-6 grid gap-6 xl:grid-cols-[1.3fr_0.7fr]">
        <Card className="bg-card/50">
          <CardHeader>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-sm font-medium">UMAP · cell types</h2>
              <Badge variant="outline">{umap.length.toLocaleString()} cells shown</Badge>
            </div>
            <p className="mt-1 text-[10px] text-muted">
              Harmony integration by sample; Leiden clusters labelled with the published
              cell-type annotation.
            </p>
          </CardHeader>
          <CardContent>
            <UmapPlot data={umap} colorBy="cellType" />
          </CardContent>
        </Card>

        <div className="space-y-4">
          <Card className="bg-card/50">
            <CardHeader><h2 className="text-sm font-medium">Cell-type composition</h2></CardHeader>
            <CardContent><CompositionBar data={composition} height={300} /></CardContent>
          </Card>
          <Card className="border-amber-500/20 bg-amber-500/5">
            <CardContent className="flex gap-2 pt-5 text-[10px] leading-relaxed text-muted">
              <ShieldCheck className="mt-0.5 size-4 shrink-0 text-amber-400" />
              <p>
                Composition is descriptive. Tumour purity, dissociation bias and the
                original sampling design can all affect cell-type proportions.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>

      <Card className="mt-6 bg-card/50">
        <CardHeader>
          <h2 className="text-sm font-medium">Signature score by cell type</h2>
          <p className="mt-1 text-[10px] text-muted">
            Mean frozen-signature score across cells, separately for tumour and normal lung.
          </p>
        </CardHeader>
        <CardContent>
          <TableShell>
            <table className="w-full min-w-[620px] text-left text-[10px]">
              <thead>
                <tr className="border-b border-border/60 text-[9px] uppercase tracking-[0.12em] text-muted">
                  <th className="pb-2 pr-3 font-medium">Cell type</th>
                  <th className="pb-2 pr-3 font-medium">Tumour mean</th>
                  <th className="pb-2 pr-3 font-medium">n</th>
                  <th className="pb-2 pr-3 font-medium">Normal mean</th>
                  <th className="pb-2 font-medium">n</th>
                </tr>
              </thead>
              <tbody>
                {signature.map((row) => (
                  <tr key={row.cellType} className="border-b border-border/30 last:border-0">
                    <td className="py-1.5 pr-3 text-foreground">{row.cellType}</td>
                    <td className="py-1.5 pr-3 font-mono text-primary">{row.tumor.toFixed(3)}</td>
                    <td className="py-1.5 pr-3 font-mono text-muted">{row.tumorN.toLocaleString()}</td>
                    <td className="py-1.5 pr-3 font-mono text-accent">{row.normal.toFixed(3)}</td>
                    <td className="py-1.5 font-mono text-muted">{row.normalN.toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </TableShell>
        </CardContent>
      </Card>
    </div>
  );
}
