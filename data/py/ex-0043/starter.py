numbers = [2, 5, 1, 2, 4]

ordered = sorted(numbers)   # a new sorted list; numbers is untouched
print(ordered, numbers)

numbers.sort()              # sorts numbers itself, returns None
print(numbers)

print(max(numbers), min(numbers), sum(numbers))
