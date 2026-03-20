import { useState, useEffect } from 'react';
import { Review } from '../types';
import { fetchFeedReviews } from '../api/reviews';

interface ReviewFeedItem extends Review {
  templeName: string;
}

interface UseFeedReviewsResult {
  reviews: ReviewFeedItem[];
  loading: boolean;
  error: string | null;
}

export function useFeedReviews(): UseFeedReviewsResult {
  const [reviews, setReviews] = useState<ReviewFeedItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);

    fetchFeedReviews({ limit: 30 })
      .then((resp) => {
        if (!cancelled) setReviews(resp.reviews as ReviewFeedItem[]);
      })
      .catch((err) => {
        if (!cancelled) setError(err.message ?? 'Failed to load reviews');
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return { reviews, loading, error };
}
