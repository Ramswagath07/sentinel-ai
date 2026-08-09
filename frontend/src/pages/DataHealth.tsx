import { useEffect, useState } from 'react';
import api from '../services/api';
import type { DataSourceStatus } from '../types/api';
import StatusBadge from '../components/StatusBadge';

export default function DataHealth() {
  const [sources, setSources] = useState<DataSourceStatus[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .dataHealth()
      .then((r) => setSources(r.sources))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="p-5">
      <h2 className="text-sm font-semibold mb-1">Data Health</h2>
      <p className="mono text-[11px] text-[var(--color-ink-faint)] mb-5">
        Ingestion status per external source. Records collected, failures, and duplicate
        detection are logged on every run — nothing here is fabricated or simulated.
      </p>

      {loading && <div className="mono text-xs text-[var(--color-ink-faint)]">Loading…</div>}

      {!loading && sources.length === 0 && (
        <div className="mono text-xs text-[var(--color-ink-faint)] border border-[var(--color-line)] rounded-sm p-4 bg-[var(--color-panel)]">
          No ingestion runs recorded yet. Trigger a refresh from the Live Command Center.
        </div>
      )}

      <div className="grid gap-3">
        {sources.map((s) => (
          <div
            key={s.source}
            className="border border-[var(--color-line)] bg-[var(--color-panel)] rounded-sm p-4"
          >
            <div className="flex items-center justify-between mb-3">
              <span className="font-medium text-sm">{s.source}</span>
              <StatusBadge status={s.status} />
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mono text-xs">
              <div>
                <div className="text-[var(--color-ink-faint)] text-[10px] uppercase">Received</div>
                <div className="text-[var(--color-ink)]">{s.records_received}</div>
              </div>
              <div>
                <div className="text-[var(--color-ink-faint)] text-[10px] uppercase">Inserted</div>
                <div className="text-[var(--color-green)]">{s.records_inserted}</div>
              </div>
              <div>
                <div className="text-[var(--color-ink-faint)] text-[10px] uppercase">Duplicates</div>
                <div className="text-[var(--color-ink-dim)]">{s.duplicates}</div>
              </div>
              <div>
                <div className="text-[var(--color-ink-faint)] text-[10px] uppercase">Last success</div>
                <div className="text-[var(--color-ink-dim)]">
                  {s.last_success_at ? new Date(s.last_success_at).toLocaleTimeString() : '—'}
                </div>
              </div>
            </div>
            {s.last_error && (
              <div className="mt-3 mono text-[11px] text-[var(--color-red)] bg-[var(--color-red)]/5 border border-[var(--color-red-dim)] rounded-sm p-2 break-all">
                {s.last_error}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
