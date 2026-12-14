import pytest
from fastapi.testclient import TestClient

from app.dependencies import (
    get_conversations,
    get_embedder,
    get_repo,
    get_store,
    get_upload_dir,
)
from app.db.documents import DocumentRepo
from app.main import app
from app.services.vector_store import VectorStore
from app.db.conversations import ConversationRepo

HEADERS = {"X-Admin-Password": "secret-pass"}


class FakeEmbedder:
    def embed_query(self, text):
        return [1.0, 0.0]

    def embed_passages(self, texts):
        return [[1.0, 0.0] for _ in texts]


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "secret-pass")
    store = VectorStore(path=str(tmp_path / "chroma"))
    repo = DocumentRepo(str(tmp_path / "app.db"))
    uploads = tmp_path / "uploads"
    uploads.mkdir()

    app.dependency_overrides[get_embedder] = lambda: FakeEmbedder()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_repo] = lambda: repo
    app.dependency_overrides[get_upload_dir] = lambda: uploads

    yield TestClient(app)
    app.dependency_overrides.clear()


    app.dependency_overrides[get_conversations] = lambda: ConversationRepo(
        str(tmp_path / "conv.db")
    )


def test_password_chhara_list_401(client):
    assert client.get("/api/documents").status_code == 401


def test_vul_password_dile_401(client):
    res = client.get("/api/documents", headers={"X-Admin-Password": "wrong"})
    assert res.status_code == 401


def test_sothik_password_e_list_200(client):
    res = client.get("/api/documents", headers=HEADERS)

    assert res.status_code == 200
    assert res.json() == []


def test_password_chhara_upload_401(client):
    res = client.post(
        "/api/documents/upload",
        files={"file": ("a.xlsx", b"PKdata", "application/octet-stream")},
    )
    assert res.status_code == 401


def test_password_chhara_delete_401(client):
    assert client.delete("/api/documents/1").status_code == 401


def test_chat_password_chhara_o_khola(client):
    res = client.post("/api/chat", json={"question": "hello"})
    assert res.status_code == 200


def test_server_e_password_set_na_thakle_503(client, monkeypatch):
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)

    res = client.get("/api/documents", headers=HEADERS)

    assert res.status_code == 503


def test_admin_check_sothik_password_e_ok(client):
    res = client.post("/api/admin/check", headers=HEADERS)

    assert res.status_code == 200
    assert res.json() == {"ok": True}


def test_admin_check_vul_password_e_401(client):
    res = client.post("/api/admin/check", headers={"X-Admin-Password": "nope"})
    assert res.status_code == 401