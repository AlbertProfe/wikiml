integers = [1, 2, 3, 5, 6, 4, 9, 10, 14, 15]
print(list(filter(lambda number: number % 2 == 0, integers)))


class Fish:
    def __init__(self, species, weight):
        self.species = species
        self.weight = weight

    def __repr__(self):
        return f"{self.species} ({self.weight} g.)"


fishes = [
    Fish("Pike", 1870),
    Fish("Perch", 763),
    Fish("Pike", 3410),
    Fish("Cod", 2449),
    Fish("Roach", 210),
]

over_a_kilo = filter(lambda fish: fish.weight >= 1000, fishes)
for fish in over_a_kilo:
    print(fish)
print("print the same again:")
for fish in over_a_kilo:
    print(fish)

print([fish for fish in fishes if fish.weight >= 1000])
