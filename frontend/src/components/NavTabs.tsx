"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ThemeToggle } from "./ThemeToggle";

const TABS = [
  { href: "/projects", label: "Projects" },
  { href: "/employees", label: "Employees" },
];

export function NavTabs() {
  const pathname = usePathname();
  return (
    <header className="shrink-0 border-b border-slate-200 bg-surface">
      <div className="mx-auto flex max-w-6xl items-center gap-8 px-6">
        <Link href="/projects" className="py-4 text-base font-semibold text-slate-900">
          Resource Radar
        </Link>
        <nav className="flex gap-1" aria-label="Main">
          {TABS.map((t) => {
            const active = pathname === t.href || pathname.startsWith(`${t.href}/`);
            return (
              <Link
                key={t.href}
                href={t.href}
                aria-current={active ? "page" : undefined}
                className={`border-b-2 px-4 py-4 text-sm font-medium transition ${
                  active
                    ? "border-indigo-600 text-indigo-700 dark:text-indigo-300"
                    : "border-transparent text-slate-500 hover:text-slate-800"
                }`}
              >
                {t.label}
              </Link>
            );
          })}
        </nav>
        <ThemeToggle />
      </div>
    </header>
  );
}
