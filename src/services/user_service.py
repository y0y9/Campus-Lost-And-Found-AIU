import random
from data_structure.bst import BinarySearchTree as BST
from models.user import User
from database.repositories.user_repository import load_all_users,save_user

users_tree = BST(key_attr="user_id")



def load_users_from_db():
    for user in load_all_users():
        users_tree.insert(user)

def generate_user_id():
    while True:
        user_id = random.randint(100000, 999999)
        if users_tree.search(user_id) is None:
            return user_id


def register_user(name, email, phone, role="student", user_id=None):
    if not name or not email:
        return None

    if user_id is None:
        user_id = generate_user_id()
    else:
        existing = users_tree.search(user_id)
        if existing is not None:
            return existing

    #creating user object (registration)
    user = User(
        user_id=user_id,
        name=name.strip(),
        email=email.strip(),
        phone=str(phone).strip(),
        role=role.strip().casefold(),
    )
    save_user(user)
    inserted = users_tree.insert(user)
    if not inserted:
        return None
    return user


def ensure_user(user_id, name="Campus User", email="", phone="", role="student"):
    if user_id is None:
        return None
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return None

    existing = users_tree.search(uid)
    if existing is not None:
        return existing

    fallback_email = email or f"user_{uid}@aiu.edu.eg"
    return register_user(name=name, email=fallback_email, phone=phone, role=role, user_id=uid)


def get_user(user_id):
    if user_id is None:
        return None
    return users_tree.search(user_id)


def user_exists(user_id):
    return get_user(user_id) is not None


def get_all_users():
    return users_tree.in_order()