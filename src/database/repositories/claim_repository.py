from datetime import datetime
from database.connection import get_connection
from models.claim import Claim


def _serialize_dt(value):
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


def save_claim(claim: Claim):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO claims
            (claim_id, item_id, user_id, claim_date, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                claim.claim_id,
                claim.item_id,
                claim.user_id,
                _serialize_dt(claim.claim_date),
                claim.status,
            ),
        )
        conn.commit()


def update_claim_status_db(claim_id: int, status: str):
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE claims SET status = ? WHERE claim_id = ?",
            (status, claim_id),
        )
        conn.commit()
        return cur.rowcount > 0


def load_all_claims():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM claims ORDER BY claim_id ASC"
        ).fetchall()

    claims = []
    for row in rows:
        date_val = row["claim_date"]
        try:
            date_val = datetime.fromisoformat(date_val)
        except (TypeError, ValueError):
            pass

        claims.append(
            Claim(
                claim_id=row["claim_id"],
                item_id=row["item_id"],
                user_id=row["user_id"],
                claim_date=date_val,
                status=row["status"],
            )
        )
    return claims


def save_history_event(event: dict):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO claim_history
            (claim_id, item_id, action, old_status, new_status, performed_by,
             timestamp, details, item_old_status, item_new_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event["claim_id"],
                event["item_id"],
                event["action"],
                event.get("old_status"),
                event.get("new_status"),
                event.get("performed_by"),
                _serialize_dt(event["timestamp"]),
                event.get("details"),
                event.get("item_old_status"),
                event.get("item_new_status"),
            ),
        )
        conn.commit()


def load_all_history():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM claim_history ORDER BY id ASC"
        ).fetchall()
        
    events = []
    for row in rows:
        ts = row["timestamp"]
        try:
            ts = datetime.fromisoformat(ts)
        except (TypeError, ValueError):
            pass
        
        events.append(
            {
                "claim_id": row["claim_id"],
                "item_id": row["item_id"],
                "action": row["action"],
                "old_status": row["old_status"],
                "new_status": row["new_status"],
                "performed_by": row["performed_by"],
                "timestamp": ts,
                "details": row["details"],
                "item_old_status": row["item_old_status"],
                "item_new_status": row["item_new_status"],
            }
        )
    return events