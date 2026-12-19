import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from database.connection import init_db
from services.user_service import load_users_from_db
from services.item_services import load_items_from_db
from services.claim_services import load_claims_from_db
from services.missing_report_service import load_reports_from_db
from gui.app import CampusLostAndFoundApp


def bootstrap_app():
    init_db()
    load_users_from_db()
    load_items_from_db()
    load_claims_from_db()
    load_reports_from_db()


def main():
    bootstrap_app()
    app = CampusLostAndFoundApp()
    app.mainloop()


if __name__ == "__main__":
    main()