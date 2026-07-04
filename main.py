"""
main.py

Entry point of the Professional Network Scanner.
"""

from utils.logger import setup_logger
from ui.main_window import MainWindow


def main() -> None:

    logger = setup_logger()

    logger.info("=" * 50)
    logger.info("Professional Network Scanner Started")
    logger.info("=" * 50)

    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()