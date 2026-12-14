import pytest
from fastapi.testclient import TestClient

from app.db.conversations import ConversationRepo
from app.dependencies import get_conversations
from app.main import app


@pytest.fixture
def setup(tmp_path, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "secret-pass")
    repo = ConversationRepo(str(tmp_path / "app.db"))
    app.dependency_overrides[get_conversations] = lambda: repo
    yield TestClient(app), repo
    app.dependency_overrides.clear()


def test_id_diye_conversation_ar_message_pawa_jay(setup):
    client, repo = setup
    conv = repo.create("Hello")
    repo.add_message(conv["id"], "user", "Q?")

    res = client.get(f"/api/conversations/{conv['id']}")

    assert res.status_code == 200
    data = res.json()
    assert data["conversation_title"] == "Hello"
    assert data["messages"][0]["content"] == "Q?"


def test_nei_emon_id_hole_404(setup):
    client, _ = setup
    assert client.get("/api/conversations/nope").status_code == 404


def test_delete_korle_204_ar_tarpor_404(setup):
    client, repo = setup
    conv = repo.create("Hello")

    assert client.delete(f"/api/conversations/{conv['id']}").status_code == 204
    assert client.get(f"/api/conversations/{conv['id']}").status_code == 404


def test_nei_emon_conversation_delete_404(setup):
    client, _ = setup
    assert client.delete("/api/conversations/nope").status_code == 404


def test_shob_conversation_er_list_password_chhara_401(setup):
    client, _ = setup
    assert client.get("/api/conversations").status_code == 401


def test_admin_password_diye_list_pawa_jay(setup):
    client, repo = setup
    repo.create("Hello")

    res = client.get("/api/conversations", headers={"X-Admin-Password": "secret-pass"})

    assert res.status_code == 200
    assert res.json()[0]["conversation_title"] == "Hello"