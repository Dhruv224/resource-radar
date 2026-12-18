# Resource Radar

Resource Radar helps a delivery team answer two questions:

1. **"Who is free, and who knows what?"** Ask in plain English and get an answer from live data.
2. **"Who should we put on this new project?"** Paste a client requirement. The system works out the roles needed, finds the best available people, and shows a team plan. You approve it or ask for changes.

---

## Contents

- [Tech stack](#tech-stack)
- [Architecture at a glance](#architecture-at-a-glance)
- [Data model](#data-model)
- [How the graphs work](#how-the-graphs-work) (LangGraph, explained simply)
  - [1. Query graph](#1-query-graph-ask-a-question)
  - [2. Project graph](#2-project-graph-build-a-team)
  - [3. Candidate-search subgraph](#3-candidate-search-subgraph)
- [API endpoints](#api-endpoints)
- [Folder structure](#folder-structure)
- [Setup and running](#setup-and-running)

---

## Tech stack

| Layer | Technology | What it is used for |
|---|---|---|
| Frontend | **Next.js 16**, **React 19**, **TypeScript**, **Tailwind CSS 4** | Pages for projects, employees, creating a project and reviewing a plan |
| API | **FastAPI** + **Uvicorn** | HTTP endpoints, request validation, streaming (SSE) |
| AI orchestration | **LangGraph** | Defines the agent workflows as graphs (steps, branches, loops, pauses) |
| AI building blocks | **LangChain** | Prompts, tools, structured LLM output |
| LLM | **Google Gemini** (`langchain-google-genai`) | Understanding text, choosing candidates. OpenAI key is also configured |
| Database | **MongoDB** (`pymongo`) | Employees, projects, assignments |
| Validation | **Pydantic v2** | Turns raw Mongo documents into typed objects, validates API input/output |
| Config | **pydantic-settings** | Reads `.env` into a typed `settings` object |

---

## Architecture at a glance

```mermaid
flowchart LR
    U([User]) --> FE["Frontend<br/>Next.js :3000"]
    FE -- "HTTP / SSE" --> API["Backend<br/>FastAPI :8000"]

    subgraph Backend
        API --> R["Routes"]
        R --> G["LangGraph agents<br/>(query + project)"]
        R --> REPO["Repositories"]
        G --> T["Tools"]
        T --> REPO
        G <--> LLM["Gemini LLM"]
    end

    REPO --> DB[("MongoDB<br/>employees · projects · assignments")]
```

**Reading the diagram**

- The **frontend** only talks to the FastAPI backend.
- **Routes** either read data directly through repositories (simple lists) or hand work to a **LangGraph agent** (questions and project planning).
- Agents never touch the database directly. They call **tools**, and the tools call **repositories**.
- **Repositories** are the only code that talks to MongoDB.

---

## Data model

Three MongoDB collections (defined in `backend/app/core/db.py`, models in `backend/app/models/`).

```mermaid
erDiagram
    EMPLOYEE ||--o{ ASSIGNMENT : "works via"
    PROJECT  ||--o{ ASSIGNMENT : "staffed via"

    EMPLOYEE {
        string id PK
        string name
        string role
        string seniority
        list   skills
        int    allocation "0-100, total % booked"
        date   available_from
    }
    PROJECT {
        string id PK
        string client
        string name
        string requirement
        date   start_date
        string status
    }
    ASSIGNMENT {
        string id PK
        string project_id FK
        string employee_id FK
        string project_role
        int    allocation "0-100, % of time on this project"
        string reason
    }
```

- An **assignment** links one employee to one project (unique per pair).
- An employee's `allocation` is the sum of their assignments. `100` means fully booked.
- Indexes are created automatically on start-up for `role`, `skills`, `available_from`, `client`, `status` and the assignment keys.

---

## How the graphs work

### LangGraph in plain English

A normal program runs top to bottom. An **AI agent** needs more: it must decide what to do next, call tools, look at the result, and maybe try again. **LangGraph** models this as a **graph**:

| Concept | Meaning | Analogy |
|---|---|---|
| **State** | A shared data object that every step reads and updates | A clipboard passed around the team |
| **Node** | One step (a Python function, often calling the LLM) | A person doing one job |
| **Edge** | "After this step, go to that step" | An arrow on a flowchart |
| **Conditional edge** | A function picks the next step based on the state | A decision diamond |
| **Tool node** | Runs the tools the LLM asked for | The LLM asking an assistant to look something up |
| **Interrupt** | Pause the graph and wait for a human | "Wait for sign-off" |
| **Checkpointer** | Saves the state so a paused graph can resume later | Save game |

This project has **three** graphs.

---

### 1. Query graph (ask a question)

File: `backend/app/graph/query/graph.py`. Endpoint: `POST /query`.

A classic **tool-calling loop**. The LLM decides whether it needs data. If it does, it calls a tool, reads the result, and thinks again. When it has enough, it answers.

```mermaid
flowchart LR
    S([START]) --> Q["query<br/>LLM decides"]
    Q -- "wants a tool" --> T["tools<br/>run DB lookups"]
    T --> Q
    Q -- "has the answer" --> E([END])
```

Example: *"Who are the free backend engineers?"*

1. `query`: the LLM decides to call `get_available_employees(role="Backend Engineer")`.
2. `tools`: the tool queries MongoDB through a repository and returns the results.
3. `query`: the LLM reads the results and writes a friendly answer.

Tools available (`backend/app/tools/`): employee lookups (by name, role, seniority, skills, availability, free-text search), project lookups (by name, client, status), assignment lookups (team of a project, projects of an employee) and a default start date helper.

---

### 2. Project graph (build a team)

File: `backend/app/graph/project/graph.py`. Endpoints: `POST /projects/create`, `/feedback`, `/approve`.

This is the main feature. You describe a project, the agents propose a team, and **a human reviews it**.

```mermaid
flowchart TD
    S([START]) --> EX["extractor<br/>read the requirement,<br/>pull out client, name, dates"]
    EX -- "needs a lookup" --> TL["tools"]
    TL --> EX
    EX -- "done" --> RB["role_breakdown<br/>split into roles:<br/>title, skills, seniority, count"]

    RB -- "roles to fill" --> FC["find_candidates<br/>one run per role, in parallel"]
    RB -- "nothing to search" --> TB
    FC --> TB["team_builder<br/>assemble plan, re-check<br/>capacity and duplicates (no LLM)"]

    TB --> HR{{"human_review<br/>⏸ PAUSE, wait for a person"}}

    HR -- "approved" --> E([END])
    HR -- "feedback given" --> RV["revise_plan<br/>LLM interprets the feedback"]

    RV -- "unclear" --> HR
    RV -- "needs new search" --> FC
    RV -- "small edit only" --> TB
```

**Step by step**

| # | Node | What it does |
|---|---|---|
| 1 | `extractor` | LLM reads the requirement and extracts structured project details. It can call tools (for example, the default start date). |
| 2 | `role_breakdown` | LLM splits the project into roles, such as "2 × Senior Backend Engineer with Python". |
| 3 | `find_candidates` | For each role, runs the [candidate-search subgraph](#3-candidate-search-subgraph). **All roles run in parallel** (LangGraph `Send`). Picks are validated: not excluded, not already on another role, and they meet the role's requirements. |
| 4 | `team_builder` | Builds the final `ResourcePlan`. Plain code, no LLM. It re-checks every person for capacity and duplicates. |
| 5 | `human_review` | **Pauses** with `interrupt()`. The plan is returned to the user, and the graph waits. |
| 6 | `revise_plan` | If the user gave feedback, the LLM turns it into edits ("swap Alice out", "add a QA"). It only re-searches the roles that changed, and it can ask a clarifying question instead of guessing. |

**How the pause works**

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant G as Project graph
    participant CP as Checkpointer (MemorySaver)

    U->>API: POST /projects/create  {requirement}
    API->>G: run with thread_id
    G->>G: extract → roles → search → build plan
    G->>CP: save state at human_review
    G-->>API: interrupted, here is the plan
    API-->>U: plan + thread_id (status: awaiting review)

    alt User wants changes
        U->>API: POST /projects/{thread_id}/feedback  {"swap the QA"}
        API->>G: resume(thread_id, feedback)
        G->>G: revise_plan → search → rebuild
        G-->>U: updated plan (paused again)
    else User approves
        U->>API: POST /projects/{thread_id}/approve
        API->>G: resume(thread_id, "__approved__")
        G-->>U: final plan (status: approved)
    end
```

- The **`thread_id`** is the key that identifies one planning session. Send it back to continue.
- The state is saved by `MemorySaver`, which is **in memory only**. Restarting the server loses paused sessions.
- `/create/stream` and `/{thread_id}/feedback/stream` do the same thing but stream progress as **Server-Sent Events**, so the UI can show "extracting… searching…" live.

**What lives in the shared state** (`graph/project/state.py`)

| Field | Purpose |
|---|---|
| `messages` | Conversation with the LLM |
| `extracted_project` | Client, name, dates |
| `roles` | `role_id → role requirement` |
| `role_results` | `role_id → people chosen` (parallel searches merge safely through a custom reducer) |
| `roles_to_search` | Which roles the next search round covers |
| `excluded_employee_ids` | People the reviewer said no to |
| `resource_plan` | The plan shown to the human |
| `feedback`, `revision_notes`, `clarification_question` | Review loop bookkeeping |

---

### 3. Candidate-search subgraph

File: `backend/app/graph/project/candidate_search/graph.py`. It is called by `find_candidates` once per role.

Same loop shape as the query graph, but focused on one role: search with tools until enough candidates are found.

```mermaid
flowchart LR
    S([START]) --> SR["search<br/>LLM picks candidates"]
    SR -- "wants data" --> T["tools<br/>search employees"]
    T --> SR
    SR -- "suggestions ready" --> E([END])
```

Its output is a list of suggested assignments, plus a `shortfall_note` if it couldn't find enough people. The parent graph's `find_candidates` then validates every suggestion.

```mermaid
flowchart TB
    PG["Project graph"] -->|"Send × N roles (parallel)"| A["find_candidates · role A"]
    PG --> B["find_candidates · role B"]
    PG --> C["find_candidates · role C"]
    A --> SG1["candidate-search subgraph"]
    B --> SG2["candidate-search subgraph"]
    C --> SG3["candidate-search subgraph"]
    SG1 --> M["merge into role_results"]
    SG2 --> M
    SG3 --> M
    M --> TB["team_builder"]
```

---

## API endpoints

Interactive docs are at **http://localhost:8000/docs** once the backend runs.

| Method | Path | Description |
|---|---|---|
| GET | `/health` | App and database health |
| POST | `/query` | Ask the query agent a question |
| GET | `/employees` | List/filter employees |
| GET | `/employees/{id}` | One employee and their current projects |
| GET | `/projects` | List/filter projects (`client`, `status`, `keyword`, `limit`) |
| GET | `/projects/{id}` | One project and its team |
| POST | `/projects/create` | Start a plan; pauses for review |
| POST | `/projects/create/stream` | Same, with live progress (SSE) |
| POST | `/projects/{thread_id}/feedback` | Request changes to a plan |
| POST | `/projects/{thread_id}/feedback/stream` | Same, streamed |
| POST | `/projects/{thread_id}/approve` | Approve the plan |

---

## Folder structure

```text
resource-radar/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app, CORS, health check, error handler
│   │   ├── core/              # env settings, Mongo client, LLM clients, exceptions
│   │   ├── models/            # Pydantic models for Mongo documents
│   │   ├── schemas/           # API request/response and LLM output shapes
│   │   ├── repositories/      # All MongoDB access (the only DB layer)
│   │   ├── tools/             # LangChain tools the agents can call
│   │   ├── graph/
│   │   │   ├── query/         # Query graph
│   │   │   └── project/       # Project graph, its nodes, and candidate_search/ subgraph
│   │   └── routes/            # FastAPI routers: query, employees, projects
│   ├── scripts/seed_db.py     # Sample data
│   ├── tests/
│   └── requirements.txt
└── frontend/
    └── src/app/               # Next.js App Router pages (projects, employees, new project)
```

---

## Setup and running

### Prerequisites

- Python 3.10+
- Node.js 20+
- A MongoDB instance (local or Atlas)
- A Gemini API key (an OpenAI key is also required by the current settings)

### Run everything with Docker

```bash
cp backend/.env.example backend/.env      # fill in MONGODB_URI, GEMINI_API_KEY, OPENAI_API_KEY
cp frontend/.env.example frontend/.env    # NEXT_PUBLIC_API_URL=http://localhost:8000
docker compose up --build
```

This starts two containers:

| Service | URL | Notes |
|---|---|---|
| backend | http://localhost:8000 | Connects to the cloud MongoDB from `MONGODB_URI` (no local Mongo container) |
| frontend | http://localhost:3000 | Production build (`next build` + `next start`) |

Seed sample data (optional):

```bash
docker compose exec backend python -m scripts.seed_db
```

Stop with `docker compose down`.

Verified locally: both images build, `/health` returns `"db": "Healthy"`, `/employees` and `/query` respond, and the frontend serves pages on port 3000.

## Run without Docker

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill in the values
```

`.env` values:

| Variable | Description |
|---|---|
| `MONGODB_URI` | MongoDB connection string |
| `DB_NAME` | Database name (default `resource_radar`) |
| `GEMINI_API_KEY` | Used for all LLM calls |
| `OPENAI_API_KEY` | Required by settings validation |

Seed sample data, then start the server:

```bash
python -m scripts.seed_db            # adds missing sample data, never deletes
python -m scripts.seed_db --reset    # wipes the 3 collections first, then seeds

uvicorn app.main:app --reload --port 8000
```

Check it works: open http://localhost:8000/health. You should see `"db": "Healthy"`.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev                  # http://localhost:3000
```

The backend only allows CORS from `http://localhost:3000`.
