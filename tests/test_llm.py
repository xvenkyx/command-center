from types import SimpleNamespace

import pytest

from command_center import llm


def test_client_points_at_gateway_by_default(monkeypatch):
    monkeypatch.delenv("LITELLM_BASE_URL", raising=False)
    monkeypatch.delenv("LITELLM_MASTER_KEY", raising=False)
    client = llm.get_client()
    assert str(client.base_url).rstrip("/") == llm.DEFAULT_BASE_URL
    assert client.api_key == llm.DEFAULT_GATEWAY_KEY


def test_client_reads_gateway_settings_from_env(monkeypatch):
    monkeypatch.setenv("LITELLM_BASE_URL", "http://gateway.test:4000")
    monkeypatch.setenv("LITELLM_MASTER_KEY", "sk-test")
    client = llm.get_client()
    assert str(client.base_url).rstrip("/") == "http://gateway.test:4000"
    assert client.api_key == "sk-test"


class FakeMessages:
    def __init__(self, response):
        self.response = response
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self.response


def fake_client(content, stop_reason="end_turn"):
    response = SimpleNamespace(content=content, stop_reason=stop_reason)
    return SimpleNamespace(messages=FakeMessages(response))


def test_ask_returns_only_text_blocks():
    client = fake_client(
        [
            SimpleNamespace(type="thinking", thinking=""),
            SimpleNamespace(type="text", text="Hello"),
            SimpleNamespace(type="text", text=" there"),
        ]
    )
    assert llm.ask("hi", client=client) == "Hello there"


def test_ask_sends_alias_and_prompt():
    client = fake_client([SimpleNamespace(type="text", text="ok")])
    llm.ask("ping", model="local", client=client)
    call = client.messages.calls[0]
    assert call["model"] == "local"
    assert call["messages"] == [{"role": "user", "content": "ping"}]


def test_ask_raises_on_refusal():
    client = fake_client([], stop_reason="refusal")
    with pytest.raises(RuntimeError):
        llm.ask("hi", client=client)
