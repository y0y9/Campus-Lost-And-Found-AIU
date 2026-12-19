from data_structure.linked_list import LinkedList
from data_structure.bst import BinarySearchTree as BST
from models.item import Item
from datetime import datetime as dt 
import random
from algorithms.sort import *
from database.repositories.item_repository import delete_item_db,update_item_status_db,load_all_items,save_item

items_tree = BST()


def random_id_generator(items_tree):
    while True:
        id = random.randint(100000, 999999)
        if items_tree.search(id) is None:
            return id


def add_item(description , category , location_found , status="stored" , date_found=None):
    if date_found == None :
        date_found = dt.now()
    
    id = random_id_generator(items_tree)
    item = Item(item_id=id,description=description,
                category=category, location_found=location_found ,
                date_found=date_found, status=status)
    items_tree.insert(item)
    save_item(item)
    return item


def get_item(item_id):
    item = items_tree.search(key=item_id)
    if item == None :
        return None
    return item


def delete_item(item_id):
    if items_tree.delete(item_id):
        delete_item_db(item_id)
        return True
    return False

def get_all_items():
    all_items = items_tree.in_order()
    return all_items


# def get_items_by_date():
#     all_items = get_all_items()
#     all_items_sorted = merge_sort(all_items)
#     return all_items_sorted

def load_items_from_db():
    items_tree.clear() if hasattr(items_tree, "clear") else None
    for item in load_all_items():
        items_tree.insert(item)

def update_item_status(item_id,new_status):
    new_status = str(new_status).casefold()
    item: Item = get_item(item_id)
    if item is None or (new_status != "stored" and new_status != "claimed" and new_status != "disposed"):
        return False
    
    if new_status == "stored" or new_status == "claimed" or new_status == "disposed":
        item.status = new_status
        update_item_status_db(item_id, item.status)
        return True


def get_items_by_category(category):
    items_list = []
    category = category.casefold()
    all_items = items_tree.in_order()
    for item in all_items:
        if item.category.casefold() == category:
            items_list.append(item)
        else : 
            continue
    return items_list


def get_items_by_location(location:str):
    location = location.lower() 
    items_list = []
    all_items = items_tree.in_order()
    for item in all_items:
        if item.location_found.lower() == location :
            items_list.append(item)
        else:
            continue
    return items_list

def get_items_by_date(start_date=None, end_date=None):
    
    if start_date == None or end_date ==None:
        return None
    all_items = get_all_items()
    
    if start_date is None and end_date is None:
        return merge_sort(all_items)
    items_list = []
    for item in all_items:
        if start_date <= item.date_found <= end_date:
            items_list.append(item)
        else:
            continue
    return items_list


def get_items_by_description(keyword:str):
    all_items = items_tree.in_order()
    items = []
    for item in all_items:
        if keyword.lower() in item.description.lower():
            items.append(item)
    return items


def get_unresolved_items_sorted_by_category():
    all_items = get_all_items()

    items = []
    for item in all_items:
        if item.status == "stored":
            items.append(item)

    return merge_sort_category(items)