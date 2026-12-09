import pymupdf
import pytest
from openpyxl import Workbook

from app.services.ingestion import ingest_document
from app.services.vector_store import VectorStore


class FakeEmbedder:
    """Asol model er bodole nokol, test dhimi na korar jonno."""

    def embed_passages(self, texts):
        return [[1.0, 0.0] for _ in texts]


@pytest.fixture
def store(tmp_path):
    return VectorStore(path=str(tmp_path / "chroma"))


def make_xlsx(path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append(["Product Name", "SKU", "Price"])
    ws.append(["Product A", "A101", 5000])
    ws.append(["Product B", "B202", 7000])
    wb.save(str(path))


def make_pdf(path):
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Product A costs 5000 BDT")
    doc.save(str(path))
    doc.close()


def test_excel_prottek_row_ekta_chunk_hoye_chroma_te_jay(tmp_path, store):
    path = tmp_path / "catalog.xlsx"
    make_xlsx(path)

    count = ingest_document(str(path), "catalog.xlsx", "xlsx", 1, FakeEmbedder(), store)

    assert count == 2
    results = store.search([1.0, 0.0], top_k=5)
    assert len(results) == 2
    assert "SKU: A101" in " ".join(r["text"] for r in results)

    meta = results[0]["metadata"]
    assert meta["filename"] == "catalog.xlsx"
    assert meta["file_type"] == "xlsx"
    assert meta["document_id"] == 1
    assert meta["sheet_name"] == "Products"


def test_pdf_chunk_e_page_number_thake(tmp_path, store):
    path = tmp_path / "about.pdf"
    make_pdf(path)

    count = ingest_document(str(path), "about.pdf", "pdf", 2, FakeEmbedder(), store)

    assert count == 1
    meta = store.search([1.0, 0.0], top_k=1)[0]["metadata"]
    assert meta["page_number"] == 1
    assert meta["filename"] == "about.pdf"


def test_abar_ingest_korle_purono_chunk_replace_hoy(tmp_path, store):
    path = tmp_path / "catalog.xlsx"
    make_xlsx(path)

    ingest_document(str(path), "catalog.xlsx", "xlsx", 1, FakeEmbedder(), store)
    ingest_document(str(path), "catalog.xlsx", "xlsx", 1, FakeEmbedder(), store)

    assert len(store.search([1.0, 0.0], top_k=10)) == 2


def test_unsupported_file_type_e_error(tmp_path, store):
    with pytest.raises(ValueError):
        ingest_document("x.txt", "x.txt", "txt", 3, FakeEmbedder(), store)