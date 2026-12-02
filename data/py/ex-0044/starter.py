def evens_only(values: list) -> list:
    result = []
    for v in values:
        if v % 2 == 0:
            result.append(v)
    return result

print(evens_only([1, 2, 3, 4, 10, 15]))
