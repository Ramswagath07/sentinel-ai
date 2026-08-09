export interface Earthquake {
  id: number;
  source: string;
  source_event_id: string;
  magnitude: number | null;
  place: string | null;
  depth_km: number | null;
  latitude: number;
  longitude: number;
  event_time: string;
  tsunami: boolean;
  alert_level: string | null;
  event_type: string | null;
  url: string | null;
}

export interface IngestionStats {
  source: string;
  records_received: number;
  records_inserted: number;
  duplicates: number;
  rejected: number;
  status: string;
  timestamp: string;
}

export type SourceStatusLevel = 'ONLINE' | 'DEGRADED' | 'OFFLINE';

export interface DataSourceStatus {
  source: string;
  status: SourceStatusLevel;
  last_success_at: string | null;
  last_attempt_at: string | null;
  records_received: number;
  records_inserted: number;
  duplicates: number;
  last_error: string | null;
}

export interface DataHealthResponse {
  sources: DataSourceStatus[];
}

export interface Location {
  name: string;
  country: string;
  lat: number;
  lon: number;
}
