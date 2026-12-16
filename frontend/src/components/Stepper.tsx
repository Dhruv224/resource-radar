export type RunMode = "create" | "revise";

interface Step {
  key: string;
  label: string;
  /** Graph nodes (backend/app/graph/project/graph.py) that belong to this step. */
  nodes: string[];
}

const STEPS: Record<RunMode, Step[]> = {
  create: [
    { key: "extract", label: "Extracting project details", nodes: ["extractor", "tools"] },
    { key: "roles", label: "Breaking the project into roles", nodes: ["role_breakdown"] },
    { key: "search", label: "Searching for candidates", nodes: ["find_candidates"] },
    { key: "team", label: "Building the team", nodes: ["team_builder"] },
  ],
  revise: [
    { key: "revise", label: "Applying your feedback", nodes: ["revise_plan"] },
    { key: "search", label: "Searching for candidates", nodes: ["find_candidates"] },
    { key: "team", label: "Rebuilding the team", nodes: ["team_builder"] },
  ],
};

/**
 * Events arrive when a node *finishes*, so the active step is the one after
 * the last finished node. "tools" is the extractor's tool loop: it means the
 * extractor is about to run again, so the extract step stays active.
 */
function activeIndex(mode: RunMode, finished: string[]): number {
  const steps = STEPS[mode];
  const last = finished[finished.length - 1];
  if (!last) return 0;
  if (last === "tools") return 0;
  const idx = steps.findIndex((s) => s.nodes.includes(last));
  return idx === -1 ? 0 : idx + 1;
}

export function Stepper({ mode, finished }: { mode: RunMode; finished: string[] }) {
  const steps = STEPS[mode];
  const active = activeIndex(mode, finished);

  return (
    <ol className="space-y-3" aria-label="Progress" aria-live="polite">
      {steps.map((step, i) => {
        const state = i < active ? "done" : i === active ? "active" : "pending";
        return (
          <li key={step.key} className="flex items-center gap-3 text-sm" aria-current={state === "active" ? "step" : undefined}>
            <span
              className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-semibold ${
                state === "done"
                  ? "bg-emerald-500 text-white"
                  : state === "active"
                    ? "border-2 border-indigo-500"
                    : "border-2 border-slate-300"
              }`}
            >
              {state === "done" ? (
                "✓"
              ) : state === "active" ? (
                <span className="h-3 w-3 animate-spin rounded-full border-2 border-slate-300 border-t-indigo-600" />
              ) : null}
            </span>
            <span
              className={
                state === "active"
                  ? "font-medium text-slate-900"
                  : state === "done"
                    ? "text-slate-600"
                    : "text-slate-400"
              }
            >
              {step.label}
              {state === "active" && "…"}
            </span>
          </li>
        );
      })}
    </ol>
  );
}
