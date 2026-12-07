
from sqlalchemy import select

from app.database import SessionLocal
from app.models import Task


db = SessionLocal()

try:
    # 1. CREATE
    new_task = Task(
        title="Practice SQLAlchemy CRUD",
        description="Testing all database operations",
        status="pending"
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    task_id = new_task.id

    print("\n--- TASK CREATED ---")
    print(task_id, new_task.title, new_task.status)

    # 2. READ ALL TASKS
    statement = select(Task)
    result = db.execute(statement)
    tasks = result.scalars().all()

    print("\n--- ALL TASKS ---")
    for task in tasks:
        print(task.id, task.title, task.status)

    # 3. READ ONE TASK
    task = db.get(Task, task_id)

    print("\n--- SINGLE TASK ---")
    if task:
        print(task.id, task.title, task.status)

    # 4. UPDATE
    if task:
        task.status = "completed"
        db.commit()
        db.refresh(task)

        print("\n--- TASK UPDATED ---")
        print(task.id, task.title, task.status)

    # 5. DELETE
    if task:
        db.delete(task)
        db.commit()

        print("\n--- TASK DELETED ---")
        print(f"Task {task_id} deleted successfully")

finally:
    db.close()
