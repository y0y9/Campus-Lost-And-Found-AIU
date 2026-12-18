import random
from datetime import datetime
from data_structure.bst import BinarySearchTree as BST
from models.missing_item_report import MissingItemReport
from services.user_service import user_exists

reports_tree = BST(key_attr="report_id")
VALID_STATUSES = {"open", "matched", "closed"}


def generate_report_id():
    while True:
        report_id = random.randint(100000, 999999)
        if reports_tree.search(report_id) is None:
            return report_id


def create_missing_report(
    user_id,
    description,
    category,
    location_lost,
    identifying_details,
    date_lost=None,
):
    if user_id is None or not user_exists(user_id):
        return None

    if date_lost is None:
        date_lost = datetime.now()

    report_id = generate_report_id()
    report = MissingItemReport(
        report_id=report_id,
        user_id=user_id,
        description=description,
        category=category,
        date_lost=date_lost,
        location_lost=location_lost,
        identifying_details=identifying_details,
        status="open",
    )

    inserted = reports_tree.insert(report)
    if not inserted:
        return None
    return report


def get_report(report_id):
    if report_id is None:
        return None
    return reports_tree.search(report_id)


def get_all_reports():
    return reports_tree.in_order()


def update_report_status(report_id, new_status):
    status = str(new_status).casefold()
    if status not in VALID_STATUSES:
        return False

    report = get_report(report_id)
    if report is None:
        return False

    report.status = status
    return True