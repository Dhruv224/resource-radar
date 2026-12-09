"""Seed MongoDB with sample employees, projects, and assignments.

Run from the project root:
    python -m scripts.seed_db
"""

from app.config.db import assignments, employees, projects

EMPLOYEES = [
    {
        "name": "Alice Sharma",
        "role": "Backend Engineer",
        "seniority": "Senior",
        "skills": ["python", "fastapi", "mongodb"],
        "allocation": 100,
        "available_from": "2026-01-01",
    },
    {
        "name": "Rohan Mehta",
        "role": "Frontend Engineer",
        "seniority": "Mid",
        "skills": ["react", "typescript", "css"],
        "allocation": 30,
        "available_from": "2026-01-15",
    },
    {
        "name": "Priya Nair",
        "role": "Backend Engineer",
        "seniority": "Mid",
        "skills": ["python", "django", "postgresql"],
        "allocation": 70,
        "available_from": "2026-02-01",
    },
    {
        "name": "Vikram Desai",
        "role": "DevOps Engineer",
        "seniority": "Senior",
        "skills": ["aws", "docker", "kubernetes"],
        "allocation": 40,
        "available_from": "2026-01-10",
    },
    {
        "name": "Sneha Kulkarni",
        "role": "QA Engineer",
        "seniority": "Junior",
        "skills": ["selenium","pytest", "cypress"],
        "allocation": 0,
        "available_from": "2026-01-05",
    },
]

PROJECTS = [
    {
        "client": "Acme Xyz Corp",
        "name": "Inventory Platform Revamp",
        "requirement": "Backend engineer skilled in Python/MongoDB + DevOps engineer",
        "start_date": "2026-01-10",
        "status": "active",
    },
    {
        "client": "Global LLC",
        "name": "Marketing Analytics Dashboard",
        "requirement": "Frontend engineer with React/TypeScript experience",
        "start_date": "2026-02-01",
        "status": "active",
    },
]

ASSIGNMENTS = [
    {
        "project_name": "Inventory Platform Revamp",
        "employee_name": "Alice Sharma",
        "project_role": "Lead Backend Engineer",
        "allocation": 100,
        "reason": "Strong FastAPI + MongoDB match for the platform rebuild",
    },
    {
        "project_name": "Inventory Platform Revamp",
        "employee_name": "Vikram Desai",
        "project_role": "DevOps Support",
        "allocation": 30,
        "reason": "Needed for containerization and AWS deployment pipeline",
    },
    {
        "project_name": "Marketing Analytics Dashboard",
        "employee_name": "Rohan Mehta",
        "project_role": "Frontend Engineer",
        "allocation": 30,
        "reason": "Best skill match for React/TypeScript dashboard work",
    },
]


def seed() -> None:
    employees.delete_many({})
    projects.delete_many({})
    assignments.delete_many({})

    employee_result = employees.insert_many(EMPLOYEES)
    project_result = projects.insert_many(PROJECTS)

    employee_ids = {
        doc["name"]: _id
        for doc, _id in zip(EMPLOYEES, employee_result.inserted_ids)
    }
    project_ids = {
        doc["name"]: _id
        for doc, _id in zip(PROJECTS, project_result.inserted_ids)
    }

    assignment_docs = [
        {
            "project_id": project_ids[a["project_name"]],
            "employee_id": employee_ids[a["employee_name"]],
            "project_role": a["project_role"],
            "allocation": a["allocation"],
            "reason": a["reason"],
        }
        for a in ASSIGNMENTS
    ]
    assignments.insert_many(assignment_docs)

    print(f"Inserted {len(EMPLOYEES)} employees")
    print(f"Inserted {len(PROJECTS)} projects")
    print(f"Inserted {len(assignment_docs)} assignments")


if __name__ == "__main__":
    seed()
