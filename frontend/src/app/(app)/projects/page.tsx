"use client";

import Link from "next/link";
import { useState } from "react";
import { ChatPanel } from "@/components/ChatPanel";
import { Card, ErrorBox, inputClass, primaryButton, Spinner, StatusBadge } from "@/components/ui";
import { api } from "@/lib/api";
import { useAsync, useDebounced } from "@/lib/useAsync";

export default function ProjectsPage() {
  const [keyword, setKeyword] = useState("");
  const [client, setClient] = useState("");
  const [status, setStatus] = useState("");
  const filters = useDebounced({ keyword, client, status });
  const { data, error, loading } = useAsync(() => api.listProjects(filters), JSON.stringify(filters));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold text-slate-900">Projects</h1>
        <Link href="/projects/new" className={primaryButton}>
          + Create project
        </Link>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_22rem]">
        <Card>
          <div className="mb-4 flex flex-wrap gap-2">
            <input
              value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              placeholder="Search name or requirement"
              aria-label="Search projects"
              className={`${inputClass} min-w-48 flex-1`}
            />
            <input
              value={client}
              onChange={(e) => setClient(e.target.value)}
              placeholder="Client"
              aria-label="Filter by client"
              className={`${inputClass} w-36`}
            />
            <select
              value={status}
              onChange={(e) => setStatus(e.target.value)}
              aria-label="Filter by status"
              className={inputClass}
            >
              <option value="">Any status</option>
              <option value="active">Active</option>
              <option value="completed">Completed</option>
            </select>
          </div>

          {error && <ErrorBox message={error} />}
          {loading && <Spinner />}
          {data && data.length === 0 && <p className="py-6 text-sm text-slate-500">No projects match.</p>}
          {data && data.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="text-xs uppercase tracking-wide text-slate-500">
                  <tr>
                    <th className="pb-2 font-medium">Project</th>
                    <th className="pb-2 font-medium">Client</th>
                    <th className="pb-2 font-medium">Start</th>
                    <th className="pb-2 font-medium">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.map((p) => (
                    <tr key={p._id} className="hover:bg-slate-50">
                      <td className="py-3 pr-3">
                        <Link href={`/projects/${p._id}`} className="font-medium text-indigo-700 dark:text-indigo-300 hover:underline">
                          {p.name}
                        </Link>
                      </td>
                      <td className="py-3 pr-3 text-slate-700">{p.client}</td>
                      <td className="py-3 pr-3 text-slate-500">{p.start_date ?? "—"}</td>
                      <td className="py-3">
                        <StatusBadge status={p.status} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        <ChatPanel
          storageKey="rr:chat:projects"
          title="Ask about projects"
          placeholder="e.g. Which projects start next month?"
          suggestions={["Which projects are currently active?", "Who is working on each active project?"]}
        />
      </div>
    </div>
  );
}
