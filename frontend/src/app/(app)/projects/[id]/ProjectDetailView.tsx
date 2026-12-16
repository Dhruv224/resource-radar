"use client";

import Link from "next/link";
import { AllocationBar, Card, ErrorBox, Spinner, StatusBadge } from "@/components/ui";
import { api } from "@/lib/api";
import { useAsync } from "@/lib/useAsync";

export function ProjectDetailView({ id }: { id: string }) {
  const { data, error, loading } = useAsync(() => api.getProject(id), id);

  return (
    <div className="space-y-6">
      <Link href="/projects" className="text-sm text-slate-500 hover:text-slate-800">
        ← All projects
      </Link>
      {loading && <Spinner />}
      {error && <ErrorBox message={error} />}
      {data && (
        <>
          <div className="flex items-center gap-3">
            <h1 className="text-xl font-semibold text-slate-900">{data.project.name}</h1>
            <StatusBadge status={data.project.status} />
          </div>
          <Card title="Overview">
            <dl className="grid gap-4 text-sm sm:grid-cols-2">
              <div>
                <dt className="text-slate-500">Client</dt>
                <dd className="font-medium text-slate-900">{data.project.client}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Start date</dt>
                <dd className="font-medium text-slate-900">{data.project.start_date ?? "—"}</dd>
              </div>
              <div className="sm:col-span-2">
                <dt className="text-slate-500">Requirement</dt>
                <dd className="whitespace-pre-wrap text-slate-900">{data.project.requirement}</dd>
              </div>
            </dl>
          </Card>
          <Card title={`Team (${data.team.length})`}>
            {data.team.length === 0 ? (
              <p className="text-sm text-slate-500">No one is assigned yet.</p>
            ) : (
              <ul className="divide-y divide-slate-100">
                {data.team.map((m) => (
                  <li key={m.assignment_id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                    <div>
                      <p className="font-medium text-slate-900">{m.employee_name}</p>
                      <p className="text-sm text-slate-500">
                        {m.project_role} · {m.employee_seniority} {m.employee_role}
                      </p>
                      {m.reason && <p className="mt-1 text-xs text-slate-500">{m.reason}</p>}
                    </div>
                    <AllocationBar value={m.allocation} />
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </>
      )}
    </div>
  );
}
