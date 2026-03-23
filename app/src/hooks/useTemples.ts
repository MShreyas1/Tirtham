import { useState, useEffect } from 'react';
import { Temple } from '../types';
import { fetchTemples } from '../api/temples';

interface UseTemplesResult {
  temples: Temple[];
  loading: boolean;
  error: string | null;
  refresh: () => void;
}

export function useTemples(q?: string): UseTemplesResult {
  const [temples, setTemples] = useState<Temple[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);

    fetchTemples({ q: q || undefined, limit: 50 })
      .then((resp) => {
        if (!cancelled) {
          setTemples(resp.temples);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err.message ?? 'Failed to load temples');
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [q, tick]);

  return { temples, loading, error, refresh: () => setTick((n) => n + 1) };
}
