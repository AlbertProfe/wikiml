numbers = [1, 2, 3, 6, 5, 4, 7]
strings = [str(number) for number in numbers]
print(strings)

tens = [number * 10 for number in range(1, 10)]
print(tens)

def factorial(n):
    """Factorial of n, for n >= 0."""
    k = 1
    while n >= 2:
        k *= n
        n -= 1
    return k

print([factorial(number) for number in [5, 2, 4, 3, 0]])
