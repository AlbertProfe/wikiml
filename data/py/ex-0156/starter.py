def binary_search(target, item, left, right):
    """True if item is in target[left..right], False otherwise."""
    if left > right:
        return False

    centre = (left + right) // 2
    if target[centre] == item:
        return True
    if target[centre] < item:
        return binary_search(target, item, centre + 1, right)
    return binary_search(target, item, left, centre - 1)


target = [1, 2, 4, 5, 7, 8, 11, 13, 14, 18]
print(binary_search(target, 2, 0, len(target) - 1))
print(binary_search(target, 13, 0, len(target) - 1))
print(binary_search(target, 6, 0, len(target) - 1))
print(binary_search(target, 15, 0, len(target) - 1))
