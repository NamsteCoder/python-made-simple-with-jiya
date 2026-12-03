from datetime import date, timedelta

import pytest

from library.core import FINE_PER_DAY, LOAN_DAYS, MAX_LOANS, Library
from library.errors import (
    BookUnavailableError,
    DuplicateError,
    LoanLimitError,
    NotFoundError,
    NotOnLoanError,
)

TODAY = date(2026, 12, 1)


@pytest.fixture
def library():
    """A library with four books and two members."""
    lib = Library()
    lib.add_book("B1", "Python for Everyone", "Asha Rao")
    lib.add_book("B2", "The Data Detective", "Ravi Menon")
    lib.add_book("B3", "Mountains of India", "John Mathew")
    lib.add_book("B4", "Stories for Children", "Asha Rao")
    lib.add_member("M1", "Meera Nair")
    lib.add_member("M2", "Zoya Khan")
    return lib


def test_new_book_is_available(library):
    assert library.get_book("B1").is_available


def test_lending_sets_borrower_and_due_date(library):
    due = library.lend("B1", "M1", TODAY)
    book = library.get_book("B1")
    assert due == date(2026, 12, 15)
    assert book.borrower_id == "M1"
    assert not book.is_available


def test_cannot_lend_a_book_twice(library):
    library.lend("B1", "M1", TODAY)
    with pytest.raises(BookUnavailableError):
        library.lend("B1", "M2", TODAY)


def test_member_cannot_exceed_the_loan_limit(library):
    for book_id in ["B1", "B2", "B3"]:
        library.lend(book_id, "M1", TODAY)
    assert len(library.books_held_by("M1")) == MAX_LOANS
    with pytest.raises(LoanLimitError):
        library.lend("B4", "M1", TODAY)
    assert library.get_book("B4").is_available


@pytest.mark.parametrize(
    "book_id, member_id",
    [("B9", "M1"), ("B1", "M9")],
)
def test_unknown_book_or_member_is_reported(library, book_id, member_id):
    with pytest.raises(NotFoundError):
        library.lend(book_id, member_id, TODAY)


@pytest.mark.parametrize(
    "days_kept, expected_fine",
    [
        (1, 0),
        (LOAN_DAYS, 0),
        (LOAN_DAYS + 1, FINE_PER_DAY),
        (LOAN_DAYS + 10, 10 * FINE_PER_DAY),
    ],
)
def test_fine_depends_on_days_late(library, days_kept, expected_fine):
    library.lend("B1", "M1", TODAY)
    returned_on = TODAY + timedelta(days=days_kept)
    assert library.return_book("B1", returned_on) == expected_fine


def test_returned_book_can_be_lent_again(library):
    library.lend("B1", "M1", TODAY)
    library.return_book("B1", TODAY)
    library.lend("B1", "M2", TODAY)
    assert library.get_book("B1").borrower_id == "M2"


def test_cannot_return_a_book_that_is_not_on_loan(library):
    with pytest.raises(NotOnLoanError):
        library.return_book("B1", TODAY)


def test_duplicate_ids_are_refused(library):
    with pytest.raises(DuplicateError):
        library.add_book("B1", "Another Book", "Someone")
    with pytest.raises(DuplicateError):
        library.add_member("M1", "Someone Else")


def test_search_matches_title_or_author_ignoring_case(library):
    assert [book.book_id for book in library.search("asha")] == ["B1", "B4"]
    assert [book.book_id for book in library.search("DATA")] == ["B2"]
    assert library.search("cricket") == []


def test_overdue_lists_only_late_books_oldest_first(library):
    library.lend("B1", "M1", date(2026, 11, 1))
    library.lend("B2", "M1", date(2026, 11, 10))
    library.lend("B3", "M2", date(2026, 11, 28))
    late = library.overdue(TODAY)
    assert [book.book_id for book in late] == ["B1", "B2"]
