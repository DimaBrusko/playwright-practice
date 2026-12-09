"""API-тесты без браузера: Playwright APIRequestContext и JSONPlaceholder.

JSONPlaceholder ничего не сохраняет: POST/PUT/PATCH/DELETE возвращают правдоподобный
ответ, но данные на сервере не меняются. Поэтому тесты не мешают друг другу.
"""
import pytest
from playwright.sync_api import APIRequestContext, expect


def test_get_post_by_id(api_request: APIRequestContext) -> None:
    response = api_request.get("/posts/1")

    expect(response).to_be_ok()
    assert response.headers["content-type"].startswith("application/json")
    post = response.json()
    assert post["id"] == 1
    assert post["userId"] == 1
    assert set(post) == {"userId", "id", "title", "body"}


@pytest.mark.parametrize(
    ("resource", "count"),
    [("posts", 100), ("comments", 500), ("albums", 100), ("todos", 200), ("users", 10)],
)
def test_collection_size(api_request: APIRequestContext, resource: str, count: int) -> None:
    response = api_request.get(f"/{resource}")

    expect(response).to_be_ok()
    assert len(response.json()) == count


def test_filter_posts_by_user(api_request: APIRequestContext) -> None:
    posts = api_request.get("/posts", params={"userId": 1}).json()

    assert len(posts) == 10
    assert all(post["userId"] == 1 for post in posts)


def test_comments_of_post(api_request: APIRequestContext) -> None:
    comments = api_request.get("/posts/1/comments").json()

    assert len(comments) == 5
    assert {comment["postId"] for comment in comments} == {1}


def test_create_post(api_request: APIRequestContext) -> None:
    new_post = {"title": "Playwright", "body": "API testing", "userId": 1}

    # data=dict уходит как JSON с заголовком Content-Type: application/json
    response = api_request.post("/posts", data=new_post)

    assert response.status == 201
    assert response.json() == {**new_post, "id": 101}


def test_replace_post(api_request: APIRequestContext) -> None:
    replacement = {"id": 1, "title": "Updated", "body": "New body", "userId": 1}

    response = api_request.put("/posts/1", data=replacement)

    expect(response).to_be_ok()
    assert response.json() == replacement


def test_partial_update_keeps_other_fields(api_request: APIRequestContext) -> None:
    original = api_request.get("/posts/1").json()

    response = api_request.patch("/posts/1", data={"title": "Only the title"})

    expect(response).to_be_ok()
    assert response.json() == {**original, "title": "Only the title"}


def test_delete_post(api_request: APIRequestContext) -> None:
    response = api_request.delete("/posts/1")

    expect(response).to_be_ok()
    assert response.json() == {}


def test_missing_post_returns_404(api_request: APIRequestContext) -> None:
    response = api_request.get("/posts/0")

    expect(response).not_to_be_ok()
    assert response.status == 404
    assert response.json() == {}
