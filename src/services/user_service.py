import random
from data_structure.bst import BinarySearchTree as BST
from models.user import User

users_tree = BST(key_attr="user_id")


def generate_user_id():
    while True:
        user_id = random.randint(100000, 999999)
        if users_tree.search(user_id) is None:
            return user_id


def register_user(name, email, phone, role="student"):
    if not name or not email:
        return None

    user_id = generate_user_id()
    #creating user object (registration)
    user = User(
        user_id=user_id,
        name=name.strip(),
        email=email.strip(),
        phone=str(phone).strip(),
        role=role.strip().casefold(),
    )

    inserted = users_tree.insert(user)
    if not inserted:
        return None
    return user


def get_user(user_id):
    if user_id is None:
        return None
    return users_tree.search(user_id)


def user_exists(user_id):
    return get_user(user_id) is not None


def get_all_users():
    return users_tree.in_order()