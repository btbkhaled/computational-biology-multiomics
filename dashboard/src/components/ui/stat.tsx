import type { HTMLAttributes } from "react";

import { cn } from "@/lib/utils";

export function Stat({
  label,
  value,
  detail,
  className,
}: {
  label: string;
  value: string | number;
  detail?: string;
  className?: string;
}) {
  return (
    <div className={cn("rounded-xl border border-border/60 bg-card/60 p-4", className)}>
      <p className="text-[9px] uppercase tracking-[0.14em] text-muted">{label}</p>
      <p className="mt-1 font-mono text-xl font-semibold text-foreground">{value}</p>
      {detail ? <p className="mt-1 text-[10px] leading-relaxed text-muted">{detail}</p> : null}
    </div>
  );
}

export function KeyValue({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="flex items-baseline justify-between gap-4 border-b border-border/40 py-2 last:border-0">
      <span className="text-[10px] text-muted">{label}</span>
      <span className="text-right font-mono text-[10px] text-foreground">{value}</span>
    </div>
  );
}

export function TableShell({
  children,
  className,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn("overflow-x-auto scrollbar-thin", className)} {...props}>
      {children}
    </div>
  );
}
