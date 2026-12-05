"use client";

import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export function RocCurve({ data }: { data: { fpr: number; tpr: number }[] }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <LineChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: -12 }}>
        <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" />
        <XAxis dataKey="fpr" type="number" domain={[0, 1]} tickFormatter={(v) => v.toFixed(1)} />
        <YAxis type="number" domain={[0, 1]} tickFormatter={(v) => v.toFixed(1)} />
        <Tooltip
          contentStyle={{
            background: "#0b1220",
            border: "1px solid #1e293b",
            borderRadius: 10,
            fontSize: 11,
          }}
          formatter={(value) => (typeof value === "number" ? value.toFixed(3) : String(value ?? ""))}
        />
        <Line type="monotone" dataKey="tpr" stroke="#2dd4bf" strokeWidth={2} dot={false} />
      </LineChart>
    </ResponsiveContainer>
  );
}
