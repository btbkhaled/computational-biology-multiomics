"use client";

import {
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";

export type DepmapPoint = {
  signatureScore: number;
  geneEffect: number;
  cellLine: string;
  model: string;
};

export function DepmapScatter({ data, gene }: { data: DepmapPoint[]; gene: string }) {
  return (
    <ResponsiveContainer width="100%" height={340}>
      <ScatterChart margin={{ top: 10, right: 18, bottom: 8, left: -8 }}>
        <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
        <XAxis
          type="number"
          dataKey="signatureScore"
          tickFormatter={(value) => value.toFixed(1)}
          label={{ value: "Frozen signature score", position: "insideBottom", offset: -2, fill: "#64748b", fontSize: 10 }}
        />
        <YAxis
          type="number"
          dataKey="geneEffect"
          label={{ value: "Chronos gene effect", angle: -90, position: "insideLeft", fill: "#64748b", fontSize: 10 }}
        />
        <ZAxis range={[24, 24]} />
        <ReferenceLine y={-0.5} stroke="#fb7185" strokeDasharray="4 4" />
        <Tooltip
          cursor={{ strokeDasharray: "3 3" }}
          content={({ active, payload }) => {
            if (!active || !payload?.length) return null;
            const point = payload[0].payload as DepmapPoint;
            return (
              <div className="rounded-lg border border-border bg-card px-3 py-2 text-[10px]">
                <p className="font-medium text-foreground">{point.cellLine}</p>
                <p className="text-muted">signature {point.signatureScore.toFixed(2)}</p>
                <p className="text-muted">dependency {point.geneEffect.toFixed(2)}</p>
              </div>
            );
          }}
        />
        <Scatter data={data} fill="#2dd4bf" opacity={0.75} />
      </ScatterChart>
    </ResponsiveContainer>
  );
}
