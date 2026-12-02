from random import randint, choice, shuffle, sample

print(randint(1, 6))                  # one die, 1 to 6 inclusive
print(choice(["rock", "paper", "scissors"]))

cards = ["A", "K", "Q", "J", "10"]
shuffle(cards)                        # changes the list in place
print(cards)

print(sample(range(1, 41), 7))        # 7 different numbers from 1..40
