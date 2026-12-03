import pytest

from docqa import index
from docqa.loader import DocumentError, find_documents, read_pages

from conftest import DOCS


def test_pdf_is_read_page_by_page():
    pages = read_pages(DOCS / "employee_handbook.pdf")
    assert [number for number, _ in pages] == [1, 2, 3]
    assert "24 days of paid annual leave" in " ".join(pages[1][1].split())


def test_text_file_is_one_page():
    assert len(read_pages(DOCS / "it_security.txt")) == 1


def test_unsupported_files_are_ignored(tmp_path):
    (tmp_path / "notes.txt").write_text("Hello.", encoding="utf-8")
    (tmp_path / "photo.jpg").write_bytes(b"not text")
    assert [path.name for path in find_documents(tmp_path)] == ["notes.txt"]


def test_broken_pdf_raises_a_clear_error(tmp_path):
    broken = tmp_path / "broken.pdf"
    broken.write_bytes(b"this is not a PDF")
    with pytest.raises(DocumentError, match="Cannot read broken.pdf"):
        read_pages(broken)


def test_index_survives_a_save_and_load(chunks, tmp_path):
    file = tmp_path / "index.json"
    index.save_index(chunks, file)
    assert index.load_index(file) == chunks


def test_missing_index_says_what_to_do(tmp_path):
    with pytest.raises(index.IndexMissingError, match="python main.py index"):
        index.load_index(tmp_path / "nothing.json")


def test_words_drops_stop_words_and_trims_plurals():
    assert index.words("How many days of leave do I get?") == {"day", "leave"}


def test_best_chunk_comes_from_the_right_document_and_page(chunks):
    best = index.search("How many days of annual leave do I get?", chunks)[0][1]
    assert (best.source, best.page) == ("employee_handbook.pdf", 2)
    best = index.search("What is the hotel limit in metro cities?", chunks)[0][1]
    assert (best.source, best.page) == ("travel_policy.pdf", 2)


def test_unrelated_question_finds_nothing(chunks):
    assert index.search("Who won the cricket match yesterday?", chunks) == []
