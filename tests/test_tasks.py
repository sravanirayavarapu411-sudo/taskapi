import pytest


@pytest.fixture()
def headers(make_auth_headers):
    return make_auth_headers("a@example.com")


def create_task(client, headers, **overrides):
    payload = {"title": "Write tests"} | overrides
    response = client.post("/tasks", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()


def test_create_task(client, headers):
    task = create_task(
        client,
        headers,
        title="Learn FastAPI",
        description="Chapter 1",
        status="in_progress",
        due_date="2026-12-31",
    )
    assert task["title"] == "Learn FastAPI"
    assert task["description"] == "Chapter 1"
    assert task["status"] == "in_progress"
    assert task["due_date"] == "2026-12-31"
    assert isinstance(task["owner_id"], int)
    assert task["created_at"]


def test_create_task_uses_defaults(client, headers):
    task = create_task(client, headers)
    assert task["status"] == "todo"
    assert task["description"] is None
    assert task["due_date"] is None


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": ""},
        {"title": "   "},
        {"title": "x" * 201},
        {"title": "ok", "status": "finished"},
    ],
)
def test_create_task_invalid_input(client, headers, payload):
    response = client.post("/tasks", json=payload, headers=headers)
    assert response.status_code == 422


def test_list_returns_only_own_tasks(client, make_auth_headers):
    headers_a = make_auth_headers("a@example.com")
    headers_b = make_auth_headers("b@example.com")
    create_task(client, headers_a, title="A task")
    create_task(client, headers_b, title="B task")
    response = client.get("/tasks", headers=headers_a)
    assert [t["title"] for t in response.json()] == ["A task"]


def test_list_pagination(client, headers):
    for i in range(12):
        create_task(client, headers, title=f"Task {i}")
    assert len(client.get("/tasks", headers=headers).json()) == 10
    assert len(client.get("/tasks?page=2", headers=headers).json()) == 2
    assert len(client.get("/tasks?page_size=5", headers=headers).json()) == 5
    assert len(client.get("/tasks?page=3&page_size=5", headers=headers).json()) == 2
    assert client.get("/tasks?page_size=101", headers=headers).status_code == 422
    assert client.get("/tasks?page=0", headers=headers).status_code == 422


def test_list_status_filter(client, headers):
    create_task(client, headers, title="a", status="todo")
    create_task(client, headers, title="b", status="done")
    create_task(client, headers, title="c", status="done")
    done = client.get("/tasks?status=done", headers=headers).json()
    assert {t["title"] for t in done} == {"b", "c"}
    assert client.get("/tasks?status=finished", headers=headers).status_code == 422


def test_get_task(client, headers):
    task = create_task(client, headers, title="Find me")
    response = client.get(f"/tasks/{task['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Find me"


def test_get_missing_task_returns_404(client, headers):
    assert client.get("/tasks/9999", headers=headers).status_code == 404


def test_update_task(client, headers):
    task = create_task(client, headers)
    url = f"/tasks/{task['id']}"
    response = client.put(
        url, json={"title": "New title", "status": "done"}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    assert client.get(url, headers=headers).json()["status"] == "done"


def test_update_task_invalid_input(client, headers):
    task = create_task(client, headers)
    url = f"/tasks/{task['id']}"
    assert client.put(url, json={"status": "done"}, headers=headers).status_code == 422
    assert client.put(url, json={"title": ""}, headers=headers).status_code == 422


def test_delete_task(client, headers):
    task = create_task(client, headers)
    url = f"/tasks/{task['id']}"
    response = client.delete(url, headers=headers)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get(url, headers=headers).status_code == 404


def test_other_user_cannot_access_task(client, make_auth_headers):
    headers_a = make_auth_headers("a@example.com")
    headers_b = make_auth_headers("b@example.com")
    task = create_task(client, headers_a, title="Private")
    url = f"/tasks/{task['id']}"

    assert client.get(url, headers=headers_b).status_code == 404
    assert (
        client.put(url, json={"title": "Hacked"}, headers=headers_b).status_code == 404
    )
    assert client.delete(url, headers=headers_b).status_code == 404

    still_there = client.get(url, headers=headers_a)
    assert still_there.status_code == 200
    assert still_there.json()["title"] == "Private"
