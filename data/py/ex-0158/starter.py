class Node:
    def __init__(self, value, left_child=None, right_child=None):
        self.value = value
        self.left_child = left_child
        self.right_child = right_child


#        5
#      /   \
#     3     8
#    / \   / \
#   1   4 7   10
tree = Node(
    5,
    Node(3, Node(1), Node(4)),
    Node(8, Node(7), Node(10)),
)


def find_node(root, value):
    if root is None:
        return False
    if value == root.value:
        return True
    if value > root.value:
        return find_node(root.right_child, value)
    return find_node(root.left_child, value)


for value in [4, 10, 6, 0]:
    print(value, find_node(tree, value))
