from datetime import datetime
from database.connection import get_connection
from models.item import Item


def _serialize_dt(value):
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)


def save_item(item: Item):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO items
            (item_id, description, category, date_found, location_found, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                item.item_id,
                item.description,
                item.category,
                _serialize_dt(item.date_found),
                item.location_found,
                item.status,
            ),
        )
        conn.commit()


def update_item_status_db(item_id: int, status: str):
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE items SET status = ? WHERE item_id = ?",
            (status, item_id),
        )
        conn.commit()
        return cur.rowcount > 0


def delete_item_db(item_id: int):
    with get_connection() as conn:
        cur = conn.execute(
            "DELETE FROM items WHERE item_id = ?",
            (item_id,),
        )
        conn.commit()
        return cur.rowcount > 0


def load_all_items():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM items").fetchall()

    items = []
    for row in rows:
        date_val = row["date_found"]
        try:
            date_val = datetime.fromisoformat(date_val)
        except (TypeError, ValueError):
            pass

        items.append(
            Item(
                item_id=row["item_id"],
                description=row["description"],
                category=row["category"],
                date_found=date_val,
                location_found=row["location_found"],
                status=row["status"],
            )
        )
    return items