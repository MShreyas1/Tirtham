/**
 * Feature flag: set to true after local backend is verified with real data.
 * Steps:
 *  1. docker compose up -d
 *  2. cd backend && alembic upgrade head
 *  3. python -m pipeline.run --steps=seed_mock
 *  4. Flip USE_REAL_API to true
 *  5. Delete mockData.ts and this flag once backend is deployed
 */
export const USE_REAL_API = false;

export const API_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000';
