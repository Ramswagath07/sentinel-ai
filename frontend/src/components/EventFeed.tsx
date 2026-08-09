import type { Earthquake } from '../types/api';

function timeAgo(iso: string): string {
  const diffMs = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diffMs / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

function magBadgeColor(mag: number | null): string {
  if (mag === null) return 'text-[var(--color-ink-faint)] border-[var(--color-line-bright)]';
  if (mag < 3) return 'text-[var(--color-green)] border-[var(--color-green-dim)]';
  if (mag < 4.5) return 'text-[var(--color-amber)] border-[var(--color-amber-dim)]';
  if (mag < 6) return 'text-orange-400 border-orange-900';
  return 'text-[var(--color-red)] border-[var(--color-red-dim)]';
}

export default function EventFeed({ earthquakes }: { earthquakes: Earthquake[] }) {
  const sorted = [...earthquakes].sort(
    (a, b) => new Date(b.event_time).getTime() - new Date(a.event_time).getTime()
  );

  return (
    <div className="flex flex-col h-full">
      <div className="mono text-[10px] uppercase tracking-widest text-[var(--color-ink-faint)] px-4 py-3 border-b border-[var(--color-line)]">
        Live Event Feed · {earthquakes.length} records
      </div>
      <div className="flex-1 overflow-y-auto divide-y divide-[var(--color-line)]">
        {sorted.length === 0 && (
          <div className="p-4 mono text-xs text-[var(--color-ink-faint)]">
            No earthquake records ingested yet. Click "Refresh Now" to pull the live USGS feed.
          </div>
        )}
        {sorted.map((eq) => (
          <a
            key={eq.id}
            href={eq.url ?? undefined}
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-3 px-4 py-2.5 hover:bg-white/[0.02] transition-colors"
          >
            <span
              className={`mono text-xs font-semibold border rounded-sm px-1.5 py-0.5 shrink-0 ${magBadgeColor(
                eq.magnitude
              )}`}
            >
              M{eq.magnitude?.toFixed(1) ?? '?'}
            </span>
            <span className="flex-1 min-w-0 text-xs truncate text-[var(--color-ink-dim)]">
              {eq.place ?? 'Unknown location'}
            </span>
            <span className="mono text-[10px] text-[var(--color-ink-faint)] shrink-0">
              {timeAgo(eq.event_time)}
            </span>
          </a>
        ))}
      </div>
    </div>
  );
}
