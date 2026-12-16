from app.tools.assignment_tools import (
    get_all_assignments,
    get_assignment_by_id,
    get_assignments_by_employee,
    get_assignments_by_project,
    get_employee_projects,
    get_project_team,
)

from app.tools.employee_tools import (
    get_all_employees,
    get_available_employees,
    get_employee_by_id,
    get_employees_by_name,
    get_employees_by_role,
    get_employees_by_seniority,
    get_employees_by_skills,
    search_employees,
)

from app.tools.project_tools import (
    get_all_projects,
    get_project_by_id,
    get_projects_by_client,
    get_projects_by_name,
    get_projects_by_status,
    search_projects,
)

ALL_TOOLS = [
    get_all_employees,
    get_employee_by_id,
    get_employees_by_name,
    get_employees_by_role,
    get_employees_by_seniority,
    get_employees_by_skills,
    get_available_employees,
    search_employees,
    get_all_projects,
    get_project_by_id,
    get_projects_by_name,
    get_projects_by_client,
    get_projects_by_status,
    search_projects,
    get_all_assignments,
    get_assignment_by_id,
    get_assignments_by_project,
    get_assignments_by_employee,
    get_project_team,
    get_employee_projects,
]
