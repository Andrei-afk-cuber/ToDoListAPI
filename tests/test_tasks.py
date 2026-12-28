class TestTaskCrud:
    async def test_task_create_and_get(self, client, user_factory):
        user = await user_factory()

        task_data = {
            "title": f"user_{user["id"]}_task",
            "description": "description_1",
            "owner_id": user["id"]
        }

        response = await client.post(
            "/tasks",
            json=task_data,
            headers=user["headers"]
        )

        assert response.status_code == 201
        assert {"title", "description", "owner_id", "id"} == response.json().keys()

        response = await client.get(
            "/tasks",
            headers=user["headers"]
        )

        tasks = response.json()

        assert response.status_code == 200
        assert len(tasks) == 1
        assert tasks[0]["title"] == f"user_{user["id"]}_task", tasks[0]["description"] == "description_1"


    async def test_task_update(self, client, user_factory, task_factory):
        user = await user_factory()
        task = await task_factory(user_data=user)

        response = await client.patch(
            f"/tasks/{task["id"]}",
            json={
                "title": "updated",
                "description": "updated",
                "is_done": "True"
            },
            headers=user["headers"]
        )

        assert response.status_code == 200
        assert {"title", "description", "id", "created_at", "updated_at", "is_done"} == response.json().keys()


    async def test_task_delete(self, client, user_factory, task_factory):
        user = await user_factory()
        task = await task_factory(user_data=user)

        response = await client.delete(
            f"/tasks/{task["id"]}",
            headers=user["headers"]
        )

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestIsolation:
    async def test_isolation(self, client, user_factory, task_factory):
        user_1 = await user_factory("user_1@example.com")
        user_2 = await user_factory("user_2@example.com")

        # create tasks for user_1
        await task_factory(user_data=user_1)

        # create tasks for user_2
        await task_factory(user_data=user_2)
        await task_factory(user_data=user_2)

        response = await client.get(
            "/tasks",
            headers=user_1["headers"],
        )

        tasks = response.json()

        assert response.status_code == 200
        assert len(tasks) == 1

        response = await client.get(
            "/tasks",
            headers=user_2["headers"],
        )

        tasks = response.json()

        assert response.status_code == 200
        assert len(tasks) == 2