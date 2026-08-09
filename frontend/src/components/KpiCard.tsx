import type { ReactNode } from 'react';

export default function KpiCard({
  label,
  value,
  unit,
  accent = 'default',
  sublabel,
  pending = false,
}: {
  label: string;
  value?: ReactNode;
  unit?: string;
  accent?: 'default' | 'amber' | 'cyan' | 'red' | 'green';
  sublabel?: string;
  pending?: boolean;
}) {
  const accentColor = {
    default: 'text-[var(--color-ink)]',
    amber: 'text-[var(--color-amber)]',
    cyan: 'text-[var(--color-cyan)]',
    red: 'text-[var(--color-red)]',
    green: 'text-[var(--color-green)]',
  }[accent];

  return (
    <div className="relative bg-[var(--color-panel)] border border-[var(--color-line)] rounded-sm p-4 overflow-hidden group hover:border-[var(--color-line-bright)] transition-colors">
      <div className="absolute top-0 left-0 w-6 h-px bg-[var(--color-line-bright)]" />
      <div className="mono text-[10px] uppercase tracking-widest text-[var(--color-ink-faint)] mb-2">
        {label}
      </div>
      {pending ? (
        <div className="mono text-sm text-[var(--color-ink-faint)]">— pending ingestion —</div>
      ) : (
        <div className="flex items-baseline gap-1.5">
          <span className={`mono text-3xl font-semibold tabular-nums ${accentColor}`}>{value}</span>
          {unit && <span className="mono text-xs text-[var(--color-ink-dim)]">{unit}</span>}
        </div>
      )}
      {sublabel && !pending && (
        <div className="mono text-[10px] text-[var(--color-ink-faint)] mt-1">{sublabel}</div>
      )}
    </div>
  );
}
