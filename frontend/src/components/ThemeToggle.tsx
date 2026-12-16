"use client";

import { useSyncExternalStore } from "react";

type Theme = "light" | "dark";
const KEY = "rr:theme";
const listeners = new Set<() => void>();

// The <html> class is the source of truth; the inline script in layout.tsx sets it before paint.
const read = (): Theme => (document.documentElement.classList.contains("dark") ? "dark" : "light");

function subscribe(cb: () => void) {
  listeners.add(cb);
  return () => void listeners.delete(cb);
}

function apply(theme: Theme) {
  document.documentElement.classList.toggle("dark", theme === "dark");
  try {
    localStorage.setItem(KEY, theme);
  } catch {}
  listeners.forEach((l) => l());
}

export function ThemeToggle() {
  // Server and first client render report "light"; the real value is swapped in after hydration.
  const theme = useSyncExternalStore(subscribe, read, () => "light" as Theme);
  const next: Theme = theme === "dark" ? "light" : "dark";

  return (
    <button
      onClick={() => apply(next)}
      aria-label={`Switch to ${next} theme`}
      title={`Switch to ${next} theme`}
      className="ml-auto rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm text-slate-600 transition hover:bg-slate-50"
    >
      <span aria-hidden>{theme === "dark" ? "☀️" : "🌙"}</span>
    </button>
  );
}
