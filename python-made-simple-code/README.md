# Python Made Simple with Jiya: the code

Code that accompanies the book.

    projects/          the ten projects of Part 9, one folder each
    chapter_support/   helper files that Chapters 55, 62, 64, 65 and 66 ask you to download
    solutions/         the thirty selected solutions from the back of the book

## Running a project

    cd projects/04_library_system
    python -m venv .venv
    (activate it: see Chapter 42)
    pip install -r requirements.txt     (only where the folder has one)
    python -m pytest                    (where the folder has tests)

Projects 1 to 3 need nothing beyond Python itself.
Projects 8 and 10 need a `.env` file: copy `.env.example` to `.env` and set the secret key.
Project 9 needs an OpenAI API key in `.env`.

Written and tested with Python 3.13.
