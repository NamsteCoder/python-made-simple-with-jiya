"""Document Q&A: ask questions about a folder of your own documents.

    python main.py index docs
    python main.py search "How many days of annual leave do I get?"
    python main.py ask "How many days of annual leave do I get?"
    python main.py chat
"""

import argparse
import logging
from pathlib import Path

from dotenv import load_dotenv

from docqa import index, qa
from docqa.loader import DocumentError


def parse_args(arguments: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ask questions about your documents.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("index", help="read a folder of documents").add_argument("folder", type=Path)
    commands.add_parser("search", help="show what would be sent, without calling the model").add_argument("question")
    commands.add_parser("ask", help="ask one question").add_argument("question")
    commands.add_parser("chat", help="ask several questions")
    return parser.parse_args(arguments)


def show_answer(result: qa.Answer) -> None:
    print(result.text)
    if not result.sources:
        return
    if not result.is_grounded:
        print("\nWARNING: the answer cites none of the sources. Check it yourself.")
    print("\nSources:")
    for number, chunk in enumerate(result.sources, start=1):
        mark = "*" if number in result.cited else " "
        print(f" {mark}[{number}] {chunk.source}, page {chunk.page}")


def run(args: argparse.Namespace) -> int:
    if args.command == "index":
        chunks = index.build_index(args.folder)
        index.save_index(chunks)
        documents = sorted({chunk.source for chunk in chunks})
        print(f"Indexed {len(documents)} documents as {len(chunks)} chunks.")
        for name in documents:
            count = sum(1 for chunk in chunks if chunk.source == name)
            print(f"  {name}: {count} chunks")
        return 0

    chunks = index.load_index()
    if args.command == "search":
        found = index.search(args.question, chunks)
        if not found:
            print("Nothing relevant found. The model would not be called.")
        for score, chunk in found:
            print(f"{score:5.2f}  {chunk.source}, page {chunk.page}: {chunk.text[:60]}...")
    elif args.command == "ask":
        show_answer(qa.answer(args.question, chunks))
    else:
        print("Ask about your documents. Press Enter on an empty line to quit.")
        while True:
            question = input("\nQuestion: ").strip()
            if not question:
                break
            show_answer(qa.answer(question, chunks))
    return 0


def main() -> int:
    load_dotenv()
    logging.basicConfig(filename="docqa.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s")
    try:
        return run(parse_args())
    except (DocumentError, index.IndexMissingError) as error:
        print(f"Error: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
