import io

import pytest
from fastapi.testclient import TestClient
from openpyxl import Workbook

from app.db.documents import DocumentRepo
from app.dependencies import get_embedder, get_repo, get_store, get_upload_dir
from app.main import app
from app.services.vector_store import VectorStore
from app.auth import require_admin


class FakeEmbedder:
    def embed_passages(self, texts):
        return [[1.0, 0.0] for _ in texts]

    def embed_query(self, text):
        return [1.0, 0.0]


@pytest.fixture
def env(tmp_path):
    store = VectorStore(path=str(tmp_path / "chroma"))
    repo = DocumentRepo(str(tmp_path / "app.db"))
    uploads = tmp_path / "uploads"
    uploads.mkdir()

    app.dependency_overrides[get_embedder] = lambda: FakeEmbedder()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_repo] = lambda: repo
    app.dependency_overrides[get_upload_dir] = lambda: uploads
    app.dependency_overrides[require_admin] = lambda: None

    yield {
        "client": TestClient(app),
        "store": store,
        "repo": repo,
        "uploads": uploads,
    }
    app.dependency_overrides.clear()


def xlsx_bytes(sku):
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append(["Product Name", "SKU", "Price"])
    ws.append(["Item", sku, "100 BDT"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def upload(client, name, sku):
    return client.post(
        "/api/documents/upload",
        files={"file": (name, xlsx_bytes(sku), "application/octet-stream")},
    )


def test_kono_document_na_thakle_khali_list(env):
    res = env["client"].get("/api/documents")

    assert res.status_code == 200
    assert res.json() == []


def test_upload_korle_list_e_dekha_jay(env):
    upload(env["client"], "catalog.xlsx", "A101")

    res = env["client"].get("/api/documents")

    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["filename"] == "catalog.xlsx"
    assert data[0]["processing_status"] == "ready"


def test_ekta_document_id_diye_ani(env):
    upload(env["client"], "catalog.xlsx", "A101")

    res = env["client"].get("/api/documents/1")

    assert res.status_code == 200
    assert res.json()["filename"] == "catalog.xlsx"


def test_nei_emon_document_hole_404(env):
    assert env["client"].get("/api/documents/99").status_code == 404


def test_delete_korle_record_file_ar_chunk_shob_muche(env):
    upload(env["client"], "catalog.xlsx", "A101")

    res = env["client"].delete("/api/documents/1")

    assert res.status_code == 204
    assert env["repo"].list_all() == []
    assert list(env["uploads"].iterdir()) == []
    assert env["store"].search([1.0, 0.0], top_k=5) == []


def test_nei_emon_document_delete_korle_404(env):
    assert env["client"].delete("/api/documents/99").status_code == 404


def test_ekta_delete_korle_onnoter_chunk_thake(env):
    upload(env["client"], "a.xlsx", "A101")
    upload(env["client"], "b.xlsx", "B202")

    env["client"].delete("/api/documents/1")

    chunks = env["store"].search([1.0, 0.0], top_k=5)
    texts = " ".join(c["text"] for c in chunks)
    assert "B202" in texts
    assert "A101" not in texts