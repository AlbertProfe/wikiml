import sys


def fill_list(numbers):
    """Add zeroes until the list has 10 items."""
    if len(numbers) < 10:
        numbers.append(0)
        fill_list(numbers)


test_list = [1, 2, 3, 4]
fill_list(test_list)
print(test_list)


def hello_forever(name):
    hello_forever(name)  # no stop condition: this never ends


sys.setrecursionlimit(200)
try:
    hello_forever("Peter")
except RecursionError:
    print("RecursionError: maximum recursion depth exceeded")
