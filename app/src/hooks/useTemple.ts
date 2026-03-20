import { useState, useEffect } from 'react';
import { Temple, Review } from '../types';
import { fetchTemple } from '../api/temples';
import { fetchTempleReviews } from '../api/reviews';

interface UseTempleResult {
  temple: Temple | null;
  reviews: Review[];
  loading: boolean;
  error: string | null;
}

export function useTemple(id: string | undefined): UseTempleResult {
  const [temple, setTemple] = useState<Temple | null>(null);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    let cancelled = false;
    setLoading(true);
    setError(null);

    Promise.all([fetchTemple(id), fetchTempleReviews(id)])
      .then(([templeData, reviewsData]) => {
        if (!cancelled) {
          setTemple(templeData);
          setReviews(reviewsData.reviews);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err.message ?? 'Failed to load temple');
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [id]);

  return { temple, reviews, loading, error };
}
