def perform_operation(operation):
    return operation(10, 5)


def my_sum(a, b):
    return a + b


def my_product(a, b):
    return a * b


print(perform_operation(my_sum))
print(perform_operation(my_product))
print(perform_operation(lambda x, y: x - y))


def copy_lines(lines, criterion=lambda line: True):
    """Return the stripped lines that pass the criterion (default: all)."""
    return [line.strip() for line in lines if criterion(line.strip())]


text = ["Python is fun.", "", "Lists are mutable", "I like Python"]
print(copy_lines(text))
print(copy_lines(text, lambda line: len(line) > 0))
print(copy_lines(text, lambda line: "Python" in line))
print(copy_lines(text, lambda line: line[-1:] != "."))
