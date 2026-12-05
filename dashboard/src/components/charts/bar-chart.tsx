"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export function HorizontalBarChart({
  data,
  dataKey = "value",
  labelKey = "name",
  color = "#2dd4bf",
  height = 260,
}: {
  data: Record<string, string | number>[];
  dataKey?: string;
  labelKey?: string;
  color?: string;
  height?: number;
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout="vertical" margin={{ top: 4, right: 12, bottom: 4, left: 8 }}>
        <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" horizontal={false} />
        <XAxis type="number" tick={{ fontSize: 9 }} />
        <YAxis
          type="category"
          dataKey={labelKey}
          width={150}
          tick={{ fontSize: 9 }}
          tickLine={false}
        />
        <Tooltip
          contentStyle={{
            background: "#0b1220",
            border: "1px solid #1e293b",
            borderRadius: 10,
            fontSize: 11,
          }}
        />
        <Bar dataKey={dataKey} fill={color} radius={[0, 4, 4, 0]}>
          {data.map((entry) => (
            <Cell key={String(entry[labelKey])} fill={color} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
