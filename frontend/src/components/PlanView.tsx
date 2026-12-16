import type { ProjectPlanResponse, SuggestedAssignment } from "@/lib/types";
import { AllocationBar, Card, SkillChips } from "./ui";

export function PlanView({ plan }: { plan: ProjectPlanResponse }) {
  const { extracted_project: project, resource_plan: rp } = plan;
  const byRole = new Map<string, SuggestedAssignment[]>();
  for (const s of rp.suggestions) byRole.set(s.role_id, [...(byRole.get(s.role_id) ?? []), s]);

  return (
    <div className="space-y-6">
      <Card title="Project details">
        <dl className="grid gap-4 text-sm sm:grid-cols-3">
          <div>
            <dt className="text-slate-500">Name</dt>
            <dd className="font-medium text-slate-900">{project.name}</dd>
          </div>
          <div>
            <dt className="text-slate-500">Client</dt>
            <dd className="font-medium text-slate-900">{project.client}</dd>
          </div>
          <div>
            <dt className="text-slate-500">Start date</dt>
            <dd className="font-medium text-slate-900">{project.start_date ?? "—"}</dd>
          </div>
          <div className="sm:col-span-3">
            <dt className="text-slate-500">Requirement</dt>
            <dd className="whitespace-pre-wrap text-slate-900">{project.requirement}</dd>
          </div>
        </dl>
      </Card>

      <div className="space-y-4">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">
          Roles ({rp.roles.length})
        </h2>
        {rp.roles.map((role) => {
          const people = byRole.get(role.id) ?? [];
          return (
            <Card key={role.id}>
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <h3 className="font-semibold text-slate-900">
                    {role.title}
                    <span className="ml-2 text-sm font-normal text-slate-500">
                      ×{role.count}
                      {role.seniority ? ` · ${role.seniority}` : ""}
                      {role.availability ? ` · ${role.availability}% allocation` : ""}
                    </span>
                  </h3>
                  <div className="mt-2">
                    <SkillChips skills={role.skills} />
                  </div>
                </div>
                <span
                  className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                    people.length >= role.count ? "bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300" : "bg-amber-50 dark:bg-amber-950 text-amber-700 dark:text-amber-300"
                  }`}
                >
                  {people.length}/{role.count} filled
                </span>
              </div>
              {people.length > 0 && (
                <ul className="mt-4 divide-y divide-slate-100 border-t border-slate-100">
                  {people.map((p) => (
                    <li key={p.employee_id} className="flex flex-wrap items-center justify-between gap-3 py-3">
                      <div className="max-w-xl">
                        <p className="font-medium text-slate-900">{p.name}</p>
                        <p className="text-xs text-slate-500">{p.reason}</p>
                      </div>
                      <AllocationBar value={p.allocation} />
                    </li>
                  ))}
                </ul>
              )}
            </Card>
          );
        })}
      </div>

      {rp.unfulfilled.length > 0 && (
        <Card title="Could not fill">
          <ul className="list-disc space-y-1 pl-5 text-sm text-amber-800 dark:text-amber-300">
            {rp.unfulfilled.map((u) => (
              <li key={u}>{u}</li>
            ))}
          </ul>
        </Card>
      )}
      {rp.notes && (
        <Card title="Notes">
          <p className="whitespace-pre-wrap text-sm text-slate-700">{rp.notes}</p>
        </Card>
      )}
    </div>
  );
}
