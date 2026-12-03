"""Every error the library can raise on purpose."""


class LibraryError(Exception):
    """Base class for all library errors."""


class NotFoundError(LibraryError):
    """A book or member with the given id does not exist."""


class BookUnavailableError(LibraryError):
    """The book is already on loan."""


class LoanLimitError(LibraryError):
    """The member already holds the maximum number of books."""


class NotOnLoanError(LibraryError):
    """An attempt to return a book that is not on loan."""


class DuplicateError(LibraryError):
    """A book or member with this id already exists."""
