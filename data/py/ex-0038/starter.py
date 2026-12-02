def squared(x):
    return x * x

def smallest(a, b):
    if a < b:
        return a
    return b

result = squared(5)
print(result)
print(smallest(squared(3), 7) + 1)
