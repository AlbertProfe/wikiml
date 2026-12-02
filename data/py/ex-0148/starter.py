numbers = [1, 1, 2, 3, 4, 6, 4, 5, 7, 10, 12, 3]

even_items = [item for item in numbers if item % 2 == 0]
print(even_items)
print([item * 10 for item in numbers if item % 2 == 0])

def factorial(n):
    """Factorial of n, for n >= 0."""
    k = 1
    while n >= 2:
        k *= n
        n -= 1
    return k

mixed = [-2, 3, 2, 1, 4, -10, 5, 1, 6]
print([factorial(n) for n in mixed if n >= 0])
print([(n, factorial(n)) for n in mixed if n > 0 and n % 2 == 0])
