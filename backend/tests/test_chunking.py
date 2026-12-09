import pytest
from app.services.chunking import clean_text, chunk_text


def test_clean_text_extra_space_ar_newline_komay():
    raw = "Hello   world  \n\n\n\nBye  "
    assert clean_text(raw) == "Hello world\n\nBye"


def test_chunk_text_khali_text_e_khali_list():
    assert chunk_text("") == []


def test_chunk_text_chhoto_text_e_ekta_chunk():
    assert chunk_text("one two three", chunk_size=10, overlap=2) == ["one two three"]


def test_chunk_text_boro_text_overlap_shoho_bhage():
    text = " ".join(f"w{i}" for i in range(25))
    chunks = chunk_text(text, chunk_size=10, overlap=2)

    assert len(chunks) == 3
    assert all(len(c.split()) <= 10 for c in chunks)
    # prottek chunk er shuru, ager chunk er shesh 2 shobdo diye
    assert chunks[1].split()[:2] == chunks[0].split()[-2:]
    # shesh shobdo hariye jayni
    assert "w24" in chunks[-1].split()


def test_chunk_text_overlap_boro_hole_error():
    with pytest.raises(ValueError):
        chunk_text("a b c", chunk_size=5, overlap=5)