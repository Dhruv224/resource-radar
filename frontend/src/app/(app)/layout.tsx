import { Suspense } from "react";
import { NavTabs } from "@/components/NavTabs";

export default function AppLayout({ children }: LayoutProps<"/">) {
  return (
    <>
      {/* usePathname() is runtime data, so the nav streams in behind a fallback. */}
      <Suspense fallback={<div className="h-[3.25rem] border-b border-slate-200 bg-surface" />}>
        <NavTabs />
      </Suspense>
      <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-8">{children}</main>
    </>
  );
}
