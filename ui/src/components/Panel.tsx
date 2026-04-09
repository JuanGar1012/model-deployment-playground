import type { PropsWithChildren, ReactNode } from "react";

type PanelProps = PropsWithChildren<{
  title: string;
  subtitle?: string;
  action?: ReactNode;
  className?: string;
}>;

export function Panel({ title, subtitle, action, className = "", children }: PanelProps) {
  return (
    <section className={`rounded-[28px] border border-black/5 bg-white/90 p-6 shadow-card ${className}`}>
      <div className="mb-5 flex items-start justify-between gap-4">
        <div>
          <h2 className="font-display text-xl font-semibold text-ink">{title}</h2>
          {subtitle ? <p className="mt-1 text-sm text-slate/80">{subtitle}</p> : null}
        </div>
        {action}
      </div>
      {children}
    </section>
  );
}
