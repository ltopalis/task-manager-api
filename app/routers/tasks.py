from typing import Annotated

from fastapi import APIRouter, Depends, status, HTTPException, Query
from sqlalchemy import select, update, delete
from sqlalchemy.orm import Session

from database import get_db
from models import Task
from schemas import TaskCreate, TaskRead, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])

DbSession = Annotated[Session, Depends(get_db)]


def get_task_or_404(db: Session, task_id: int) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: DbSession):
    task = Task(**payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)

    return task


@router.get("", response_model=list[TaskRead])
def get_tasks(
    db: DbSession,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    done: bool | None = None
):
    stmt = select(Task)
    if done is not None:
        stmt = stmt.where(Task.done == done)
    stmt = stmt.order_by(Task.id).offset(skip).limit(limit)

    return db.scalars(stmt).all()


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int, db: DbSession):
    return get_task_or_404(db, task_id)


@router.patch("/{task_id}", response_model=TaskRead)
def partial_modification_task(task_id: int, payload: TaskUpdate, db: DbSession):

    task = get_task_or_404(db, task_id)

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: DbSession):
    task = get_task_or_404(db, task_id)

    db.delete(task)
    db.commit()
