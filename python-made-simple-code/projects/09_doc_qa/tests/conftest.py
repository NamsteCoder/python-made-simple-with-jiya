from pathlib import Path

import pytest

from docqa.index import build_index

DOCS = Path(__file__).resolve().parent.parent / "docs"


class FakeUsage:
    input_tokens = 400
    output_tokens = 30


class FakeResponse:
    usage = FakeUsage()

    def __init__(self, text):
        self.output_text = text


class FakeClient:
    """Stands in for the OpenAI client. It records calls and costs nothing."""

    def __init__(self, reply="Every employee receives 24 days [1].", error=None):
        self.reply = reply
        self.error = error
        self.calls = []
        self.responses = self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return FakeResponse(self.reply)


@pytest.fixture(scope="session")
def chunks():
    return build_index(DOCS)


@pytest.fixture
def fake_client():
    return FakeClient
