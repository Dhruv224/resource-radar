import { Suspense } from "react";
import { ChatSidebar } from "@/components/ChatSidebar";
import { NavTabs } from "@/components/NavTabs";

export default function AppLayout({ children }: LayoutProps<"/">) {
  return (
    <div className="flex h-dvh flex-col overflow-hidden">
      {/* usePathname() is runtime data, so these stream in behind fallbacks. */}
      <Suspense fallback={<div className="h-[3.25rem] shrink-0 border-b border-slate-200 bg-surface" />}>
        <NavTabs />
      </Suspense>
      <div className="flex min-h-0 flex-1">
        {/* The page scrolls here; the chat sidebar beside it stays put and keeps its state across routes. */}
        <main className="min-w-0 flex-1 overflow-y-auto">
          <div className="mx-auto w-full max-w-5xl px-6 py-8">{children}</div>
        </main>
        <Suspense fallback={<div className="hidden w-96 shrink-0 border-l border-slate-200 bg-surface lg:block" />}>
          <ChatSidebar />
        </Suspense>
      </div>
    </div>
  );
}
