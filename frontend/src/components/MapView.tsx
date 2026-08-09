import { MapContainer, TileLayer, CircleMarker, Popup, Marker } from 'react-leaflet';
import L from 'leaflet';
import type { Earthquake } from '../types/api';

// Fix default marker icon paths (Vite/webpack bundling issue with Leaflet)
delete (L.Icon.Default.prototype as unknown as { _getIconUrl?: unknown })._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

function magnitudeColor(mag: number | null): string {
  if (mag === null) return '#4d5666';
  if (mag < 3) return '#3ddc84';
  if (mag < 4.5) return '#ffb020';
  if (mag < 6) return '#ff8a3d';
  return '#ff5c5c';
}

function magnitudeRadius(mag: number | null): number {
  if (mag === null) return 4;
  return Math.max(4, mag * 2.6);
}

export default function MapView({
  center,
  earthquakes,
}: {
  center: { lat: number; lon: number; name: string };
  earthquakes: Earthquake[];
}) {
  return (
    <MapContainer
      center={[center.lat, center.lon]}
      zoom={4}
      scrollWheelZoom
      className="h-full w-full rounded-sm"
      style={{ background: 'var(--color-panel)' }}
    >
      <TileLayer
        url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
      />

      <Marker position={[center.lat, center.lon]}>
        <Popup>
          <strong>{center.name}</strong>
          <br />
          Selected monitoring location
        </Popup>
      </Marker>

      {earthquakes.map((eq) => (
        <CircleMarker
          key={eq.id}
          center={[eq.latitude, eq.longitude]}
          radius={magnitudeRadius(eq.magnitude)}
          pathOptions={{
            color: magnitudeColor(eq.magnitude),
            fillColor: magnitudeColor(eq.magnitude),
            fillOpacity: 0.55,
            weight: 1.5,
          }}
        >
          <Popup>
            <div className="space-y-0.5">
              <div className="text-[var(--color-amber)] font-semibold">
                M{eq.magnitude?.toFixed(1) ?? '—'}
              </div>
              <div>{eq.place ?? 'Unknown location'}</div>
              <div className="text-[var(--color-ink-dim)]">
                Depth: {eq.depth_km !== null ? `${eq.depth_km.toFixed(1)} km` : 'n/a'}
              </div>
              <div className="text-[var(--color-ink-dim)]">
                {new Date(eq.event_time).toLocaleString()}
              </div>
              <div className="text-[var(--color-ink-faint)]">ID: {eq.source_event_id}</div>
              {eq.tsunami && <div className="text-[var(--color-red)]">⚠ Tsunami flag set</div>}
            </div>
          </Popup>
        </CircleMarker>
      ))}
    </MapContainer>
  );
}
