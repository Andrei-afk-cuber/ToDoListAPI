from datetime import timezone, datetime

from fastapi import HTTPException

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Task
from ..schemas import TaskCreate, TaskUpdate


# create task function
async def create_task(session: AsyncSession, task_data: TaskCreate) -> Task:
    task = Task(**task_data.model_dump())
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


# get task by id
async def get_task(session: AsyncSession, task_id: int, owner_id: int) -> Task | None:
    query = await session.execute(select(Task).where(Task.id == task_id, Task.owner_id == owner_id))
    task = query.scalars().one_or_none()

    return task


# get task by user id
async def get_user_tasks(
        session: AsyncSession,
        owner_id: int,
        skip: int,
        limit: int
):
    query = await session.execute(
        select(Task).
        where(Task.owner_id == owner_id).
        offset(skip).
        limit(limit))
    tasks = query.scalars().all()

    return tasks


# update task
async def update_task(session: AsyncSession, task_data: TaskUpdate, task_id, owner_id):
    # get task from db
    task_db = await get_task(session, task_id, owner_id)
    if not task_db:
        raise HTTPException(status_code=404, detail="Task not found")

    # set new value for setted TaskUpdate fields
    if task_data.title:
        task_db.title = task_data.title
    if task_data.description:
        task_db.description = task_data.description
    if task_data.is_done:
        task_db.is_done = task_data.is_done

    task_db.updated_at = datetime.now(timezone.utc)

    await session.commit()
    await session.refresh(task_db)

    return task_db


# delete task
async def delete_task(session, task_id, owner_id):
    task = await get_task(session, task_id, owner_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    await session.delete(task)
    await session.commit()
    return {"status": "ok"}