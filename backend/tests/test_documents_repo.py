import pytest

from app.db.documents import DocumentRepo


@pytest.fixture
def repo(tmp_path):
    return DocumentRepo(str(tmp_path / "app.db"))


def test_add_korle_processing_status_e_record_toiri_hoy(repo):
    doc = repo.add("catalog.xlsx", "xlsx", "hash1")

    assert doc["id"] == 1
    assert doc["filename"] == "catalog.xlsx"
    assert doc["file_type"] == "xlsx"
    assert doc["processing_status"] == "processing"
    assert doc["upload_date"]


def test_list_upload_krome_dey(repo):
    repo.add("a.pdf", "pdf", "h1")
    repo.add("b.docx", "docx", "h2")

    assert [d["filename"] for d in repo.list_all()] == ["a.pdf", "b.docx"]


def test_get_na_thakle_None(repo):
    assert repo.get(99) is None


def test_hash_diye_duplicate_khuje_pay(repo):
    repo.add("a.pdf", "pdf", "same-hash")

    assert repo.find_by_hash("same-hash")["filename"] == "a.pdf"
    assert repo.find_by_hash("other") is None


def test_status_bodlano_jay(repo):
    doc = repo.add("a.pdf", "pdf", "h1")

    repo.set_status(doc["id"], "ready")

    assert repo.get(doc["id"])["processing_status"] == "ready"


def test_delete_record_muche_dey(repo):
    doc = repo.add("a.pdf", "pdf", "h1")

    repo.delete(doc["id"])

    assert repo.get(doc["id"]) is None
    assert repo.list_all() == []


def test_data_notun_repo_diye_khulleo_thake(tmp_path):
    path = str(tmp_path / "app.db")
    DocumentRepo(path).add("a.pdf", "pdf", "h1")

    assert len(DocumentRepo(path).list_all()) == 1