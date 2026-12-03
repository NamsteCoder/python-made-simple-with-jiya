"""Create a tiny practice website in the folder 'practice_site'."""

from pathlib import Path

BOOKS = [
    ("Python for Everyone", "Asha Rao", 499, "In stock"),
    ("The Data Detective", "Ravi Menon", 650, "In stock"),
    ("Cooking with Spices", "Meera Nair", 350, "Out of stock"),
    ("Mountains of India", "John Mathew", 899, "In stock"),
    ("Stories for Children", "Asha Rao", 250, "In stock"),
    ("The Night Train", "Zoya Khan", 420, "Out of stock"),
]
PAGE = """<!DOCTYPE html>
<html>
<head><title>Jiya's Book Corner - Page {number}</title></head>
<body>
  <h1>Jiya's Book Corner</h1>
  <p class="intro">Practice shop for learning. Nothing here is for sale.</p>
  <div id="catalogue">
{cards}
  </div>
  {next_link}
</body>
</html>
"""
CARD = """    <div class="book">
      <h2 class="title"><a href="/books/{book_id}.html">{title}</a></h2>
      <p class="author">{author}</p>
      <p class="price">Rs. {price}</p>
      <span class="stock">{stock}</span>
    </div>"""

site = Path("practice_site")
(site / "private").mkdir(parents=True, exist_ok=True)

for number, start in [(1, 0), (2, 3)]:
    cards = "\n".join(
        CARD.format(book_id=start + i + 1, title=t, author=a, price=p, stock=s)
        for i, (t, a, p, s) in enumerate(BOOKS[start : start + 3])
    )
    next_link = '<a class="next" href="/page2.html">Next page</a>' if number == 1 else ""
    name = "index.html" if number == 1 else "page2.html"
    (site / name).write_text(
        PAGE.format(number=number, cards=cards, next_link=next_link), encoding="utf-8"
    )

(site / "robots.txt").write_text(
    "User-agent: *\nDisallow: /private/\nCrawl-delay: 1\n", encoding="utf-8"
)
(site / "private" / "accounts.html").write_text("<p>Staff only</p>", encoding="utf-8")
print("Practice site created in", site)
