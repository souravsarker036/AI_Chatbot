import httpx
import pytest

from app.services.llm_service import LLMError, generate_answer


def no_sleep(seconds):
    """Test e asol opekkha na kore sathe sathe ferot dey."""


class FakeResponse:
    def __init__(self, status_code=200, data=None):
        self.status_code = status_code
        self._data = data if data is not None else {}

    def json(self):
        return self._data


def ok_response(text):
    return FakeResponse(200, {"choices": [{"message": {"content": text}}]})


def test_shothik_request_pathay_ar_uttor_dey():
    seen = {}

    def fake_post(url, headers, json, timeout):
        seen.update(url=url, headers=headers, json=json)
        return ok_response("  Price is 5000 BDT  ")

    messages = [{"role": "user", "content": "hi"}]
    answer = generate_answer(
        messages, api_key="test-key", model="test-model", post=fake_post
    )

    assert answer == "Price is 5000 BDT"
    assert seen["url"] == "https://openrouter.ai/api/v1/chat/completions"
    assert seen["headers"]["Authorization"] == "Bearer test-key"
    assert seen["json"] == {"model": "test-model", "messages": messages}


def test_api_key_na_thakle_LLMError(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    with pytest.raises(LLMError):
        generate_answer([], post=lambda *a, **k: ok_response("x"))


def test_ulta_palta_response_dile_LLMError():
    def fake_post(url, headers, json, timeout):
        return FakeResponse(200, {"oops": True})

    with pytest.raises(LLMError):
        generate_answer([], api_key="k", model="m", post=fake_post)


def test_key_vul_hole_retry_na_kore_sathe_sathe_LLMError():
    calls = []

    def fake_post(url, headers, json, timeout):
        calls.append(1)
        return FakeResponse(401)

    with pytest.raises(LLMError):
        generate_answer(
            [], api_key="k", model="m", post=fake_post, sleep=no_sleep
        )

    assert len(calls) == 1


def test_bar_bar_rate_limit_hole_retry_shesh_hole_LLMError():
    calls = []

    def fake_post(url, headers, json, timeout):
        calls.append(1)
        return FakeResponse(429)

    with pytest.raises(LLMError):
        generate_answer(
            [], api_key="k", model="m", post=fake_post, sleep=no_sleep
        )

    assert len(calls) == 3


def test_network_bar_bar_fail_korle_LLMError():
    def fake_post(url, headers, json, timeout):
        raise httpx.ConnectError("no internet")

    with pytest.raises(LLMError):
        generate_answer(
            [], api_key="k", model="m", post=fake_post, sleep=no_sleep
        )


def test_network_ekbar_fail_korle_abar_chesta_kore():
    calls = []

    def flaky_post(url, headers, json, timeout):
        calls.append(1)
        if len(calls) == 1:
            raise httpx.ConnectError("blip")
        return ok_response("done")

    answer = generate_answer(
        [], api_key="k", model="m", post=flaky_post, sleep=no_sleep
    )

    assert answer == "done"
    assert len(calls) == 2


def test_rate_limit_ekbar_hole_abar_chesta_kore():
    calls = []

    def flaky_post(url, headers, json, timeout):
        calls.append(1)
        if len(calls) == 1:
            return FakeResponse(429)
        return ok_response("done")

    answer = generate_answer(
        [], api_key="k", model="m", post=flaky_post, sleep=no_sleep
    )

    assert answer == "done"
    assert len(calls) == 2