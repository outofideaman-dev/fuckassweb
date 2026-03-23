from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv

load_dotenv(PROJECT_ROOT / ".env")

from app import create_app
from app.extensions import db


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize the SQLite database.")
    parser.add_argument(
        "--drop",
        action="store_true",
        help="Drop all existing tables before creating them again.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    app = create_app()

    with app.app_context():
        if args.drop:
            db.drop_all()
            print("[OK] Dropped all tables")

        db.create_all()
        print(f"[OK] Database initialized: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print("[OK] Main content items + regulation items schema is ready")


if __name__ == "__main__":
    main()
