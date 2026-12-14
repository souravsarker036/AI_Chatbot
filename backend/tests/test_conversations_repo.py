import pytest

from app.db.conversations import ConversationRepo


@pytest.fixture
def repo(tmp_path):
    return ConversationRepo(str(tmp_path / "app.db"))


def test_create_random_id_ar_chhoto_title_dey(repo):
    conv = repo.create("x" * 100)

    assert len(conv["id"]) == 32
    assert len(conv["conversation_title"]) == 60
    assert conv["created_at"]


def test_message_krome_save_hoy_sources_shoho(repo):
    conv = repo.create("Hello")
    repo.add_message(conv["id"], "user", "Q?")
    repo.add_message(
        conv["id"], "assistant", "A", sources=[{"label": "f", "text": "t"}]
    )

    msgs = repo.get_messages(conv["id"])

    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[0]["sources"] is None
    assert msgs[1]["sources"] == [{"label": "f", "text": "t"}]


def test_list_notun_conversation_age(repo):
    repo.create("first")
    repo.create("second")

    assert [c["conversation_title"] for c in repo.list_all()] == ["second", "first"]


def test_get_na_thakle_None(repo):
    assert repo.get("nope") is None


def test_delete_conversation_ar_message_dutoi_muche(repo):
    conv = repo.create("a")
    repo.add_message(conv["id"], "user", "Q")

    repo.delete(conv["id"])

    assert repo.get(conv["id"]) is None
    assert repo.get_messages(conv["id"]) == []


def test_ekta_delete_korle_onnoter_message_thake(repo):
    a = repo.create("a")
    b = repo.create("b")
    repo.add_message(a["id"], "user", "A msg")
    repo.add_message(b["id"], "user", "B msg")

    repo.delete(a["id"])

    assert [m["content"] for m in repo.get_messages(b["id"])] == ["B msg"]