import pytest
from fastapi.testclient import TestClient

from app.db.conversations import ConversationRepo
from app.dependencies import (
    get_conversations,
    get_embedder,
    get_generate,
    get_store,
)
from app.main import app
from app.ratelimit import admin_fail_limiter, chat_limiter
from app.services.vector_store import VectorStore

GOOD = {"X-Admin-Password": "secret-pass"}
WRONG = {"X-Admin-Password": "wrong"}


class FakeEmbedder:
    def embed_query(self, text):
        return [1.0, 0.0]


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "secret-pass")
    store = VectorStore(path=str(tmp_path / "chroma"))
    conversations = ConversationRepo(str(tmp_path / "app.db"))
    app.dependency_overrides[get_embedder] = lambda: FakeEmbedder()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_conversations] = lambda: conversations
    app.dependency_overrides[get_generate] = lambda: (lambda messages: "ok")
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_chat_limit_pere_429_ar_retry_after_header(client):
    # store khali, tai AI call hoy na, kintu request gona hoy
    for _ in range(chat_limiter.limit):
        res = client.post("/api/chat", json={"question": "hello"})
        assert res.status_code == 200

    res = client.post("/api/chat", json={"question": "hello"})

    assert res.status_code == 429
    assert res.headers["Retry-After"] == "60"


def test_bar_bar_vul_password_dile_sothik_password_o_block(client):
    for _ in range(admin_fail_limiter.limit):
        res = client.post("/api/admin/check", headers=WRONG)
        assert res.status_code == 401

    assert client.post("/api/admin/check", headers=WRONG).status_code == 429
    assert client.post("/api/admin/check", headers=GOOD).status_code == 429


def test_sothik_password_dile_ager_vul_gona_muche_jay(client):
    for _ in range(admin_fail_limiter.limit - 1):
        assert client.post("/api/admin/check", headers=WRONG).status_code == 401

    assert client.post("/api/admin/check", headers=GOOD).status_code == 200

    # counter reset hoyeche, tai abar limit - 1 ta vul korleo block hoy na
    for _ in range(admin_fail_limiter.limit - 1):
        assert client.post("/api/admin/check", headers=WRONG).status_code == 401