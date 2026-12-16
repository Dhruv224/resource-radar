"use client";

import Link from "next/link";
import { useState } from "react";
import { PlanView } from "@/components/PlanView";
import { Stepper } from "@/components/Stepper";
import { Card, ErrorBox, inputClass, primaryButton, secondaryButton } from "@/components/ui";
import { api } from "@/lib/api";
import type { ProjectPlanResponse } from "@/lib/types";

type Busy = "create" | "feedback" | "approve" | null;

export default function NewProjectPage() {
  const [description, setDescription] = useState("");
  const [feedback, setFeedback] = useState("");
  const [plan, setPlan] = useState<ProjectPlanResponse | null>(null);
  const [busy, setBusy] = useState<Busy>(null);
  const [error, setError] = useState<string | null>(null);
  const [finished, setFinished] = useState<string[]>([]);

  // `call` receives a node callback so streaming runs can report progress.
  async function run(
    kind: Exclude<Busy, null>,
    call: (onNode: (node: string) => void) => Promise<ProjectPlanResponse>,
  ) {
    setBusy(kind);
    setError(null);
    setFinished([]);
    try {
      setPlan(await call((node) => setFinished((f) => [...f, node])));
      setFeedback("");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setBusy(null);
    }
  }

  const approved = plan?.status === "approved";

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <Link href="/projects" className="text-sm text-slate-500 hover:text-slate-800">
        ← All projects
      </Link>
      <h1 className="text-xl font-semibold text-slate-900">Create project</h1>

      {!plan && (
        <Card title="Describe the project">
          <form
            className="space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              void run("create", (onNode) => api.createProjectStream(description.trim(), onNode));
            }}
          >
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={6}
              placeholder="e.g. Acme wants a customer portal with React and Node, starting next month. Needs 2 backend engineers and 1 designer."
              aria-label="Project description"
              className={`${inputClass} w-full`}
              disabled={busy === "create"}
            />
            <div className="flex items-center gap-3">
              <button type="submit" disabled={!description.trim() || busy === "create"} className={primaryButton}>
                {busy === "create" ? "Building plan…" : "Build resource plan"}
              </button>
            </div>
          </form>
        </Card>
      )}

      {busy === "create" && (
        <Card title="Working on it">
          <Stepper mode="create" finished={finished} />
        </Card>
      )}

      {error && <ErrorBox message={error} />}
      {error && plan && (
        <button
          onClick={() => {
            setPlan(null);
            setError(null);
            setFeedback("");
          }}
          className={secondaryButton}
        >
          Start over
        </button>
      )}

      {plan && (
        <>
          {approved && (
            <div role="status" className="rounded-lg border border-emerald-200 dark:border-emerald-800 bg-emerald-50 dark:bg-emerald-950 px-4 py-3 text-sm text-emerald-800 dark:text-emerald-300">
              Plan approved.{" "}
              <Link href="/projects" className="font-medium underline">
                Back to projects
              </Link>
            </div>
          )}

          {busy === "feedback" && (
            <Card title="Revising the plan">
              <Stepper mode="revise" finished={finished} />
            </Card>
          )}

          <PlanView plan={plan} />

          {!approved && (
            <Card title={plan.status === "needs_clarification" ? "The agent needs more information" : "Review"}>
              {plan.clarification_question && (
                <p className="mb-3 rounded-lg bg-amber-50 dark:bg-amber-950 px-3 py-2 text-sm text-amber-900 dark:text-amber-300">
                  {plan.clarification_question}
                </p>
              )}
              <form
                className="space-y-3"
                onSubmit={(e) => {
                  e.preventDefault();
                  void run("feedback", (onNode) => api.sendFeedbackStream(plan.thread_id, feedback.trim(), onNode));
                }}
              >
                <textarea
                  value={feedback}
                  onChange={(e) => setFeedback(e.target.value)}
                  rows={3}
                  placeholder="e.g. Add a QA engineer, and don't assign Priya."
                  aria-label="Feedback on the plan"
                  className={`${inputClass} w-full`}
                  disabled={busy !== null}
                />
                <div className="flex flex-wrap gap-3">
                  <button type="submit" disabled={!feedback.trim() || busy !== null} className={secondaryButton}>
                    {busy === "feedback" ? "Revising…" : "Revise plan"}
                  </button>
                  <button
                    type="button"
                    disabled={busy !== null || plan.status === "needs_clarification"}
                    onClick={() => void run("approve", () => api.approveProject(plan.thread_id))}
                    className={primaryButton}
                    title={plan.status === "needs_clarification" ? "Answer the question first" : undefined}
                  >
                    {busy === "approve" ? "Approving…" : "Approve plan"}
                  </button>
                </div>
              </form>
            </Card>
          )}
        </>
      )}
    </div>
  );
}
