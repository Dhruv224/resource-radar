from pymongo import MongoClient
from pymongo.database import Database

from app.config.env import settings

client: MongoClient = MongoClient(settings.mongodb_uri)
db: Database = client[settings.db_name]

employees = db["employees"]
projects = db["projects"]
assignments = db["assignments"]

def init_indexes() -> None:
  employees.create_index("role")
  employees.create_index("skills")
  employees.create_index("available_from")

  projects.create_index("client")
  projects.create_index("status")

  assignments.create_index([("project_id", 1), ("employee_id", 1)], unique=True)
  assignments.create_index("employee_id")

init_indexes()

def ping() -> bool:
  client.admin.command("ping")
  return True