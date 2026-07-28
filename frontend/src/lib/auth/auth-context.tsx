"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { api, clearToken, getToken, setToken } from "@/lib/api/client";
import type { Token, UserCreate as UserCreateType } from "@/lib/api/types";

const PROFILE_STORAGE_KEY = "homeops-profile";

export interface KnownProfile {
  name?: string;
  email: string;
}

interface AuthContextValue {
  token: string | null;
  profile: KnownProfile | null;
  status: "loading" | "authenticated" | "unauthenticated";
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = React.createContext<AuthContextValue | null>(null);

function readProfile(): KnownProfile | null {
  if (typeof window === "undefined") return null;
  const raw = localStorage.getItem(PROFILE_STORAGE_KEY);
  return raw ? (JSON.parse(raw) as KnownProfile) : null;
}

function writeProfile(profile: KnownProfile) {
  localStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(profile));
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const [token, setTokenState] = React.useState<string | null>(null);
  const [profile, setProfile] = React.useState<KnownProfile | null>(null);
  const [status, setStatus] = React.useState<AuthContextValue["status"]>("loading");

  React.useEffect(() => {
    // Deliberately not migrated to useSyncExternalStore: this needs a real,
    // distinct "loading" phase (not just authenticated/unauthenticated) so
    // the app-shell layout's redirect-if-unauthenticated effect never fires
    // before the real token has been read from localStorage. A
    // useSyncExternalStore-based version was tried and verified live to
    // cause a real flash-redirect to /login on reload for authenticated
    // users — reverted in favor of correctness over lint cleanliness here.
    const existing = getToken();
    // eslint-disable-next-line react-hooks/set-state-in-effect
    setTokenState(existing);
    setProfile(readProfile());
    setStatus(existing ? "authenticated" : "unauthenticated");
  }, []);

  React.useEffect(() => {
    function handleUnauthorized() {
      clearToken();
      setTokenState(null);
      setStatus("unauthenticated");
      router.push("/login");
    }
    window.addEventListener("homeops:unauthorized", handleUnauthorized);
    return () => window.removeEventListener("homeops:unauthorized", handleUnauthorized);
  }, [router]);

  const login = React.useCallback(async (email: string, password: string) => {
    const form = new URLSearchParams();
    form.set("username", email);
    form.set("password", password);
    const result = await api.postForm<Token>("/auth/login", form);
    setToken(result.access_token);
    setTokenState(result.access_token);
    const existing = readProfile();
    const nextProfile: KnownProfile = {
      email,
      name: existing?.email === email ? existing.name : undefined,
    };
    writeProfile(nextProfile);
    setProfile(nextProfile);
    setStatus("authenticated");
  }, []);

  const register = React.useCallback(async (name: string, email: string, password: string) => {
    const payload: UserCreateType = { name, email, password };
    await api.post("/auth/register", payload);
    await login(email, password);
    const nextProfile: KnownProfile = { name, email };
    writeProfile(nextProfile);
    setProfile(nextProfile);
  }, [login]);

  const logout = React.useCallback(() => {
    clearToken();
    localStorage.removeItem(PROFILE_STORAGE_KEY);
    setTokenState(null);
    setProfile(null);
    setStatus("unauthenticated");
    router.push("/login");
  }, [router]);

  const value = React.useMemo(
    () => ({ token, profile, status, login, register, logout }),
    [token, profile, status, login, register, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = React.useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
