import axios from 'axios';
import type {
  Earthquake,
  IngestionStats,
  DataHealthResponse,
} from '../types/api';

// In dev, Vite proxies /api -> http://localhost:8000 (see vite.config.ts).
// In production, set VITE_API_BASE_URL to the deployed backend URL.
const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '/api';

const client = axios.create({ baseURL: BASE_URL, timeout: 15000 });

export const api = {
  health: () => client.get('/health').then((r) => r.data),

  dataHealth: () => client.get<DataHealthResponse>('/data-health').then((r) => r.data),

  earthquakes: (params?: { min_magnitude?: number; limit?: number }) =>
    client.get<Earthquake[]>('/earthquakes', { params }).then((r) => r.data),

  earthquakesNearby: (lat: number, lon: number, radiusKm = 3000, limit = 200) =>
    client
      .get<Earthquake[]>('/earthquakes/nearby', {
        params: { lat, lon, radius_km: radiusKm, limit },
      })
      .then((r) => r.data),

  refreshEarthquakes: (window: 'hour' | 'day' | 'week' | 'month' = 'day') =>
    client
      .post<IngestionStats>('/earthquakes/refresh', null, { params: { window } })
      .then((r) => r.data),
};

export default api;
