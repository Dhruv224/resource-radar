"use client";

import { useState } from "react";
import { ChatPanel } from "@/components/ChatPanel";
import { EmployeeDrawer } from "@/components/EmployeeDrawer";
import { AllocationBar, Card, ErrorBox, inputClass, SkillChips, Spinner } from "@/components/ui";
import { api } from "@/lib/api";
import { useAsync, useDebounced } from "@/lib/useAsync";

export default function EmployeesPage() {
  const [role, setRole] = useState("");
  const [seniority, setSeniority] = useState("");
  const [skill, setSkill] = useState("");
  const [minAvail, setMinAvail] = useState("");
  const [selected, setSelected] = useState<string | null>(null);

  const filters = useDebounced({ role, seniority, skill, minAvail });
  const { data, error, loading } = useAsync(
    () =>
      api.listEmployees({
        role: filters.role.trim(),
        seniority: filters.seniority || undefined,
        skill: filters.skill
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        min_availability: filters.minAvail ? Number(filters.minAvail) : undefined,
      }),
    JSON.stringify(filters),
  );

  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold text-slate-900">Employees</h1>

      <div className="grid gap-6 lg:grid-cols-[1fr_22rem]">
        <Card>
          <div className="mb-4 flex flex-wrap gap-2">
            <input
              value={role}
              onChange={(e) => setRole(e.target.value)}
              placeholder="Role (e.g. Frontend, QA)"
              aria-label="Filter by role"
              className={`${inputClass} min-w-48 flex-1`}
            />
            <select
              value={seniority}
              onChange={(e) => setSeniority(e.target.value)}
              aria-label="Filter by seniority"
              className={inputClass}
            >
              <option value="">Any seniority</option>
              <option value="junior">Junior</option>
              <option value="mid">Mid</option>
              <option value="senior">Senior</option>
              <option value="lead">Lead</option>
            </select>
            <input
              value={skill}
              onChange={(e) => setSkill(e.target.value)}
              placeholder="Skills, comma-separated"
              aria-label="Filter by skills"
              className={`${inputClass} w-48`}
            />
            <select
              value={minAvail}
              onChange={(e) => setMinAvail(e.target.value)}
              aria-label="Minimum availability"
              className={inputClass}
            >
              <option value="">Any availability</option>
              <option value="25">≥ 25% free</option>
              <option value="50">≥ 50% free</option>
              <option value="75">≥ 75% free</option>
              <option value="100">Fully free</option>
            </select>
          </div>

          {error && <ErrorBox message={error} />}
          {loading && <Spinner />}
          {data && data.length === 0 && <p className="py-6 text-sm text-slate-500">No employees match.</p>}
          {data && data.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="text-xs uppercase tracking-wide text-slate-500">
                  <tr>
                    <th className="pb-2 font-medium">Name</th>
                    <th className="pb-2 font-medium">Role</th>
                    <th className="pb-2 font-medium">Skills</th>
                    <th className="pb-2 font-medium">Allocation</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {data.map((e) => (
                    <tr key={e._id} className="hover:bg-slate-50">
                      <td className="py-3 pr-3">
                        <button
                          onClick={() => setSelected(e._id)}
                          className="font-medium text-indigo-700 dark:text-indigo-300 hover:underline"
                        >
                          {e.name}
                        </button>
                      </td>
                      <td className="py-3 pr-3 text-slate-700">
                        {e.seniority} {e.role}
                      </td>
                      <td className="py-3 pr-3">
                        <SkillChips skills={e.skills.slice(0, 4)} />
                      </td>
                      <td className="py-3">
                        <AllocationBar value={e.allocation} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        <ChatPanel
          storageKey="rr:chat:employees"
          title="Ask about employees"
          placeholder="e.g. Who knows Python and is free?"
          suggestions={["Who has React skills and is at least 50% free?", "List all senior engineers"]}
        />
      </div>

      {selected && <EmployeeDrawer id={selected} onClose={() => setSelected(null)} />}
    </div>
  );
}
