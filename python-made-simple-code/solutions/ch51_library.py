import sqlite3

SCHEMA = """
CREATE TABLE members (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL
);
CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES members (id),
    book_id INTEGER NOT NULL REFERENCES books (id),
    loaned_on TEXT NOT NULL
);
INSERT INTO members (name) VALUES ('Asha'), ('Ravi'), ('Meera'), ('John');
INSERT INTO books (title) VALUES
    ('Malgudi Days'), ('Wings of Fire'), ('The Guide'),
    ('Train to Pakistan'), ('Gitanjali');
INSERT INTO loans (member_id, book_id, loaned_on) VALUES
    (1, 1, '2026-01-05'), (1, 2, '2026-01-12'), (2, 3, '2026-01-12'),
    (2, 1, '2026-02-01'), (3, 5, '2026-02-03'), (1, 4, '2026-02-10');
"""

BORROWED = """
SELECT members.name, books.title
FROM loans
JOIN members ON members.id = loans.member_id
JOIN books ON books.id = loans.book_id
ORDER BY members.name, books.title
"""

NEVER_BORROWED = """
SELECT members.name
FROM members
LEFT JOIN loans ON loans.member_id = members.id
WHERE loans.id IS NULL
"""

connection = sqlite3.connect(":memory:")
connection.executescript(SCHEMA)
for name, title in connection.execute(BORROWED):
    print(f"{name:<6} {title}")
print("Never borrowed:", [row[0] for row in connection.execute(NEVER_BORROWED)])
connection.close()
