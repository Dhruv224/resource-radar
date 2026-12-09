from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.config.db import ping
from app.exceptions import AppException

app = FastAPI(title="Resource Radar", description="A tool to manage resources efficiently in client projects.", version="1.0.0")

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