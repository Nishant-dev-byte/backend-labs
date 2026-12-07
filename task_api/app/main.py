
from fastapi import FastAPI

from app.routers import tasks

app = FastAPI(
    title="Task Management API",
    description="A REST API for managing tasks",
    version="1.0.0"
)

app.include_router(tasks.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Task Management API",
        "status": "running"
    }
