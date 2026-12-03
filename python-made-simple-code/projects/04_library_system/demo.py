"""A short tour of the library, without a menu."""

from datetime import date

from library.core import Library
from library.errors import LibraryError

lib = Library()
lib.add_book("B1", "Python for Everyone", "Asha Rao")
lib.add_book("B2", "The Data Detective", "Ravi Menon")
lib.add_member("M1", "Meera Nair")
lib.add_member("M2", "Zoya Khan")

print("Due back:", lib.lend("B1", "M1", date(2026, 12, 1)))
print("Meera holds:", lib.books_held_by("M1"))

attempts = [
    ("lend B1 to Zoya", lambda: lib.lend("B1", "M2", date(2026, 12, 2))),
    ("lend B7 to Zoya", lambda: lib.lend("B7", "M2", date(2026, 12, 2))),
    ("return B2", lambda: lib.return_book("B2", date(2026, 12, 2))),
]
for label, action in attempts:
    try:
        action()
    except LibraryError as error:
        print(f"{label}: {type(error).__name__}: {error}")

print("Overdue on 20 Dec:", lib.overdue(date(2026, 12, 20)))
print("Fine on 20 Dec: Rs.", lib.return_book("B1", date(2026, 12, 20)))
print("Available again:", lib.get_book("B1").is_available)
