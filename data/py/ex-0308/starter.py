def factorial(n):
    """The factorial n! for n >= 0."""
    if n < 2:
        return 1
    return n * factorial(n - 1)


def fibonacci(n):
    """The nth Fibonacci number (1, 1, 2, 3, 5, ...), for n > 0."""
    if n <= 2:
        return 1
    return fibonacci(n - 1) + fibonacci(n - 2)


for i in range(1, 7):
    print(f"The factorial of {i} is {factorial(i)}")

for i in range(1, 11):
    print(f"The {i}. number in the Fibonacci sequence is {fibonacci(i)}")
