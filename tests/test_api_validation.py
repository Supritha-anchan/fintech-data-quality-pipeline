import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


def test_get_users_status_and_non_empty_payload():
    resp = requests.get(f"{BASE_URL}/users", timeout=10)
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 10


def test_user_record_schema_and_types():
    resp = requests.get(f"{BASE_URL}/users/1", timeout=10)
    assert resp.status_code == 200
    user = resp.json()

    required_keys = {"id", "name", "username", "email", "address", "company"}
    assert required_keys.issubset(user.keys())
    assert isinstance(user["id"], int)
    assert "@" in user["email"]


def test_query_parameter_filtering_by_user_id():
    resp = requests.get(f"{BASE_URL}/posts", params={"userId": 1}, timeout=10)
    assert resp.status_code == 200
    posts = resp.json()
    assert len(posts) > 0
    assert all(post["userId"] == 1 for post in posts)


def test_post_create_resource_returns_201_and_echoes_payload():
    payload = {"title": "QA Audit Check", "body": "Validating POST endpoint", "userId": 101}
    resp = requests.post(f"{BASE_URL}/posts", json=payload, timeout=10)
    assert resp.status_code == 201
    created = resp.json()
    assert created["title"] == payload["title"]
    assert created["userId"] == 101
    assert "id" in created


def test_nonexistent_resource_returns_404():
    resp = requests.get(f"{BASE_URL}/users/999999", timeout=10)
    assert resp.status_code == 404
