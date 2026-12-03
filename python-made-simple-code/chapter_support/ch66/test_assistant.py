import openai
import pytest

from assistant import DONT_KNOW, answer, find_relevant, load_sections


class FakeUsage:
    input_tokens = 150
    output_tokens = 20


class FakeResponse:
    usage = FakeUsage()

    def __init__(self, text):
        self.output_text = text


class FakeClient:
    def __init__(self, reply="You may return a book within 10 days.", error=None):
        self.reply = reply
        self.error = error
        self.calls = []
        self.responses = self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return FakeResponse(self.reply)


@pytest.fixture
def sections():
    return load_sections()


def test_return_question_finds_the_returns_section(sections):
    found = find_relevant("How many days do I have to return a book?", sections)
    assert found[0][1] == "Returns"


def test_unrelated_question_finds_nothing(sections):
    assert find_relevant("Who won the cricket match yesterday?", sections) == []


def test_unrelated_question_is_answered_without_calling_the_model(sections):
    client = FakeClient()
    result = answer("Who won the cricket match yesterday?", sections, client=client)
    assert result["answer"] == DONT_KNOW
    assert client.calls == []


def test_model_receives_only_the_relevant_sections(sections):
    client = FakeClient()
    result = answer("How many days do I have to return a book?", sections, client=client)
    prompt = client.calls[0]["input"]
    assert "within 10 days" in prompt
    assert "Opening hours" not in prompt
    assert result["sources"][0] == "Returns"


def test_service_failure_gives_a_polite_message(sections):
    client = FakeClient(error=openai.APIConnectionError("network down"))
    result = answer("Is delivery free?", sections, client=client)
    assert "unavailable" in result["answer"]
