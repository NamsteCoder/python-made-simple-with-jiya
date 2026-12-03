import openai
import pytest

from llm import LLMError, ask_llm


class FakeUsage:
    input_tokens = 12
    output_tokens = 9


class FakeResponse:
    usage = FakeUsage()

    def __init__(self, text):
        self.output_text = text


class FakeClient:
    """Stands in for the real client. It records what it was asked."""

    def __init__(self, reply="Paris is the capital of France.", error=None):
        self.reply = reply
        self.error = error
        self.calls = []
        self.responses = self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return FakeResponse(self.reply)


def test_returns_the_text_of_the_reply():
    client = FakeClient(reply="  Paris is the capital of France.  ")
    assert ask_llm("Capital of France?", client=client) == "Paris is the capital of France."


def test_sends_prompt_and_instructions():
    client = FakeClient()
    ask_llm("Capital of France?", instructions="Answer in one word.", client=client)
    sent = client.calls[0]
    assert sent["input"] == "Capital of France?"
    assert sent["instructions"] == "Answer in one word."


def test_empty_prompt_is_refused_without_calling_the_service():
    client = FakeClient()
    with pytest.raises(LLMError):
        ask_llm("   ", client=client)
    assert client.calls == []


def test_long_prompt_is_refused():
    with pytest.raises(LLMError):
        ask_llm("x" * 5000, client=FakeClient())


def test_empty_answer_is_an_error():
    with pytest.raises(LLMError):
        ask_llm("Hello", client=FakeClient(reply="   "))
