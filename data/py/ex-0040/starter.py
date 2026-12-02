# mean returns a value; it does not print. The caller decides what to do with it.
def mean(numbers: list) -> float:
    return sum(numbers) / len(numbers)

scores = [7, 9, 4, 10]
average = mean(scores)
print(f"The average is {average}")
print("Above 7?", mean(scores) > 7)
