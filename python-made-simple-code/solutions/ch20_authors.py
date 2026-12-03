books = [
    {"title": "Malgudi Days", "author": "R. K. Narayan"},
    {"title": "The God of Small Things", "author": "Arundhati Roy"},
    {"title": "Swami and Friends", "author": "R. K. Narayan"},
]

by_author = {}
for book in books:
    author = book["author"]
    if author not in by_author:
        by_author[author] = []
    by_author[author].append(book["title"])

for author, titles in by_author.items():
    print(author, "->", titles)
