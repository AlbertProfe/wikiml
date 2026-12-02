from random import seed, randint

def five_draws():
    draws = []
    for i in range(5):
        draws.append(randint(1, 100))
    return draws

seed(42)
print(five_draws())
seed(42)
print(five_draws())   # identical
