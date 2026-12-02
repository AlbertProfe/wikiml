def has_negative_wrong(numbers):
    for n in numbers:
        if n < 0:
            return True
        else:
            return False     # bug: leaves after the first item

def has_negative(numbers):
    for n in numbers:
        if n < 0:
            return True
    return False             # only after the whole list was checked

print(has_negative_wrong([3, -1, 2]))
print(has_negative([3, -1, 2]))
