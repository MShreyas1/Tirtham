import React, { createContext, useContext, useState, ReactNode } from 'react';
import { User } from '../types';
import { login as apiLogin, register as apiRegister } from '../api/auth';

interface AuthState {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, displayName: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthState>({
  user: null,
  token: null,
  login: async () => {},
  register: async () => {},
  logout: () => {},
});

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);

  const login = async (email: string, password: string) => {
    const resp = await apiLogin(email, password);
    setUser(resp.user);
    setToken(resp.accessToken);
  };

  const register = async (email: string, displayName: string, password: string) => {
    const resp = await apiRegister(email, displayName, password);
    setUser(resp.user);
    setToken(resp.accessToken);
  };

  const logout = () => {
    setUser(null);
    setToken(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
