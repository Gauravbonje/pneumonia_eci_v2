"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { apiRequest, AuthSessionResponse, setCsrfToken } from "@/lib/api";

interface AuthContextValue {
  session: AuthSessionResponse | null;
  loading: boolean;
  refreshSession: () => Promise<AuthSessionResponse | null>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue>({
  session: null,
  loading: true,
  refreshSession: async () => null,
  logout: async () => {},
});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<AuthSessionResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const pathname = usePathname();
  const router = useRouter();

  const refreshSession = useCallback(async (): Promise<AuthSessionResponse | null> => {
    try {
      const me = await apiRequest<AuthSessionResponse>("/api/v1/auth/me");
      setCsrfToken(me.csrf_token);
      setSession(me);
      return me;
    } catch {
      setCsrfToken(null);
      setSession(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshSession();
  }, [refreshSession]);

  useEffect(() => {
    if (!loading && !session && pathname !== "/login") {
      router.replace("/login");
    }
  }, [loading, session, pathname, router]);

  const logout = useCallback(async () => {
    try {
      await apiRequest("/api/v1/auth/logout", { method: "POST" });
    } catch {
      // clear local session regardless
    } finally {
      setCsrfToken(null);
      setSession(null);
      router.replace("/login");
    }
  }, [router]);

  return (
    <AuthContext.Provider value={{ session, loading, refreshSession, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
