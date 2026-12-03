from docqa.chunker import Chunk, chunk_pages, split_text

TEXT = "One is short. Two is short. Three is short. Four is short."


def test_short_text_is_one_piece():
    assert split_text(TEXT, size=500) == [TEXT]


def test_long_text_is_split_on_sentence_ends():
    pieces = split_text(TEXT, size=30)
    assert pieces[0] == "One is short. Two is short."
    assert all(piece.endswith(".") for piece in pieces)


def test_each_piece_starts_with_the_last_sentence_of_the_one_before():
    pieces = split_text(TEXT, size=30)
    assert pieces[1].startswith("Two is short.")
    assert pieces[2].startswith("Three is short.")


def test_untidy_spacing_is_cleaned():
    assert split_text("Line one\n\n   continues   here.") == ["Line one continues here."]


def test_chunks_remember_file_and_page():
    chunks = chunk_pages("a.pdf", [(1, "First page."), (2, "Second page.")])
    assert chunks == [Chunk("a.pdf", 1, "First page."), Chunk("a.pdf", 2, "Second page.")]
