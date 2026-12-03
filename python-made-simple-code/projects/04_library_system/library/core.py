"""The Library class: all the rules of lending and returning."""

from datetime import date, timedelta

from .errors import (
    BookUnavailableError,
    DuplicateError,
    LoanLimitError,
    NotFoundError,
    NotOnLoanError,
)
from .models import Book, Member

LOAN_DAYS = 14
MAX_LOANS = 3
FINE_PER_DAY = 2


class Library:
    def __init__(self) -> None:
        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}

    # ----- adding and finding -----

    def add_book(self, book_id: str, title: str, author: str) -> Book:
        if book_id in self._books:
            raise DuplicateError(f"Book id {book_id} is already used")
        book = Book(book_id, title.strip(), author.strip())
        self._books[book_id] = book
        return book

    def add_member(self, member_id: str, name: str) -> Member:
        if member_id in self._members:
            raise DuplicateError(f"Member id {member_id} is already used")
        member = Member(member_id, name.strip())
        self._members[member_id] = member
        return member

    def get_book(self, book_id: str) -> Book:
        try:
            return self._books[book_id]
        except KeyError:
            raise NotFoundError(f"No book with id {book_id}") from None

    def get_member(self, member_id: str) -> Member:
        try:
            return self._members[member_id]
        except KeyError:
            raise NotFoundError(f"No member with id {member_id}") from None

    def search(self, text: str) -> list[Book]:
        """Return books whose title or author contains the text."""
        text = text.strip().lower()
        return [
            book
            for book in self._books.values()
            if text in book.title.lower() or text in book.author.lower()
        ]

    def books_held_by(self, member_id: str) -> list[Book]:
        self.get_member(member_id)
        return [book for book in self._books.values() if book.borrower_id == member_id]

    # ----- lending and returning -----

    def lend(self, book_id: str, member_id: str, today: date) -> date:
        """Lend a book. Return the date it is due back."""
        book = self.get_book(book_id)
        member = self.get_member(member_id)
        if not book.is_available:
            raise BookUnavailableError(f"'{book.title}' is already on loan")
        if len(self.books_held_by(member_id)) >= MAX_LOANS:
            raise LoanLimitError(f"{member.name} already has {MAX_LOANS} books")
        book.borrower_id = member_id
        book.due_date = today + timedelta(days=LOAN_DAYS)
        return book.due_date

    def return_book(self, book_id: str, today: date) -> int:
        """Take a book back. Return the fine in rupees (0 if on time)."""
        book = self.get_book(book_id)
        if book.is_available or book.due_date is None:
            raise NotOnLoanError(f"'{book.title}' is not on loan")
        days_late = (today - book.due_date).days
        book.borrower_id = None
        book.due_date = None
        return max(0, days_late) * FINE_PER_DAY

    def overdue(self, today: date) -> list[Book]:
        """Return the books that should have been returned before today."""
        late = [
            book
            for book in self._books.values()
            if book.due_date is not None and book.due_date < today
        ]
        return sorted(late, key=lambda book: book.due_date or today)
