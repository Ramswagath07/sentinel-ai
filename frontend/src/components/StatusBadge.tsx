import type { SourceStatusLevel } from '../types/api';

const CONFIG: Record<SourceStatusLevel, { color: string; label: string; dot: string }> = {
  ONLINE: { color: 'text-[var(--color-green)]', label: 'ONLINE', dot: 'bg-[var(--color-green)]' },
  DEGRADED: { color: 'text-[var(--color-amber)]', label: 'DEGRADED', dot: 'bg-[var(--color-amber)]' },
  OFFLINE: { color: 'text-[var(--color-red)]', label: 'OFFLINE', dot: 'bg-[var(--color-red)]' },
};

export default function StatusBadge({
  status,
  label,
}: {
  status: SourceStatusLevel | 'UNKNOWN';
  label?: string;
}) {
  const cfg = status === 'UNKNOWN'
    ? { color: 'text-[var(--color-ink-faint)]', label: 'NO DATA', dot: 'bg-[var(--color-ink-faint)]' }
    : CONFIG[status];

  return (
    <span className="inline-flex items-center gap-1.5 mono text-[10px] tracking-wider uppercase">
      <span className={`relative flex h-1.5 w-1.5`}>
        <span className={`absolute inline-flex h-full w-full rounded-full ${cfg.dot} ${status === 'ONLINE' ? 'pulse-dot' : ''}`} />
      </span>
      <span className={cfg.color}>{label ?? cfg.label}</span>
    </span>
  );
}
