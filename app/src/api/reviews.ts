import { Review } from '../types';
import { apiFetch } from './client';

interface ReviewListResponse {
  total: number;
  reviews: Review[];
}

interface ReviewFeedItem extends Review {
  templeName: string;
}

interface ReviewFeedResponse {
  total: number;
  reviews: ReviewFeedItem[];
}

export interface ReviewInput {
  rating: number;
  title: string;
  body: string;
  visitDate?: string;
  crowdLevel: Review['crowdLevel'];
  cleanliness: number;
  accessibility: number;
  photos?: string[];
}

export function fetchTempleReviews(
  templeId: string,
  params?: { limit?: number; offset?: number; sort?: 'recent' | 'helpful' },
): Promise<ReviewListResponse> {
  const query = new URLSearchParams();
  if (params?.limit != null) query.set('limit', String(params.limit));
  if (params?.offset != null) query.set('offset', String(params.offset));
  if (params?.sort) query.set('sort', params.sort);
  const qs = query.toString();
  return apiFetch<ReviewListResponse>(
    `/api/v1/temples/${templeId}/reviews${qs ? `?${qs}` : ''}`,
  );
}

export function fetchFeedReviews(params?: {
  limit?: number;
  offset?: number;
}): Promise<ReviewFeedResponse> {
  const query = new URLSearchParams();
  if (params?.limit != null) query.set('limit', String(params.limit));
  if (params?.offset != null) query.set('offset', String(params.offset));
  const qs = query.toString();
  return apiFetch<ReviewFeedResponse>(`/api/v1/reviews/feed${qs ? `?${qs}` : ''}`);
}

export function postReview(
  templeId: string,
  data: ReviewInput,
  token: string,
): Promise<Review> {
  return apiFetch<Review>(`/api/v1/temples/${templeId}/reviews`, {
    method: 'POST',
    body: JSON.stringify(data),
    token,
  });
}

export function voteHelpful(
  reviewId: string,
  token: string,
): Promise<{ helpfulCount: number }> {
  return apiFetch<{ helpfulCount: number }>(`/api/v1/reviews/${reviewId}/helpful`, {
    method: 'POST',
    token,
  });
}
