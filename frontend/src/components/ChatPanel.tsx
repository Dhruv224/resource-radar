"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import { useChatHistory } from "@/lib/useChatHistory";
import { inputClass, primaryButton } from "./ui";

interface Props {
  /** localStorage key, e.g. "rr:chat:projects" */
  storageKey: string;
  title: string;
  placeholder: string;
  suggestions?: string[];
}

export function ChatPanel({ storageKey, title, placeholder, suggestions = [] }: Props) {
  const { turns, append, clear } = useChatHistory(storageKey);
  const [input, setInput] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "nearest" });
  }, [turns.length, pending]);

  async function send(question: string) {
    const q = question.trim();
    if (!q || pending) return;
    const history = turns; // context sent to the stateless backend
    setInput("");
    setError(null);
    setPending(true);
    append({ role: "user", content: q });
    try {
      const { answer } = await api.ask(q, history);
      append({ role: "assistant", content: answer });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setPending(false);
    }
  }

  return (
    <section className="flex h-[32rem] flex-col rounded-xl border border-slate-200 bg-surface shadow-sm" aria-label={title}>
      <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3">
        <h2 className="text-sm font-semibold text-slate-800">{title}</h2>
        {turns.length > 0 && (
          <button onClick={clear} className="text-xs text-slate-500 hover:text-slate-800">
            Clear
          </button>
        )}
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto px-4 py-3" aria-live="polite">
        {turns.length === 0 && (
          <div className="space-y-2 text-sm text-slate-500">
            <p>Ask a question in plain English.</p>
            {suggestions.map((s) => (
              <button
                key={s}
                onClick={() => send(s)}
                className="block w-full rounded-lg border border-dashed border-slate-300 px-3 py-2 text-left text-slate-600 hover:border-indigo-400 hover:text-indigo-700 dark:hover:text-indigo-300"
              >
                {s}
              </button>
            ))}
          </div>
        )}
        {turns.map((t, i) => (
          <div key={i} className={t.role === "user" ? "flex justify-end" : "flex justify-start"}>
            <div
              className={`max-w-[90%] whitespace-pre-wrap rounded-2xl px-3 py-2 text-sm ${
                t.role === "user" ? "bg-indigo-600 text-white" : "bg-slate-100 text-slate-800"
              }`}
            >
              {t.content}
            </div>
          </div>
        ))}
        {pending && <div className="text-sm text-slate-400">Thinking…</div>}
        {error && <div className="text-sm text-red-600">{error}</div>}
        <div ref={endRef} />
      </div>

      <form
        className="flex gap-2 border-t border-slate-200 p-3"
        onSubmit={(e) => {
          e.preventDefault();
          void send(input);
        }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={placeholder}
          aria-label={placeholder}
          className={`${inputClass} flex-1`}
        />
        <button type="submit" disabled={pending || !input.trim()} className={primaryButton}>
          Ask
        </button>
      </form>
      <p className="px-4 pb-2 text-[11px] text-slate-400">History is kept in this browser only.</p>
    </section>
  );
}
