from datetime import datetime
from database.connection import get_connection
from models.missing_item_report import MissingItemReport


def _serialize_dt(value):
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


def save_report(report):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO missing_reports
            (report_id, user_id, description, category, date_lost,
            location_lost, identifying_details, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                report.report_id,
                report.user_id,
                report.description,
                report.category,
                _serialize_dt(report.date_lost),
                report.location_lost,
                report.identifying_details,
                report.status,
            ),
        )
        conn.commit()


def update_report_status_db(report_id: int, status: str):
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE missing_reports SET status = ? WHERE report_id = ?",
            (status, report_id),
        )
        conn.commit()
        return cur.rowcount > 0


def load_all_reports():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM missing_reports").fetchall()
    
    reports = []
    
    for row in rows:
        date_val = row["date_lost"]
        try:
            date_val = datetime.fromisoformat(date_val)
        except (TypeError, ValueError):
            pass
        reports.append(
            MissingItemReport(
                report_id=row["report_id"],
                user_id=row["user_id"],
                description=row["description"],
                category=row["category"],
                date_lost=date_val,
                location_lost=row["location_lost"],
                identifying_details=row["identifying_details"],
                status=row["status"],
            )
        )
    return reports