from app.services.sources import select_sources


def make_chunk(text):
    return {"id": "x", "text": text, "metadata": {"filename": "c.xlsx"}}


GAMMA = make_chunk("Product Name: Gamma G7\nSKU: C303\nPrice: 12000 BDT")
DELTA = make_chunk("Product Name: Delta D9\nSKU: D404\nPrice: 3200 BDT")
BETA = make_chunk("Product Name: Beta B15\nSKU: B202\nPrice: 7500 BDT")


def test_shudhu_je_chunk_theke_uttor_ashe_seta_thake():
    answer = "The price of Gamma G7 is 12000 BDT."

    assert select_sources(answer, [DELTA, GAMMA, BETA]) == [GAMMA]


def test_duto_product_er_kotha_hole_dutoi_thake():
    answer = "Gamma G7 costs 12000 BDT and Delta D9 costs 3200 BDT."

    assert select_sources(answer, [GAMMA, DELTA, BETA]) == [GAMMA, DELTA]


def test_bengali_songkhya_o_milay():
    assert select_sources("দাম ৭৫০০ টাকা", [GAMMA, BETA]) == [BETA]


def test_comma_deya_songkhya_o_milay():
    assert select_sources("It costs 12,000 BDT.", [DELTA, GAMMA]) == [GAMMA]


def test_kono_chunk_na_mille_shob_chunk_ferot_dey():
    answer = "We offer a one year warranty on all products."

    assert select_sources(answer, [GAMMA, DELTA]) == [GAMMA, DELTA]