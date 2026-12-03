"""The things a library keeps: books and members."""

from datetime import date


class Book:
    def __init__(self, book_id: str, title: str, author: str) -> None:
        self.book_id = book_id
        self.title = title
        self.author = author
        self.borrower_id: str | None = None
        self.due_date: date | None = None

    @property
    def is_available(self) -> bool:
        return self.borrower_id is None

    def __repr__(self) -> str:
        return f"Book({self.book_id!r}, {self.title!r})"


class Member:
    def __init__(self, member_id: str, name: str) -> None:
        self.member_id = member_id
        self.name = name

    def __repr__(self) -> str:
        return f"Member({self.member_id!r}, {self.name!r})"
