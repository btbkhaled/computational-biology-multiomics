import Link from "next/link";
import { Activity, ArrowUpRight, Dna, FlaskConical, Menu } from "lucide-react";

const links = [
  { href: "/", label: "Overview" },
  { href: "/differential-expression", label: "Differential expression" },
  { href: "/enrichment", label: "Pathways" },
  { href: "/single-cell", label: "Single-cell" },
  { href: "/multi-omics", label: "Multi-omics" },
  { href: "/depmap", label: "DepMap" },
  { href: "/methods", label: "Methods" },
];

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b border-border/70 bg-background/85 backdrop-blur-xl">
      <div className="mx-auto flex h-16 w-full max-w-[1500px] items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <Link href="/" className="flex items-center gap-3">
          <span className="grid size-9 place-items-center rounded-xl border border-primary/25 bg-primary/10 text-primary">
            <Dna className="size-5" strokeWidth={1.6} />
          </span>
          <span>
            <span className="block text-sm font-semibold tracking-tight">Multi-Omics Intelligence</span>
            <span className="block font-mono text-[9px] uppercase tracking-[0.2em] text-muted">
              LUAD · TCGA · GEO · DepMap
            </span>
          </span>
        </Link>

        <nav className="hidden items-center gap-1 xl:flex">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="rounded-lg px-2.5 py-2 text-[11px] text-muted transition-colors hover:bg-white/5 hover:text-foreground"
            >
              {link.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <span className="hidden items-center gap-1.5 rounded-full border border-emerald-500/25 bg-emerald-500/10 px-2.5 py-1 font-mono text-[9px] uppercase tracking-[0.12em] text-emerald-300 sm:flex">
            <Activity className="size-3" />
            Research use only
          </span>
          <Link
            href="/methods"
            className="hidden items-center gap-1.5 rounded-lg border border-border bg-card px-3 py-2 text-[11px] font-medium text-foreground transition-colors hover:border-primary/30 sm:flex"
          >
            <FlaskConical className="size-3.5 text-primary" />
            Protocol
            <ArrowUpRight className="size-3 text-muted" />
          </Link>
          <Menu className="size-5 text-muted xl:hidden" />
        </div>
      </div>
    </header>
  );
}

export function SiteFooter() {
  return (
    <footer className="border-t border-border/60 bg-card/30">
      <div className="mx-auto flex w-full max-w-[1500px] flex-col gap-3 px-4 py-6 text-[10px] text-muted sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">
        <p>
          © {new Date().getFullYear()} Multi-Omics Intelligence. Research use only — not a
          diagnostic or clinical decision tool.
        </p>
        <p className="font-mono">
          TCGA-LUAD · GSE10072 · GSE131907 · DepMap 24Q4 · Ensembl 116 · MSigDB 2026.2.Hs
        </p>
      </div>
    </footer>
  );
}
