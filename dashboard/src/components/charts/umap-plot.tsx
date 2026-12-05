"use client";

import { useMemo } from "react";
import {
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export type UmapPoint = {
  x: number;
  y: number;
  cellType: string;
  origin: string;
  score: number;
};

const COLORS = [
  "#2dd4bf",
  "#7dd3fc",
  "#c4b5fd",
  "#fbbf24",
  "#fb7185",
  "#34d399",
  "#a78bfa",
  "#f472b6",
  "#38bdf8",
  "#94a3b8",
];

export function UmapPlot({
  data,
  colorBy,
}: {
  data: UmapPoint[];
  colorBy: "cellType" | "origin" | "score";
}) {
  const groups = useMemo(() => {
    const byGroup = new Map<string, UmapPoint[]>();
    for (const point of data) {
      const key =
        colorBy === "cellType" ? point.cellType : colorBy === "origin" ? point.origin : "signature";
      const group = byGroup.get(key) ?? [];
      group.push(point);
      byGroup.set(key, group);
    }
    return Array.from(byGroup.entries());
  }, [data, colorBy]);

  return (
    <ResponsiveContainer width="100%" height={420}>
      <ScatterChart margin={{ top: 8, right: 12, bottom: 8, left: -18 }}>
        <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
        <XAxis type="number" dataKey="x" tick={false} axisLine={false} />
        <YAxis type="number" dataKey="y" tick={false} axisLine={false} />
        <Tooltip
          cursor={{ strokeDasharray: "3 3" }}
          content={({ active, payload }) => {
            if (!active || !payload?.length) return null;
            const point = payload[0].payload as UmapPoint;
            return (
              <div className="rounded-lg border border-border bg-card px-3 py-2 text-[10px]">
                <p className="font-medium text-foreground">{point.cellType}</p>
                <p className="text-muted">{point.origin}</p>
                <p className="text-muted">signature {point.score.toFixed(3)}</p>
              </div>
            );
          }}
        />
        {groups.map(([name, points], index) => (
          <Scatter key={name} name={name} data={points} fill={COLORS[index % COLORS.length]} opacity={0.75} />
        ))}
      </ScatterChart>
    </ResponsiveContainer>
  );
}
