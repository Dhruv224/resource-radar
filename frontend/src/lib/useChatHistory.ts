"use client";

import { useCallback, useSyncExternalStore } from "react";
import type { ChatTurn } from "./types";

// localStorage-backed store; useSyncExternalStore keeps SSR output ([]) and
// the first client render identical, then swaps in the saved history.
const EMPTY: ChatTurn[] = [];
const listeners = new Set<() => void>();
const cache = new Map<string, { raw: string | null; value: ChatTurn[] }>();

function read(key: string): ChatTurn[] {
  const raw = localStorage.getItem(key);
  const hit = cache.get(key);
  if (hit && hit.raw === raw) return hit.value; // stable reference between reads
  let value = EMPTY;
  try {
    if (raw) value = JSON.parse(raw) as ChatTurn[];
  } catch {}
  cache.set(key, { raw, value });
  return value;
}

function subscribe(cb: () => void) {
  listeners.add(cb);
  window.addEventListener("storage", cb);
  return () => {
    listeners.delete(cb);
    window.removeEventListener("storage", cb);
  };
}

export function useChatHistory(storageKey: string) {
  const turns = useSyncExternalStore(
    subscribe,
    () => read(storageKey),
    () => EMPTY,
  );

  // Reads the latest stored value, so it is safe to call after an `await`.
  const append = useCallback(
    (turn: ChatTurn) => {
      const next = [...read(storageKey), turn].slice(-50);
      try {
        localStorage.setItem(storageKey, JSON.stringify(next));
      } catch {}
      listeners.forEach((l) => l());
    },
    [storageKey],
  );

  const clear = useCallback(() => {
    localStorage.removeItem(storageKey);
    listeners.forEach((l) => l());
  }, [storageKey]);

  return { turns, append, clear };
}
