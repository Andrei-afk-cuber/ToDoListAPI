# test for auth part
class TestAuth:
    async def test_registration(self, client):
        data = {"email": "user@example.com", "hashed_password": "string"}

        response = await client.post(
            "/auth/register",
            json=data
        )

        registration_data = response.json()

        assert {"email", "id", "is_active", "created_at"} == set(registration_data.keys())
        assert response.status_code == 201


    async def test_login(self, client, user_factory):
        # test login
        user = await user_factory()

        response = await client.post(
            "/auth/login",
            data={
                "username": user["email"],
                "password": "string",
            }
        )

        login_data = response.json()

        assert response.status_code == 200
        assert {"access_token", "token_type"} == login_data.keys()
        assert login_data["token_type"] == "bearer"


    async def test_task_create_and_get(self, client, user_factory):
        user = await user_factory()

        # task create
        task_data = {
            "title": "title",
            "description": "description",
            "owner_id": user["id"],
        }

        response = await client.post(
            "/tasks",
            json=task_data,
            headers=user["headers"]
        )

        assert response.status_code == 201

        # get tasks list
        response = await client.get(
            "/tasks",
            headers=user["headers"]
        )

        assert response.status_code == 200
        assert len(response.json()) == 1


# test expired, null and invalid token
class TestToken:
    async def test_expired_token(self, client, test_token):
        token_headers = await test_token(expired=True)

        response = await client.get(
            "/tasks",
            headers=token_headers,
        )

        assert response.status_code == 401


    async def test_incorrect_token(self, client):
        response = await client.get(
            "/tasks",
            headers={"Authorization": "invalid.token"},
        )

        assert response.status_code == 401


    async def test_null_token(self, client):
        response = await client.get(
            "/tasks",
            headers={"Authorization": ""},
        )

        assert response.status_code == 401