numbers = [1, 2, 3]
numbers.append(4)        # at the end
numbers.insert(0, 10)    # at index 0
print(numbers)

numbers.pop(1)           # remove by index (and return it)
numbers.remove(4)        # remove by value (the first one)
print(numbers)
print(3 in numbers, 99 in numbers)
