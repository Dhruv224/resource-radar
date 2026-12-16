import type {
  ChatTurn,
  Employee,
  EmployeeDetail,
  Project,
  ProjectDetail,
  ProjectPlanResponse,
} from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
  }
}

type Params = Record<string, string | number | string[] | undefined | null>;

function toQuery(params?: Params): string {
  const qs = new URLSearchParams();
  for (const [key, value] of Object.entries(params ?? {})) {
    if (value === undefined || value === null || value === "") continue;
    for (const v of Array.isArray(value) ? value : [value]) qs.append(key, String(v));
  }
  const s = qs.toString();
  return s ? `?${s}` : "";
}

async function request<T>(path: string, init?: RequestInit, params?: Params): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE_URL}${path}${toQuery(params)}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError("Cannot reach the server. Is the backend running?", 0);
  }
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      // App errors use {message}; FastAPI validation errors use {detail}.
      if (typeof body.message === "string") message = body.message;
      else if (typeof body.detail === "string") message = body.detail;
    } catch {}
    throw new ApiError(message, res.status);
  }
  return res.json() as Promise<T>;
}

const post = <T>(path: string, body?: unknown) =>
  request<T>(path, { method: "POST", body: body === undefined ? undefined : JSON.stringify(body) });

/**
 * POSTs to a server-sent-events endpoint (EventSource can't POST) and calls
 * `onNode` for each finished graph node. Resolves with the final plan.
 */
async function streamPlan(
  path: string,
  body: unknown,
  onNode: (node: string) => void,
  signal?: AbortSignal,
): Promise<ProjectPlanResponse> {
  let res: Response;
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal,
    });
  } catch (e) {
    if (e instanceof DOMException && e.name === "AbortError") throw e;
    throw new ApiError("Cannot reach the server. Is the backend running?", 0);
  }
  if (!res.ok || !res.body) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (typeof err.message === "string") message = err.message;
      else if (typeof err.detail === "string") message = err.detail;
    } catch {}
    throw new ApiError(message, res.status);
  }

  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  let plan: ProjectPlanResponse | null = null;

  const handle = (chunk: string) => {
    const line = chunk.split("\n").find((l) => l.startsWith("data: "));
    if (!line) return;
    const event = JSON.parse(line.slice(6)) as
      | { type: "step"; node: string }
      | { type: "result"; plan: ProjectPlanResponse }
      | { type: "error"; message: string };
    if (event.type === "step") onNode(event.node);
    else if (event.type === "result") plan = event.plan;
    else throw new ApiError(event.message, 500);
  };

  for (;;) {
    const { value, done } = await reader.read();
    if (value) {
      buffer += value;
      const parts = buffer.split("\n\n");
      buffer = parts.pop() ?? "";
      parts.forEach(handle);
    }
    if (done) break;
  }
  if (buffer.trim()) handle(buffer);
  if (!plan) throw new ApiError("The server closed the connection before finishing.", 0);
  return plan;
}

export const api = {
  listProjects: (p: { keyword?: string; client?: string; status?: string }) =>
    request<Project[]>("/projects", undefined, p),
  getProject: (id: string) => request<ProjectDetail>(`/projects/${id}`),

  listEmployees: (p: { role?: string; seniority?: string; skill?: string[]; min_availability?: number }) =>
    request<Employee[]>("/employees", undefined, p),
  getEmployee: (id: string) => request<EmployeeDetail>(`/employees/${id}`),

  ask: (question: string, history: ChatTurn[]) =>
    post<{ answer: string }>("/query", { question, history }),

  createProject: (description: string) => post<ProjectPlanResponse>("/projects/create", { description }),
  sendFeedback: (threadId: string, feedback: string) =>
    post<ProjectPlanResponse>(`/projects/${threadId}/feedback`, { feedback }),
  createProjectStream: (description: string, onNode: (node: string) => void, signal?: AbortSignal) =>
    streamPlan("/projects/create/stream", { description }, onNode, signal),
  sendFeedbackStream: (threadId: string, feedback: string, onNode: (node: string) => void, signal?: AbortSignal) =>
    streamPlan(`/projects/${threadId}/feedback/stream`, { feedback }, onNode, signal),
  approveProject: (threadId: string) => post<ProjectPlanResponse>(`/projects/${threadId}/approve`),
};
