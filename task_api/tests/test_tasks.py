
def test_create_task(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Learn Pytest",
            "description": "Write automated API tests",
            "status": "pending"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Learn Pytest"
    assert data["status"] == "pending"
    assert "id" in data


def test_get_all_tasks(client):
    client.post(
        "/tasks/",
        json={"title": "Task One", "status": "pending"}
    )

    client.post(
        "/tasks/",
        json={"title": "Task Two", "status": "completed"}
    )

    response = client.get("/tasks/")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_single_task(client):
    create_response = client.post(
        "/tasks/",
        json={"title": "Find Me", "status": "pending"}
    )

    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Find Me"


def test_task_not_found(client):
    response = client.get("/tasks/999")

    assert response.status_code == 404


def test_update_task(client):
    create_response = client.post(
        "/tasks/",
        json={"title": "Old Title", "status": "pending"}
    )

    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "New Title",
            "description": "Updated description",
            "status": "completed"
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New Title"
    assert response.json()["status"] == "completed"


def test_delete_task(client):
    create_response = client.post(
        "/tasks/",
        json={"title": "Delete Me", "status": "pending"}
    )

    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 204

    check_response = client.get(f"/tasks/{task_id}")

    assert check_response.status_code == 404


def test_invalid_task_status(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Invalid Task",
            "status": "invalid_status"
        }
    )

    assert response.status_code == 422


def test_filter_tasks_by_status(client):
    client.post(
        "/tasks/",
        json={"title": "Pending Task", "status": "pending"}
    )

    client.post(
        "/tasks/",
        json={"title": "Completed Task", "status": "completed"}
    )

    response = client.get("/tasks/?status=completed")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["status"] == "completed"
