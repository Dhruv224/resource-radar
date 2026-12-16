"use client";

import { usePathname } from "next/navigation";
import { useState } from "react";
import { ChatPanel } from "./ChatPanel";

// One conversation for the whole app; only the hints change with the page.
const HINTS: { match: (path: string) => boolean; title: string; placeholder: string; suggestions: string[] }[] = [
  {
    match: (p) => p.startsWith("/employees"),
    title: "Ask about employees",
    placeholder: "e.g. Who knows Python and is free?",
    suggestions: ["Who has React skills and is at least 50% free?", "List all senior engineers", "Who is fully booked?"],
  },
  {
    match: (p) => p.startsWith("/projects/new"),
    title: "Ask Resource Radar",
    placeholder: "e.g. Who is free to start next month?",
    suggestions: ["Who is currently free?", "Which QA engineers have capacity?"],
  },
  {
    match: () => true,
    title: "Ask about projects",
    placeholder: "e.g. Which projects start next month?",
    suggestions: ["Which projects are currently active?", "Who is working on each active project?", "Which projects have no team yet?"],
  },
];

export function ChatSidebar() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false); // only used below the lg breakpoint
  const hint = HINTS.find((h) => h.match(pathname))!;

  return (
    <>
      <button
        onClick={() => setOpen(true)}
        className="fixed bottom-4 right-4 z-10 rounded-full bg-indigo-600 px-4 py-3 text-sm font-medium text-white shadow-lg hover:bg-indigo-500 lg:hidden"
      >
        💬 Ask
      </button>

      <aside
        aria-label="Chat"
        className={`${
          open ? "fixed inset-0 z-30 flex" : "hidden"
        } w-full flex-col border-l border-slate-200 bg-surface lg:static lg:z-auto lg:flex lg:w-96 lg:shrink-0`}
      >
        <button
          onClick={() => setOpen(false)}
          className="border-b border-slate-200 px-4 py-2 text-left text-sm text-slate-500 lg:hidden"
        >
          ← Back
        </button>
        <div className="min-h-0 flex-1">
          <ChatPanel
            storageKey="rr:chat"
            title={hint.title}
            placeholder={hint.placeholder}
            suggestions={hint.suggestions}
          />
        </div>
      </aside>
    </>
  );
}
