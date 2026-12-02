# normalised returns a NEW list scaled to 0..1 and leaves its argument alone.
def normalised(values: list) -> list:
    result = values[:]          # a copy: remove [:] and see what happens to raw
    top = max(result)
    for i in range(len(result)):
        result[i] = result[i] / top
    return result

raw = [2, 5, 10]
scaled = normalised(raw)
print("raw:   ", raw)
print("scaled:", scaled)
