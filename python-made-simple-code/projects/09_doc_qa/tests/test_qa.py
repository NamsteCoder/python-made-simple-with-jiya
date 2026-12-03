import openai

from docqa import qa

LEAVE = "How many days of annual leave do I get?"


def test_unrelated_question_never_reaches_the_model(chunks, fake_client):
    client = fake_client()
    result = qa.answer("Who won the cricket match yesterday?", chunks, client=client)
    assert result.text == qa.DONT_KNOW
    assert client.calls == []


def test_prompt_holds_numbered_sources_with_file_and_page(chunks, fake_client):
    client = fake_client()
    qa.answer(LEAVE, chunks, client=client)
    prompt = client.calls[0]["input"]
    assert prompt.startswith("SOURCES:\n[1] (employee_handbook.pdf, page 2)")
    assert prompt.endswith("QUESTION:\n" + LEAVE)
    assert "hotel limit" not in prompt


def test_answer_reports_which_sources_were_cited(chunks, fake_client):
    result = qa.answer(LEAVE, chunks, client=fake_client())
    assert result.cited == [1]
    assert result.is_grounded
    assert result.sources[0].page == 2


def test_citation_of_a_source_that_does_not_exist_is_ignored(chunks, fake_client):
    result = qa.answer(LEAVE, chunks, client=fake_client(reply="You get 30 days [7]."))
    assert result.cited == []
    assert not result.is_grounded


def test_model_saying_it_does_not_know_gives_no_sources(chunks, fake_client):
    result = qa.answer(LEAVE, chunks, client=fake_client(reply=qa.DONT_KNOW))
    assert result.text == qa.DONT_KNOW
    assert result.sources == []


def test_service_failure_gives_a_polite_message(chunks, fake_client):
    client = fake_client(error=openai.APIConnectionError("network down"))
    assert qa.answer(LEAVE, chunks, client=client).text == qa.UNAVAILABLE
