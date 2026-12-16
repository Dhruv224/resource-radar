export interface Project {
  _id: string;
  client: string;
  name: string;
  requirement: string;
  start_date: string | null;
  status: string;
}

export interface Employee {
  _id: string;
  name: string;
  role: string;
  seniority: string;
  skills: string[];
  allocation: number;
  available_from: string | null;
}

export interface TeamMember {
  assignment_id: string;
  employee_id: string;
  employee_name: string;
  employee_role: string;
  employee_seniority: string;
  project_role: string;
  allocation: number;
  reason: string | null;
}

export interface EmployeeProject {
  assignment_id: string;
  project_id: string;
  project_name: string;
  project_client: string;
  project_status: string;
  project_role: string;
  allocation: number;
  reason: string | null;
}

export interface ProjectDetail {
  project: Project;
  team: TeamMember[];
}

export interface EmployeeDetail {
  employee: Employee;
  projects: EmployeeProject[];
}

export interface ChatTurn {
  role: "user" | "assistant";
  content: string;
}

// ---- Project creation plan (mirrors backend/app/schemas/llm_output.py) ----

export interface ExtractedProject {
  client: string;
  name: string;
  requirement: string;
  start_date: string | null;
  status: string;
}

export interface RoleRequirement {
  id: string;
  title: string;
  skills: string[];
  seniority: string | null;
  count: number;
  availability: number | null;
}

export interface SuggestedAssignment {
  employee_id: string;
  name: string;
  role: string;
  allocation: number;
  reason: string;
  role_id: string;
}

export interface ResourcePlan {
  roles: RoleRequirement[];
  suggestions: SuggestedAssignment[];
  unfulfilled: string[];
  notes: string | null;
}

export type PlanStatus = "awaiting_review" | "needs_clarification" | "approved";

export interface ProjectPlanResponse {
  thread_id: string;
  extracted_project: ExtractedProject;
  resource_plan: ResourcePlan;
  status: PlanStatus;
  clarification_question: string | null;
}
