import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User, UserRole } from '@/types';
import apiClient from '@/api/apiClient';
import { API_ENDPOINTS } from '@/api/endpoints';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: { email?: string; username?: string; password: string }) => Promise<void>;
  logout: () => void;
  switchRole: (role: UserRole) => void;
  isDarkMode: boolean;
  toggleDarkMode: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isDarkMode, setIsDarkMode] = useState(false);

  // Attempt to restore session on mount
  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('accessToken');
      if (token) {
        try {
          const res = await apiClient.get(API_ENDPOINTS.AUTH.USERS + 'me/');
          setUser(res.data.data);
          setIsAuthenticated(true);
          localStorage.setItem('userRole', res.data.data.role);
        } catch (error) {
          console.error("Session restore failed", error);
          logout();
        }
      }
      setIsLoading(false);
    };

    initAuth();
  }, []);

  const login = async (credentials: { email?: string; username?: string; password: string }) => {
    setIsLoading(true);
    try {
      // DRF Simple JWT expects 'username' and 'password' normally if default.
      // Assuming email can be passed if CustomUser backend supports it, otherwise fallback to username
      const payload = {
        username: credentials.username || credentials.email,
        password: credentials.password
      };

      const response = await apiClient.post(API_ENDPOINTS.AUTH.LOGIN, payload);

      const { access, refresh } = response.data.data || response.data;

      localStorage.setItem('accessToken', access);
      localStorage.setItem('refreshToken', refresh);
      setIsAuthenticated(true);

      // Immediately fetch profile
      const profileRes = await apiClient.get(API_ENDPOINTS.AUTH.USERS + 'me/', {
        headers: { Authorization: `Bearer ${access}` }
      });
      setUser(profileRes.data.data);
      localStorage.setItem('userRole', profileRes.data.data.role);

    } catch (error) {
      console.error("Login Error:", error);
      throw error;
    } finally {
      setIsLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
    localStorage.removeItem('userRole');
    setUser(null);
    setIsAuthenticated(false);
    window.location.href = "/login";
  };

  const switchRole = (role: UserRole) => {
    if (user) {
      setUser(prev => prev ? { ...prev, role } : null);
      localStorage.setItem('userRole', role);
    }
  };

  const toggleDarkMode = () => {
    setIsDarkMode(prev => {
      const next = !prev;
      document.documentElement.classList.toggle('dark', next);
      return next;
    });
  };

  return (
    <AuthContext.Provider value={{ user, isAuthenticated, isLoading, login, logout, switchRole, isDarkMode, toggleDarkMode }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
