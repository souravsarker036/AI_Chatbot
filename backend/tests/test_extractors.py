import pymupdf
from app.services.extractors import extract_pdf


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