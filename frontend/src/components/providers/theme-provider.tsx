"use client";

import * as React from "react";
import { THEME_STORAGE_KEY } from "@/lib/theme";

type Theme = "light" | "dark" | "system";
type ResolvedTheme = "light" | "dark";

type ThemeContextValue = {
  theme: Theme;
  resolvedTheme: ResolvedTheme;
  setTheme: (theme: Theme) => void;
};

const ThemeContext = React.createContext<ThemeContextValue | null>(null);

function noopSubscribe() {
  return () => {};
}

function readStoredTheme(): Theme {
  const stored = localStorage.getItem(THEME_STORAGE_KEY) as Theme | null;
  return stored ?? "dark";
}

function getServerTheme(): Theme {
  return "dark";
}

function getSystemThemeSnapshot(): ResolvedTheme {
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function getServerSystemTheme(): ResolvedTheme {
  return "dark";
}

function subscribeToSystemTheme(onChange: () => void) {
  const mql = window.matchMedia("(prefers-color-scheme: dark)");
  mql.addEventListener("change", onChange);
  return () => mql.removeEventListener("change", onChange);
}

function applyThemeClass(resolved: ResolvedTheme) {
  const root = document.documentElement;
  root.classList.toggle("dark", resolved === "dark");
  root.style.colorScheme = resolved;
}

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  // Reads the persisted preference without a mount effect — the SSR
  // snapshot ("dark") matches the very first client render, then React
  // reconciles to the real stored value right after hydration.
  const storedTheme = React.useSyncExternalStore(noopSubscribe, readStoredTheme, getServerTheme);
  const [themeOverride, setThemeOverride] = React.useState<Theme | null>(null);
  const theme = themeOverride ?? storedTheme;

  const systemTheme = React.useSyncExternalStore(
    subscribeToSystemTheme,
    getSystemThemeSnapshot,
    getServerSystemTheme
  );
  const resolvedTheme: ResolvedTheme = theme === "system" ? systemTheme : theme;

  // The only actual side effect left: keep the DOM's class/color-scheme in
  // sync with the resolved theme. resolvedTheme itself is now fully derived,
  // not set from inside an effect.
  React.useEffect(() => {
    applyThemeClass(resolvedTheme);
  }, [resolvedTheme]);

  const setTheme = React.useCallback((next: Theme) => {
    setThemeOverride(next);
    localStorage.setItem(THEME_STORAGE_KEY, next);
  }, []);

  const value = React.useMemo(
    () => ({ theme, resolvedTheme, setTheme }),
    [theme, resolvedTheme, setTheme]
  );

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme() {
  const ctx = React.useContext(ThemeContext);
  if (!ctx) throw new Error("useTheme must be used within ThemeProvider");
  return ctx;
}
