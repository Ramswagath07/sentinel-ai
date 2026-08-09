import type { DataSourceStatus } from '../types/api';
import StatusBadgeComponent from './StatusBadge';

const ALL_SOURCES = ['USGS', 'Open-Meteo', 'OpenAQ', 'NASA EONET'];

export default function SourceHealthPanel({ sources }: { sources: DataSourceStatus[] }) {
  const bySource = new Map(sources.map((s) => [s.source, s]));

  return (
    <div className="bg-[var(--color-panel)] border border-[var(--color-line)] rounded-sm">
      <div className="mono text-[10px] uppercase tracking-widest text-[var(--color-ink-faint)] px-4 py-3 border-b border-[var(--color-line)]">
        Source Health
      </div>
      <div className="divide-y divide-[var(--color-line)]">
        {ALL_SOURCES.map((name) => {
          const s = bySource.get(name);
          return (
            <div key={name} className="flex items-center justify-between px-4 py-2.5">
              <span className="text-xs text-[var(--color-ink)]">{name}</span>
              <div className="flex items-center gap-3">
                {s && (
                  <span className="mono text-[10px] text-[var(--color-ink-faint)]">
                    {s.records_inserted} new
                  </span>
                )}
                <StatusBadgeComponent status={s ? s.status : 'UNKNOWN'} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
