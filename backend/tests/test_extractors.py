import pymupdf
from docx import Document
from openpyxl import Workbook

from app.services.extractors import extract_pdf, extract_docx, extract_excel


def make_pdf(path, pages):
    """Test er jonno chhoto PDF banay. Prottek item = ekta page er text."""
    doc = pymupdf.open()
    for text in pages:
        page = doc.new_page()
        if text:
            page.insert_text((72, 72), text)
    doc.save(str(path))
    doc.close()


def test_extract_pdf_page_number_shoho_text_dey(tmp_path):
    pdf = tmp_path / "sample.pdf"
    make_pdf(pdf, ["Product A costs 5000 BDT", "", "Product B costs 7000 BDT"])

    result = extract_pdf(str(pdf))

    # majher khali page ta skip hobe
    assert len(result) == 2
    assert result[0]["page"] == 1
    assert "Product A" in result[0]["text"]
    # khali page skip holeo asol page number (3) thik thake
    assert result[1]["page"] == 3
    assert "Product B" in result[1]["text"]


def make_docx(path):
    doc = Document()
    doc.add_paragraph("About our company")
    table = doc.add_table(rows=3, cols=2)
    table.rows[0].cells[0].text = "Product"
    table.rows[0].cells[1].text = "Price"
    table.rows[1].cells[0].text = "Product A"
    table.rows[1].cells[1].text = "5000 BDT"
    table.rows[2].cells[0].text = "Product B"
    table.rows[2].cells[1].text = "7000 BDT"
    doc.add_paragraph("Contact us anytime")
    doc.save(str(path))


def test_extract_docx_paragraph_ar_table_shothik_krome_dey(tmp_path):
    path = tmp_path / "sample.docx"
    make_docx(path)

    blocks = extract_docx(str(path))

    assert [b["kind"] for b in blocks] == ["paragraph", "table", "paragraph"]
    assert blocks[0]["text"] == "About our company"
    # table er column heading ar value ek sathe thake
    assert "Product: Product A, Price: 5000 BDT" in blocks[1]["text"]
    assert "Product: Product B, Price: 7000 BDT" in blocks[1]["text"]
    assert blocks[2]["text"] == "Contact us anytime"


def make_xlsx(path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append(["Product Name", "SKU", "Price"])
    ws.append(["Product A", "A101", 5000])
    ws.append([None, None, None])
    ws.append(["Product B", "B202", None])
    ws2 = wb.create_sheet("Offices")
    ws2.append(["City", "Phone"])
    ws2.append(["Dhaka", "0123"])
    wb.save(str(path))


def test_extract_excel_prottek_row_ekta_sompurno_record(tmp_path):
    path = tmp_path / "sample.xlsx"
    make_xlsx(path)

    records = extract_excel(str(path))

    # khali row skip hobe, 2ta sheet theke mot 3ta record
    assert len(records) == 3

    a = records[0]
    assert a["sheet"] == "Products"
    assert a["row"] == 2
    assert "Product Name: Product A" in a["text"]
    assert "SKU: A101" in a["text"]
    assert "Price: 5000" in a["text"]

    # khali cell er heading ashbe na
    b = records[1]
    assert b["row"] == 4
    assert "Product Name: Product B" in b["text"]
    assert "Price" not in b["text"]

    # sheet er naam thake
    assert records[2]["sheet"] == "Offices"
    assert "City: Dhaka" in records[2]["text"]