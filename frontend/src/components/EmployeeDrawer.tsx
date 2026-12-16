"use client";

import Link from "next/link";
import { useEffect } from "react";
import { api } from "@/lib/api";
import { useAsync } from "@/lib/useAsync";
import { AllocationBar, ErrorBox, SkillChips, Spinner, StatusBadge } from "./ui";

export function EmployeeDrawer({ id, onClose }: { id: string; onClose: () => void }) {
  const { data, error, loading } = useAsync(() => api.getEmployee(id), id);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  return (
    <div className="fixed inset-0 z-20 flex justify-end">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} aria-hidden />
      <aside
        role="dialog"
        aria-modal="true"
        aria-label="Employee details"
        className="relative h-full w-full max-w-md overflow-y-auto bg-surface p-6 shadow-xl"
      >
        <button onClick={onClose} className="absolute right-4 top-4 text-slate-400 hover:text-slate-700" aria-label="Close">
          ✕
        </button>
        {loading && <Spinner />}
        {error && <ErrorBox message={error} />}
        {data && (
          <div className="space-y-6">
            <div>
              <h2 className="text-lg font-semibold text-slate-900">{data.employee.name}</h2>
              <p className="text-sm text-slate-500">
                {data.employee.seniority} {data.employee.role}
              </p>
            </div>
            <dl className="space-y-3 text-sm">
              <div>
                <dt className="mb-1 text-slate-500">Allocation</dt>
                <dd>
                  <AllocationBar value={data.employee.allocation} />
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Available from</dt>
                <dd className="text-slate-900">{data.employee.available_from ?? "Now"}</dd>
              </div>
              <div>
                <dt className="mb-1 text-slate-500">Skills</dt>
                <dd>{data.employee.skills.length ? <SkillChips skills={data.employee.skills} /> : "—"}</dd>
              </div>
            </dl>
            <div>
              <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">
                Current projects ({data.projects.length})
              </h3>
              {data.projects.length === 0 ? (
                <p className="text-sm text-slate-500">Not assigned to any project.</p>
              ) : (
                <ul className="divide-y divide-slate-100">
                  {data.projects.map((p) => (
                    <li key={p.assignment_id} className="flex items-center justify-between gap-3 py-3">
                      <div>
                        <Link href={`/projects/${p.project_id}`} className="font-medium text-indigo-700 dark:text-indigo-300 hover:underline">
                          {p.project_name}
                        </Link>
                        <p className="text-xs text-slate-500">
                          {p.project_client} · {p.project_role}
                        </p>
                      </div>
                      <div className="flex flex-col items-end gap-1">
                        <AllocationBar value={p.allocation} />
                        <StatusBadge status={p.project_status} />
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        )}
      </aside>
    </div>
  );
}
