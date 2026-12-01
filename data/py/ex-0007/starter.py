class Book:
    def __init__(self, name, author):
        self.name = name
        self.author = author

first = Book("The Left Hand of Darkness", "Ursula K. Le Guin")
second = Book("Kindred", "Octavia E. Butler")

print(first.name, "by", first.author)
print(second.name, "by", second.author)
