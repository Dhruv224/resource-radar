"""Seed MongoDB with sample employees, projects, and assignments.

Run from the backend folder:
    python -m scripts.seed_db            # add anything missing; never deletes or edits existing data
    python -m scripts.seed_db --reset    # wipe all three collections first, then seed

Each employee's `allocation` equals the sum of their assignments, so the numbers agree.
Capacity mix: free (0%), partial (20-60%), heavily booked (70-90%), full (100%).
"""

import sys

from app.core.db import assignments, employees, projects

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

EMPLOYEES += [
    # --- free ---
    {"name": "Ananya Iyer", "role": "Frontend Engineer", "seniority": "Senior", "skills": ["react", "nextjs", "typescript", "tailwind"], "allocation": 0, "available_from": "2026-01-05"},
    {"name": "Karan Malhotra", "role": "Frontend Engineer", "seniority": "Junior", "skills": ["vue", "javascript", "css"], "allocation": 0, "available_from": "2026-01-12"},
    {"name": "Imran Khan", "role": "DevOps Engineer", "seniority": "Mid", "skills": ["terraform", "aws", "jenkins", "docker"], "allocation": 0, "available_from": "2026-01-08"},
    {"name": "Tanvi Shah", "role": "Security Engineer", "seniority": "Senior", "skills": ["owasp", "pentesting", "aws", "python"], "allocation": 0, "available_from": "2026-03-01"},
    # --- partially available ---
    {"name": "Neha Gupta", "role": "Full Stack Engineer", "seniority": "Mid", "skills": ["react", "node", "mongodb", "typescript"], "allocation": 50, "available_from": "2026-01-20"},
    {"name": "Meera Joshi", "role": "Backend Engineer", "seniority": "Junior", "skills": ["python", "flask", "mysql"], "allocation": 20, "available_from": "2026-01-10"},
    {"name": "Rahul Verma", "role": "Backend Engineer", "seniority": "Mid", "skills": ["node", "express", "mongodb", "graphql"], "allocation": 60, "available_from": "2026-02-10"},
    {"name": "Siddharth Rao", "role": "Data Scientist", "seniority": "Mid", "skills": ["python", "pandas", "scikit-learn", "tensorflow"], "allocation": 40, "available_from": "2026-02-01"},
    {"name": "Lakshmi Pillai", "role": "DevOps Engineer", "seniority": "Junior", "skills": ["docker", "github-actions", "linux"], "allocation": 50, "available_from": "2026-01-25"},
    {"name": "Kavya Nambiar", "role": "UI/UX Designer", "seniority": "Mid", "skills": ["figma", "ui-design", "prototyping"], "allocation": 30, "available_from": "2026-01-18"},
    # --- heavily booked ---
    {"name": "Divya Menon", "role": "Data Engineer", "seniority": "Senior", "skills": ["python", "spark", "airflow", "sql"], "allocation": 80, "available_from": "2026-03-15"},
    {"name": "Aditya Bansal", "role": "Mobile Engineer", "seniority": "Senior", "skills": ["react-native", "kotlin", "swift"], "allocation": 70, "available_from": "2026-04-01"},
    {"name": "Rajesh Kumar", "role": "Project Manager", "seniority": "Lead", "skills": ["agile", "scrum", "jira", "stakeholder-management"], "allocation": 90, "available_from": "2026-05-01"},
    # --- fully occupied ---
    {"name": "Arjun Reddy", "role": "Backend Engineer", "seniority": "Senior", "skills": ["java", "spring", "postgresql", "kafka"], "allocation": 100, "available_from": "2026-06-01"},
    {"name": "Pooja Singh", "role": "QA Engineer", "seniority": "Mid", "skills": ["selenium", "playwright", "java", "jmeter"], "allocation": 100, "available_from": "2026-05-15"},
    {"name": "Farhan Ali", "role": "Full Stack Engineer", "seniority": "Senior", "skills": ["react", "python", "django", "postgresql"], "allocation": 100, "available_from": "2026-06-15"},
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

PROJECTS += [
    {"client": "Bright Retail Pvt Ltd", "name": "Customer Portal Redesign", "requirement": "Frontend engineers with React/Next.js, a UI/UX designer, QA and a project manager", "start_date": "2026-02-15", "status": "active"},
    {"client": "FinServe Bank", "name": "Payments Gateway Integration", "requirement": "Senior Java/Spring backend engineer, Node.js API developer, QA with Selenium and JMeter", "start_date": "2026-01-20", "status": "active"},
    {"client": "Nimbus Telecom", "name": "Data Lake Migration", "requirement": "Data engineers (Spark, Airflow), Python backend, DevOps with Docker/AWS, data scientist", "start_date": "2026-02-01", "status": "active"},
    {"client": "FinServe Bank", "name": "Mobile Banking App", "requirement": "React Native / Kotlin mobile engineer, Node.js API support, QA", "start_date": "2026-03-01", "status": "planned"},
    {"client": "Acme Xyz Corp", "name": "Smart Warehouse Tracker", "requirement": "Full stack engineer (React, Python), data pipeline engineer for IoT data", "start_date": "2026-04-01", "status": "planned"},
    {"client": "Global LLC", "name": "Security Audit & Hardening", "requirement": "Security engineer with OWASP/pentesting and AWS experience (team not staffed yet)", "start_date": "2026-03-15", "status": "planned"},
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


def _a(project, employee, role, allocation, reason):
    return {"project_name": project, "employee_name": employee, "project_role": role, "allocation": allocation, "reason": reason}

ASSIGNMENTS += [
    # existing people picking up new work (their totals already equal the sums)
    _a("Inventory Platform Revamp", "Priya Nair", "Backend Developer", 40, "Django/PostgreSQL experience for the inventory APIs"),
    _a("Inventory Platform Revamp", "Lakshmi Pillai", "DevOps Support", 20, "Docker and CI pipeline setup"),
    _a("Data Lake Migration", "Priya Nair", "Backend Developer", 30, "Python services for ingestion APIs"),
    _a("Data Lake Migration", "Vikram Desai", "DevOps Support", 10, "AWS infrastructure review"),
    # Customer Portal Redesign
    _a("Customer Portal Redesign", "Neha Gupta", "Full Stack Engineer", 30, "React and Node.js match for portal features"),
    _a("Customer Portal Redesign", "Kavya Nambiar", "UI/UX Designer", 30, "Design system and prototypes"),
    _a("Customer Portal Redesign", "Pooja Singh", "QA Engineer", 30, "Automated UI regression with Playwright"),
    _a("Customer Portal Redesign", "Rajesh Kumar", "Project Manager", 30, "Client communication and sprint planning"),
    _a("Customer Portal Redesign", "Farhan Ali", "Tech Lead", 40, "Full stack lead across React and Django"),
    # Payments Gateway Integration
    _a("Payments Gateway Integration", "Arjun Reddy", "Lead Backend Engineer", 100, "Java/Spring and Kafka expertise for payment flows"),
    _a("Payments Gateway Integration", "Rahul Verma", "API Developer", 30, "Node.js GraphQL layer"),
    _a("Payments Gateway Integration", "Pooja Singh", "QA Engineer", 50, "Load testing with JMeter"),
    _a("Payments Gateway Integration", "Rajesh Kumar", "Project Manager", 30, "Delivery management"),
    _a("Payments Gateway Integration", "Farhan Ali", "Backend Engineer", 30, "Python/Django reconciliation service"),
    # Data Lake Migration
    _a("Data Lake Migration", "Divya Menon", "Lead Data Engineer", 60, "Spark and Airflow pipelines"),
    _a("Data Lake Migration", "Meera Joshi", "Backend Developer", 20, "Python ingestion helpers"),
    _a("Data Lake Migration", "Siddharth Rao", "Data Scientist", 40, "Feature engineering and models"),
    _a("Data Lake Migration", "Lakshmi Pillai", "DevOps Support", 30, "Containerising data jobs"),
    _a("Data Lake Migration", "Rajesh Kumar", "Project Manager", 30, "Stakeholder updates"),
    # Mobile Banking App
    _a("Mobile Banking App", "Aditya Bansal", "Lead Mobile Engineer", 70, "React Native and native modules"),
    _a("Mobile Banking App", "Rahul Verma", "API Developer", 30, "Mobile-facing Node.js APIs"),
    _a("Mobile Banking App", "Pooja Singh", "QA Engineer", 20, "Mobile test automation"),
    # Smart Warehouse Tracker
    _a("Smart Warehouse Tracker", "Neha Gupta", "Full Stack Engineer", 20, "Dashboard front end"),
    _a("Smart Warehouse Tracker", "Divya Menon", "Data Engineer", 20, "IoT data pipeline"),
    _a("Smart Warehouse Tracker", "Farhan Ali", "Full Stack Engineer", 30, "Python API and React views"),
    # Security Audit & Hardening: intentionally unstaffed
]


def seed(reset: bool = False) -> None:
    if reset:
        employees.delete_many({})
        projects.delete_many({})
        assignments.delete_many({})
    else:
        _seed_missing()
        return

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


def _seed_missing() -> None:
    """Inserts only what doesn't exist yet (matched by name / project+employee)."""
    added = {"employees": 0, "projects": 0, "assignments": 0}

    employee_ids = {}
    for doc in EMPLOYEES:
        res = employees.update_one({"name": doc["name"]}, {"$setOnInsert": doc}, upsert=True)
        added["employees"] += 1 if res.upserted_id else 0
        employee_ids[doc["name"]] = res.upserted_id or employees.find_one({"name": doc["name"]})["_id"]

    project_ids = {}
    for doc in PROJECTS:
        res = projects.update_one({"name": doc["name"], "client": doc["client"]}, {"$setOnInsert": doc}, upsert=True)
        added["projects"] += 1 if res.upserted_id else 0
        project_ids[doc["name"]] = res.upserted_id or projects.find_one({"name": doc["name"], "client": doc["client"]})["_id"]

    for a in ASSIGNMENTS:
        key = {"project_id": project_ids[a["project_name"]], "employee_id": employee_ids[a["employee_name"]]}
        doc = {**key, "project_role": a["project_role"], "allocation": a["allocation"], "reason": a["reason"]}
        res = assignments.update_one(key, {"$setOnInsert": doc}, upsert=True)
        added["assignments"] += 1 if res.upserted_id else 0

    print(f"Added {added['employees']} employees, {added['projects']} projects, {added['assignments']} assignments (existing data untouched)")


if __name__ == "__main__":
    seed(reset="--reset" in sys.argv)
