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


def xlsx_bytes():
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append(["Product Name", "SKU", "Price"])
    ws.append(["Alpha X200", "A101", "5000 BDT"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def header_only_xlsx_bytes():
    wb = Workbook()
    ws = wb.active
    ws.append(["Product Name", "SKU", "Price"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def upload(client, name, data):
    return client.post(
        "/api/documents/upload",
        files={"file": (name, data, "application/octet-stream")},
    )


def test_valid_xlsx_upload_hole_ready_ar_chunk_save_hoy(env):
    res = upload(env["client"], "catalog.xlsx", xlsx_bytes())

    assert res.status_code == 201
    data = res.json()
    assert data["id"] == 1
    assert data["filename"] == "catalog.xlsx"
    assert data["processing_status"] == "ready"

    chunks = env["store"].search([1.0, 0.0], top_k=5)
    assert "SKU: A101" in " ".join(c["text"] for c in chunks)
    assert (env["uploads"] / "1.xlsx").exists()
    assert len(env["repo"].list_all()) == 1


def test_onno_file_type_reject(env):
    res = upload(env["client"], "photo.png", b"\x89PNG data")

    assert res.status_code == 400
    assert env["repo"].list_all() == []


def test_naam_pdf_kintu_bhitore_pdf_na_hole_reject(env):
    res = upload(env["client"], "fake.pdf", b"this is not a pdf")

    assert res.status_code == 400
    assert env["repo"].list_all() == []


def test_khali_file_reject(env):
    res = upload(env["client"], "empty.pdf", b"")

    assert res.status_code == 400


def test_boro_file_reject(env, monkeypatch):
    monkeypatch.setattr("app.api.documents.MAX_UPLOAD_BYTES", 100)

    res = upload(env["client"], "big.pdf", b"%PDF" + b"x" * 500)

    assert res.status_code == 413
    assert env["repo"].list_all() == []


def test_ek_file_duibar_upload_korle_409(env):
    data = xlsx_bytes()  # ekbar-i banai, noile duibar alada file hoye jay
    first = upload(env["client"], "catalog.xlsx", data)
    second = upload(env["client"], "copy.xlsx", data)

    assert first.status_code == 201
    assert second.status_code == 409
    assert len(env["repo"].list_all()) == 1


def test_path_traversal_naam_safe_kore_ney(env):
    res = upload(env["client"], "../../evil.xlsx", xlsx_bytes())

    assert res.status_code == 201
    assert res.json()["filename"] == "evil.xlsx"
    # disk e shudhu id diye naam deya file, user er naam na
    assert [p.name for p in env["uploads"].iterdir()] == ["1.xlsx"]


def test_text_na_pele_422_ar_status_failed(env):
    res = upload(env["client"], "empty_catalog.xlsx", header_only_xlsx_bytes())

    assert res.status_code == 422
    docs = env["repo"].list_all()
    assert docs[0]["processing_status"] == "failed"
    assert list(env["uploads"].iterdir()) == []