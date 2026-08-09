import { useState } from 'react';
import type { Location } from '../types/api';

const LOCATIONS: Location[] = [
  { name: 'Chennai', country: 'India', lat: 13.0827, lon: 80.2707 },
  { name: 'Mumbai', country: 'India', lat: 19.076, lon: 72.8777 },
  { name: 'Delhi', country: 'India', lat: 28.7041, lon: 77.1025 },
  { name: 'Bengaluru', country: 'India', lat: 12.9716, lon: 77.5946 },
  { name: 'Hyderabad', country: 'India', lat: 17.385, lon: 78.4867 },
  { name: 'Kolkata', country: 'India', lat: 22.5726, lon: 88.3639 },
  { name: 'Tokyo', country: 'Japan', lat: 35.6762, lon: 139.6503 },
  { name: 'London', country: 'United Kingdom', lat: 51.5072, lon: -0.1276 },
  { name: 'New York', country: 'United States', lat: 40.7128, lon: -74.006 },
];

export { LOCATIONS };

export default function TopBar({
  location,
  onLocationChange,
  onRefresh,
  refreshing,
  lastUpdated,
}: {
  location: Location;
  onLocationChange: (loc: Location) => void;
  onRefresh: () => void;
  refreshing: boolean;
  lastUpdated: Date | null;
}) {
  const [open, setOpen] = useState(false);

  return (
    <header className="flex items-center justify-between border-b border-[var(--color-line)] bg-[var(--color-panel)] px-5 py-3">
      <div className="flex items-center gap-3">
        <div className="relative w-7 h-7 flex items-center justify-center border border-[var(--color-amber)] rounded-sm">
          <span className="mono text-[var(--color-amber)] text-xs font-bold">S</span>
          <span className="absolute -top-1 -right-1 w-1.5 h-1.5 rounded-full bg-[var(--color-amber)] pulse-dot" />
        </div>
        <div>
          <h1 className="font-semibold tracking-tight text-[15px] leading-none">SentinelAI</h1>
          <p className="mono text-[10px] text-[var(--color-ink-faint)] tracking-wider uppercase mt-0.5">
            Urban Risk &amp; Disaster Intelligence
          </p>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <div className="relative">
          <button
            onClick={() => setOpen((o) => !o)}
            className="flex items-center gap-2 border border-[var(--color-line-bright)] bg-[var(--color-panel-raised)] rounded-sm px-3 py-1.5 mono text-xs hover:border-[var(--color-amber)] transition-colors"
          >
            <span className="text-[var(--color-cyan)]">◎</span>
            {location.name}, {location.country}
            <span className="text-[var(--color-ink-faint)]">▾</span>
          </button>
          {open && (
            <div className="absolute right-0 mt-1 w-56 bg-[var(--color-panel-raised)] border border-[var(--color-line-bright)] rounded-sm shadow-xl z-[1000] max-h-72 overflow-y-auto">
              {LOCATIONS.map((loc) => (
                <button
                  key={loc.name}
                  onClick={() => {
                    onLocationChange(loc);
                    setOpen(false);
                  }}
                  className={`w-full text-left px-3 py-2 mono text-xs hover:bg-[var(--color-panel)] transition-colors ${
                    loc.name === location.name ? 'text-[var(--color-amber)]' : 'text-[var(--color-ink)]'
                  }`}
                >
                  {loc.name}, {loc.country}
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="text-right hidden sm:block">
          <div className="mono text-[10px] text-[var(--color-ink-faint)] uppercase">Last Updated</div>
          <div className="mono text-xs text-[var(--color-ink-dim)]">
            {lastUpdated ? lastUpdated.toLocaleTimeString() : '—'}
          </div>
        </div>

        <button
          onClick={onRefresh}
          disabled={refreshing}
          className="mono text-xs uppercase tracking-wide border border-[var(--color-amber-dim)] text-[var(--color-amber)] bg-[var(--color-amber)]/10 rounded-sm px-3 py-1.5 hover:bg-[var(--color-amber)]/20 transition-colors disabled:opacity-50"
        >
          {refreshing ? 'Refreshing…' : 'Refresh Now'}
        </button>
      </div>
    </header>
  );
}
