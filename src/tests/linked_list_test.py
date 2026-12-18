from src.data_structure.linked_list import *
'''
    skip this file its just test
    run if you want to check
'''
test_list = LinkedList()

test_list.insert_beginning(10)
test_list.insert_beginning(20)
print(test_list)
test_list.insert_end(30)
print(test_list)
test_list.insert(60,1)
print(test_list.size())

print(test_list)
test_list.delete(60)
print(test_list)
print(test_list.size())

print(test_list.search(30))

print(test_list.is_empty())
print(test_list.size())

test_list.clear()
print(test_list)