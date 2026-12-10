from app.services.prompt import NOT_FOUND_MESSAGE, build_messages, source_label


def make_chunk(text, **meta):
    return {"id": "1-0", "text": text, "metadata": {"filename": "catalog.xlsx", **meta}}


def test_source_label_excel_sheet_shoho():
    meta = {"filename": "catalog.xlsx", "sheet_name": "Products"}
    assert source_label(meta) == "catalog.xlsx, sheet Products"


def test_source_label_pdf_page_shoho():
    assert source_label({"filename": "about.pdf", "page_number": 3}) == "about.pdf, page 3"


def test_source_label_shudhu_filename():
    assert source_label({"filename": "policy.docx"}) == "policy.docx"


def test_messages_e_rules_context_ar_proshno_thake():
    chunks = [make_chunk("Name: Alpha\nPrice: 5000", sheet_name="Products")]

    messages = build_messages("Alpha er dam koto?", chunks)

    assert messages[0]["role"] == "system"
    assert NOT_FOUND_MESSAGE in messages[0]["content"]
    assert messages[-1]["role"] == "user"
    assert "Price: 5000" in messages[-1]["content"]
    assert "catalog.xlsx, sheet Products" in messages[-1]["content"]
    assert "Alpha er dam koto?" in messages[-1]["content"]


def test_history_proshner_age_ashe():
    history = [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello"},
    ]

    messages = build_messages("Q?", [], history=history)

    assert [m["role"] for m in messages] == ["system", "user", "assistant", "user"]


def test_history_shesh_6_ta_message_e_shimito():
    history = [{"role": "user", "content": f"m{i}"} for i in range(10)]

    messages = build_messages("Q?", [], history=history)

    assert len(messages) == 1 + 6 + 1