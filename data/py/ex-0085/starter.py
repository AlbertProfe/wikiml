def factorial(n: int) -> int:
    if n < 0:
        raise ValueError("The input must not be negative: " + str(n))
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

print(factorial(5))
try:
    print(factorial(-1))
except ValueError as e:
    print("Caught:", e)
