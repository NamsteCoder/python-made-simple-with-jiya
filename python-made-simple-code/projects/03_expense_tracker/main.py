"""Entry point of the expense tracker. Run:  python main.py"""

import logging

from tracker import cli


def main() -> None:
    logging.basicConfig(
        filename="tracker.log",
        level=logging.INFO,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        encoding="utf-8",
    )
    logging.getLogger(__name__).info("Application started")
    cli.run()


if __name__ == "__main__":
    main()
