"use client";

import {
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";

export type VolcanoPoint = {
  gene: string;
  log2FoldChange: number;
  negLog10Padj: number;
  direction: "up" | "down" | "ns";
};

export function VolcanoPlot({ data }: { data: VolcanoPoint[] }) {
  const up = data.filter((point) => point.direction === "up");
  const down = data.filter((point) => point.direction === "down");
  const ns = data.filter((point) => point.direction === "ns");
  return (
    <ResponsiveContainer width="100%" height={380}>
      <ScatterChart margin={{ top: 10, right: 16, bottom: 8, left: -8 }}>
        <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
        <XAxis
          type="number"
          dataKey="log2FoldChange"
          domain={[-6, 6]}
          tickFormatter={(value) => value.toFixed(0)}
          label={{ value: "log2 fold change", position: "insideBottom", offset: -2, fill: "#64748b", fontSize: 10 }}
        />
        <YAxis
          type="number"
          dataKey="negLog10Padj"
          domain={[0, 40]}
          tickFormatter={(value) => value.toFixed(0)}
          label={{ value: "-log10 FDR", angle: -90, position: "insideLeft", fill: "#64748b", fontSize: 10 }}
        />
        <ZAxis range={[8, 8]} />
        <Tooltip
          cursor={{ strokeDasharray: "3 3" }}
          content={({ active, payload }) => {
            if (!active || !payload?.length) return null;
            const point = payload[0].payload as VolcanoPoint;
            return (
              <div className="rounded-lg border border-border bg-card px-3 py-2 text-[10px]">
                <p className="font-medium text-foreground">{point.gene}</p>
                <p className="text-muted">log2FC {point.log2FoldChange.toFixed(2)}</p>
                <p className="text-muted">-log10 FDR {point.negLog10Padj.toFixed(2)}</p>
              </div>
            );
          }}
        />
        <Scatter data={ns} fill="#475569" opacity={0.45} />
        <Scatter data={up} fill="#2dd4bf" opacity={0.8} />
        <Scatter data={down} fill="#c4b5fd" opacity={0.8} />
      </ScatterChart>
    </ResponsiveContainer>
  );
}
