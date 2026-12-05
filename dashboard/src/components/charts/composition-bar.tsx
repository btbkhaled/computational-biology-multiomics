"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export function CompositionBar({
  data,
  height = 320,
}: {
  data: { cellType: string; tumor: number; normal: number }[];
  height?: number;
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout="vertical" margin={{ top: 4, right: 12, bottom: 4, left: 8 }}>
        <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" horizontal={false} />
        <XAxis type="number" tick={{ fontSize: 9 }} />
        <YAxis type="category" dataKey="cellType" width={110} tick={{ fontSize: 9 }} tickLine={false} />
        <Tooltip
          contentStyle={{
            background: "#0b1220",
            border: "1px solid #1e293b",
            borderRadius: 10,
            fontSize: 11,
          }}
        />
        <Legend />
        <Bar dataKey="tumor" name="Tumour" stackId="a" fill="#2dd4bf" radius={[0, 0, 0, 0]} />
        <Bar dataKey="normal" name="Normal" stackId="a" fill="#7dd3fc" radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
