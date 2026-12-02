def min_and_max(numbers):
    return min(numbers), max(numbers)   # a tuple, without parentheses

low, high = min_and_max([4, 9, 1, 7])
print(low, high)

distances = {("Madrid", "Helsinki"): 2950, ("Madrid", "Paris"): 1050}
print(distances[("Madrid", "Helsinki")])

a, b = 1, 2
a, b = b, a          # swap in one line
print(a, b)
