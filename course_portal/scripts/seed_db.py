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
from app.services.seed_service import seed_sample_data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed sample data for the course portal.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop all tables, recreate them, then seed fresh sample data.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    app = create_app()

    with app.app_context():
        if args.reset:
            db.drop_all()
            db.create_all()
            print("[OK] Database reset complete")
        else:
            db.create_all()

        seed_sample_data()
        print("[OK] Sample data seeded")


if __name__ == "__main__":
    main()
