import { User } from '../types';
import { apiFetch } from './client';

interface AuthResponse {
  accessToken: string;
  user: User;
}

export function register(
  email: string,
  displayName: string,
  password: string,
): Promise<AuthResponse> {
  return apiFetch<AuthResponse>('/api/v1/auth/register', {
    method: 'POST',
    body: JSON.stringify({ email, displayName, password }),
  });
}

export function login(email: string, password: string): Promise<AuthResponse> {
  return apiFetch<AuthResponse>('/api/v1/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
}

export function fetchMe(token: string): Promise<User> {
  return apiFetch<User>('/api/v1/auth/me', { token });
}
