from database.connection import get_connection
from models.user import User


def save_user(user: User):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO users
            (user_id, name, email, phone, role)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user.user_id, user.name, user.email, user.phone, user.role),
        )
        conn.commit()


def load_all_users():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM users").fetchall()
    return [
        User(
            user_id=row["user_id"],
            name=row["name"],
            email=row["email"],
            phone=row["phone"],
            role=row["role"],
        )
        for row in rows
    ]