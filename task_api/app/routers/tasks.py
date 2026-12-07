
from typing import Literal

from fastapi import Query
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task
from app.schemas import TaskCreate, TaskUpdate, TaskResponse


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


# CREATE TASK
@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db)
):
    try:
        new_task = Task(**task_data.model_dump())

        db.add(new_task)
        db.commit()
        db.refresh(new_task)

        return new_task

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to create task"
        )


# GET ALL TASKS
@router.get("/", response_model=list[TaskResponse])
def get_all_tasks(
    status: Literal["pending", "in_progress", "completed"] | None = None,
    search: str | None = None,
    sort_by: Literal["id", "title", "status"] = "id",
    order: Literal["asc", "desc"] = "asc",
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    statement = select(Task)

    # FILTER BY STATUS
    if status:
        statement = statement.where(Task.status == status)

    # SEARCH BY TITLE
    if search:
        statement = statement.where(Task.title.ilike(f"%{search}%"))

    # SORT RESULTS
    sort_column = getattr(Task, sort_by)

    if order == "desc":
        statement = statement.order_by(sort_column.desc())
    else:
        statement = statement.order_by(sort_column.asc())

    # PAGINATION
    statement = statement.offset(skip).limit(limit)

    result = db.execute(statement)

    return result.scalars().all()


# GET ONE TASK
@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with ID {task_id} not found"
        )

    return task



# UPDATE TASK
@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db)
):
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with ID {task_id} not found"
        )

    try:
        updated_data = task_data.model_dump()

        for field, value in updated_data.items():
            setattr(task, field, value)

        db.commit()
        db.refresh(task)

        return task

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update task"
        )


#delete task
@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db)
):
    task = db.get(Task, task_id)

    if task is None:
        raise HTTPException(
            status_code=404,
            detail=f"Task with ID {task_id} not found"
        )

    try:
        db.delete(task)
        db.commit()

        return None

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to delete task"
        )
