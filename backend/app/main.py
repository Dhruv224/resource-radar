import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.db import ping
from app.core.exceptions import AppException
from app.routes.query_routes import router as query_router
from app.routes.employee_routes import router as employee_router
from app.routes.project_routes import router as project_router

logging.basicConfig(
    level=logging.INFO,
    # format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    format="%(name)s: %(message)s",
)

app = FastAPI(title="Resource Radar", description="A tool to manage resources efficiently in client projects.", version="1.0.0")

app.add_middleware(
  CORSMiddleware,
  allow_origins=["http://localhost:3000"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

app.include_router(query_router)
app.include_router(project_router)
app.include_router(employee_router)

@app.get("/", status_code=302, summary="Redirect to Health Check", description="Redirects to the health check endpoint.")
def root():
  return JSONResponse(
    status_code=302,
    content={"message": "Redirecting to /health"},
    headers={"Location": "/health"}
  )

@app.get("/health", status_code=200, summary="Health Check", description="Check the health status of the Resource Radar application.")
def health_check():
  return {
    "status": "Healthy",
    "message": "Resource Radar is running smoothly.",
    "db": "Healthy" if ping() == True else "Unhealthy"
  }

@app.exception_handler(AppException)
async def app_exception_handler(_request, exc: AppException):
  return JSONResponse(
    status_code=exc.status_code,
    content={"message": str(exc)}
  )