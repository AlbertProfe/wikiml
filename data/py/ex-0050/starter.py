# A lottery draw: 7 different numbers from 1 to 40, sorted.
# The seed makes the draw repeatable.
from random import seed, sample

seed(2026)
numbers = sorted(sample(range(1, 41), 7))
print("This week's numbers:", numbers)
