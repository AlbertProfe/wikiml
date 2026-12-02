def counter(max_value):
    number = 0
    while number <= max_value:
        yield number
        number += 1


numbers = counter(10)
print("First value:", next(numbers))
print("Second value:", next(numbers))

short = counter(1)
try:
    print(next(short))
    print(next(short))
    print(next(short))
except StopIteration:
    print("ran out of numbers")

for number in counter(5):
    print(number)


def fibonacci():
    """An endless generator: never use it in a plain for loop."""
    a, b = 1, 1
    while True:
        yield a
        a, b = b, a + b


fib = fibonacci()
print([next(fib) for _ in range(10)])
