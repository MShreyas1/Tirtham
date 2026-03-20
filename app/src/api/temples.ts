import { Temple } from '../types';
import { apiFetch } from './client';

interface TempleListResponse {
  total: number;
  temples: Temple[];
}

export function fetchTemples(params?: {
  q?: string;
  state?: string;
  deity?: string;
  lat?: number;
  lng?: number;
  radius_km?: number;
  limit?: number;
  offset?: number;
}): Promise<TempleListResponse> {
  const query = new URLSearchParams();
  if (params?.q) query.set('q', params.q);
  if (params?.state) query.set('state', params.state);
  if (params?.deity) query.set('deity', params.deity);
  if (params?.lat != null) query.set('lat', String(params.lat));
  if (params?.lng != null) query.set('lng', String(params.lng));
  if (params?.radius_km != null) query.set('radius_km', String(params.radius_km));
  if (params?.limit != null) query.set('limit', String(params.limit));
  if (params?.offset != null) query.set('offset', String(params.offset));

  const qs = query.toString();
  return apiFetch<TempleListResponse>(`/api/v1/temples${qs ? `?${qs}` : ''}`);
}

export function fetchTemple(id: string): Promise<Temple> {
  return apiFetch<Temple>(`/api/v1/temples/${id}`);
}
