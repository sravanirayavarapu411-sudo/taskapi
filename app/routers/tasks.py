from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task
from app.schemas import TaskCreate, TaskRead

router = APIRouter(prefix="/tasks", tags=["tasks"])

TEMP_OWNER_ID = 1  # temporary until login exists (Day 5)

DbSession = Annotated[Session, Depends(get_db)]

def get_owned_task_or_404(db: Session, task_id: int) -> Task:
    stmt = select(Task).where(
        Task.id == task_id, Task.owner_id == TEMP_OWNER_ID
    )
    task = db.scalars(stmt).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: DbSession):
    task = Task(**payload.model_dump(), owner_id=TEMP_OWNER_ID)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

@router.get("", response_model=list[TaskRead])
def list_tasks(db: DbSession):
    stmt = select(Task).where(Task.owner_id == TEMP_OWNER_ID).order_by(Task.id)
    return db.scalars(stmt).all()


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int, db: DbSession):
    return get_owned_task_or_404(db, task_id)