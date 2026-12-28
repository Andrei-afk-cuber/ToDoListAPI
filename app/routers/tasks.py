from typing import Annotated

from fastapi import APIRouter, Query, HTTPException

from ..crud.tasks import get_user_tasks, create_task, get_task, update_task, delete_task
from ..schemas import TaskPublic, TaskCreate, TaskDetail, TaskUpdate
from ..dependencies import get_current_active_user, get_session

router = APIRouter(prefix="/tasks", tags=["tasks"])


# get my own tasks list
@router.get("", response_model=list[TaskPublic])
async def get_my_tasks(
        session: get_session,
        user: get_current_active_user,
        skip: Annotated[int, Query()] = 0,
        limit: Annotated[int, Query()] = 20
):
    tasks = await get_user_tasks(session, user.id, skip, limit)

    return tasks


# get detail task data
@router.get("/{task_id}", response_model=TaskDetail)
async def get_task_endpoint(
        session: get_session,
        user: get_current_active_user,
        task_id: int
):
    task = await get_task(session, task_id, user.id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


# create task
@router.post("", response_model=TaskCreate, status_code=201)
async def create_task_endpoint(
        session: get_session,
        user: get_current_active_user,
        task_data: TaskCreate
):
    task_data.owner_id = user.id

    task = await create_task(session, task_data)

    return task


# update task
@router.patch("/{task_id}", response_model=TaskPublic)
async def update_task_endpoint(
        session: get_session,
        user: get_current_active_user,
        task_id: int,
        task_data: TaskUpdate
):
    task = await update_task(session, task_data, task_id, user.id)

    return task


# delete task
@router.delete(
    "/{task_id}",
    responses={
        200: {
            "content": {
                "application/json": {
                    "example": {"status": "ok"}
                },
            },
        },
    },
)
async def delete_task_endpoint(
        session: get_session,
        user: get_current_active_user,
        task_id: int,
):
    result = await delete_task(session, task_id, user.id)
    return result