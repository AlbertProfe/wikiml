products = [("banana", 5.95), ("apple", 3.95), ("orange", 4.50), ("watermelon", 4.95)]
products.sort(key=lambda item: item[1])
print(products)

strings = ["Mickey", "Mack", "Marvin", "Minnie", "Merl"]
print(sorted(strings, key=lambda word: word[-1]))
print(sorted(strings, key=lambda word: "".join([c for c in word if c in "aeiou"])))


class Recording:
    def __init__(self, name, performer, year, runtime):
        self.name = name
        self.performer = performer
        self.year = year
        self.runtime = runtime

    def __str__(self):
        return f"{self.name} ({self.performer}), {self.year}. {self.runtime} min."


recordings = [
    Recording("Nevermind", "Nirvana", 1991, 43),
    Recording("Let It Be", "Beatles", 1969, 35),
    Recording("Joshua Tree", "U2", 1986, 50),
]
print("The oldest recording:")
print(min(recordings, key=lambda rec: rec.year))
print("The longest recording:")
print(max(recordings, key=lambda rec: rec.runtime))
