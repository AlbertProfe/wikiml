class Node:
    def __init__(self, value, left_child=None, right_child=None):
        self.value = value
        self.left_child = left_child
        self.right_child = right_child


tree = Node(2)
tree.left_child = Node(3)
tree.left_child.left_child = Node(5)
tree.left_child.right_child = Node(8)
tree.right_child = Node(4)
tree.right_child.right_child = Node(11)


def print_nodes(root):
    print(root.value)
    if root.left_child is not None:
        print_nodes(root.left_child)
    if root.right_child is not None:
        print_nodes(root.right_child)


def sum_of_nodes(root):
    node_sum = root.value
    if root.left_child is not None:
        node_sum += sum_of_nodes(root.left_child)
    if root.right_child is not None:
        node_sum += sum_of_nodes(root.right_child)
    return node_sum


print_nodes(tree)
print("sum:", sum_of_nodes(tree))
