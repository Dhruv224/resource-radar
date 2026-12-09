from typing import List

from bson import ObjectId
from bson.errors import InvalidId

from app.config.db import assignments
from app.exceptions import NotFoundException, ValidationException
from app.models.assignment import Assignment

def _parse(doc: dict) -> Assignment:
    return Assignment(**doc)

def _to_object_id(id_str: str, label: str) -> ObjectId:
    try:
        return ObjectId(id_str)
    except InvalidId:
        raise ValidationException(f"Invalid {label} id: {id_str}")

def get_all_assignments() -> List[Assignment]:
    """Return every assignment."""
    return [_parse(doc) for doc in assignments.find()]

def get_assignment_by_id(assignment_id: str) -> Assignment:
    """Return a single assignment by its MongoDB id.

    Raises:
        ValidationException: if `assignment_id` is not a valid ObjectId.
        NotFoundException: if no assignment exists with that id.
    """
    oid = _to_object_id(assignment_id, "assignment")
    doc = assignments.find_one({"_id": oid})
    if doc is None:
        raise NotFoundException(f"Assignment with id {assignment_id} not found")
    return _parse(doc)

def get_assignments_by_project(project_id: str) -> List[Assignment]:
    """Return all assignments for a given project."""
    oid = _to_object_id(project_id, "project")
    cursor = assignments.find({"project_id": oid})
    return [_parse(doc) for doc in cursor]

def get_assignments_by_employee(employee_id: str) -> List[Assignment]:
    """Return all assignments for a given employee."""
    oid = _to_object_id(employee_id, "employee")
    cursor = assignments.find({"employee_id": oid})
    return [_parse(doc) for doc in cursor]

def get_project_team(project_id: str) -> List[dict]:
    """Return the team assigned to a project, with each assignment enriched
    with the employee's name, role, and seniority."""
    oid = _to_object_id(project_id, "project")

    pipeline = [
        {"$match": {"project_id": oid}},
        {
            "$lookup": {
                "from": "employees",
                "localField": "employee_id",
                "foreignField": "_id",
                "as": "employee",
            }
        },
        {"$unwind": "$employee"},
        {
            "$project": {
                "_id": 0,
                "assignment_id": {"$toString": "$_id"},
                "project_role": 1,
                "allocation": 1,
                "reason": 1,
                "employee_id": {"$toString": "$employee._id"},
                "employee_name": "$employee.name",
                "employee_role": "$employee.role",
                "employee_seniority": "$employee.seniority",
            }
        },
    ]
    return list(assignments.aggregate(pipeline))

def get_employee_projects(employee_id: str) -> List[dict]:
    """Return the projects an employee is assigned to, with each assignment
    enriched with the project's client, name, and status."""
    oid = _to_object_id(employee_id, "employee")

    pipeline = [
        {"$match": {"employee_id": oid}},
        {
            "$lookup": {
                "from": "projects",
                "localField": "project_id",
                "foreignField": "_id",
                "as": "project",
            }
        },
        {"$unwind": "$project"},
        {
            "$project": {
                "_id": 0,
                "assignment_id": {"$toString": "$_id"},
                "project_role": 1,
                "allocation": 1,
                "reason": 1,
                "project_id": {"$toString": "$project._id"},
                "project_name": "$project.name",
                "project_client": "$project.client",
                "project_status": "$project.status",
            }
        },
    ]
    return list(assignments.aggregate(pipeline))
