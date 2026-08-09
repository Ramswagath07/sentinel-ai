import { useCallback, useEffect, useMemo, useState } from 'react';
import api from '../services/api';
import type { DataSourceStatus, Earthquake, Location } from '../types/api';
import KpiCard from '../components/KpiCard';
import MapView from '../components/MapView';
import EventFeed from '../components/EventFeed';
import SourceHealthPanel from '../components/SourceHealthPanel';

export default function CommandCenter({ location }: { location: Location }) {
  const [earthquakes, setEarthquakes] = useState<Earthquake[]>([]);
  const [sources, setSources] = useState<DataSourceStatus[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [eqs, health] = await Promise.all([
        api.earthquakesNearby(location.lat, location.lon, 3000, 300),
        api.dataHealth(),
      ]);
      setEarthquakes(eqs);
      setSources(health.sources);
      setError(null);
    } catch (e) {
      setError(
        e instanceof Error
          ? `Unable to reach backend API: ${e.message}`
          : 'Unable to reach backend API.'
      );
    } finally {
      setLoading(false);
    }
  }, [location]);

  useEffect(() => {
    setLoading(true);
    load();
  }, [load]);

  const last24h = useMemo(
    () =>
      earthquakes.filter(
        (eq) => Date.now() - new Date(eq.event_time).getTime() < 24 * 3600 * 1000
      ),
    [earthquakes]
  );

  const largest = useMemo(
    () =>
      earthquakes.reduce<Earthquake | null>((max, eq) => {
        if (eq.magnitude === null) return max;
        if (!max || (max.magnitude ?? -Infinity) < eq.magnitude) return eq;
        return max;
      }, null),
    [earthquakes]
  );

  return (
    <div className="flex flex-col h-full">
      {error && (
        <div className="mx-5 mt-4 mono text-xs text-[var(--color-red)] border border-[var(--color-red-dim)] bg-[var(--color-red)]/5 rounded-sm px-3 py-2">
          {error} — is the backend running on :8000? (see README "Running locally")
        </div>
      )}

      {/* KPI row */}
      <div className="grid grid-cols-2 lg:grid-cols-6 gap-3 p-5 pb-0">
        <KpiCard label="Environmental Risk" pending sublabel="Risk engine — Phase 12" />
        <KpiCard label="Active Alerts" pending sublabel="Alert system — Phase 17" />
        <KpiCard
          label="Earthquakes 24h"
          value={loading ? '—' : last24h.length}
          accent={last24h.length > 0 ? 'amber' : 'default'}
        />
        <KpiCard
          label="Largest Nearby"
          value={loading ? '—' : largest?.magnitude?.toFixed(1) ?? '—'}
          unit={largest ? 'Mw' : undefined}
          accent="cyan"
          sublabel={largest?.place ?? undefined}
        />
        <KpiCard label="Current PM2.5" pending sublabel="OpenAQ ingestion — Phase 5" />
        <KpiCard label="Temperature" pending sublabel="Open-Meteo ingestion — Phase 4" />
      </div>

      {/* Main grid: map + side panels */}
      <div className="flex-1 grid grid-cols-1 xl:grid-cols-[1fr_320px] gap-3 p-5 min-h-0">
        <div className="min-h-[420px] xl:min-h-0 border border-[var(--color-line)] rounded-sm overflow-hidden">
          <MapView center={{ lat: location.lat, lon: location.lon, name: location.name }} earthquakes={earthquakes} />
        </div>

        <div className="flex flex-col gap-3 min-h-0">
          <SourceHealthPanel sources={sources} />
          <div className="flex-1 min-h-[240px] border border-[var(--color-line)] rounded-sm bg-[var(--color-panel)] overflow-hidden">
            <EventFeed earthquakes={earthquakes.slice(0, 50)} />
          </div>
        </div>
      </div>
    </div>
  );
}
