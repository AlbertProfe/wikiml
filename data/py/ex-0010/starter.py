class Book:
    def __init__(self, title, pages):
        self.title = title
        self.pages = pages

    def __str__(self):
        return f"{self.title} ({self.pages} pages)"

class Shelf:
    def __init__(self, name):
        self.name = name
        self.books = []

    def add(self, book):
        self.books.append(book)

    def find(self, title):
        for book in self.books:
            if book.title == title:
                return book
        return None

shelf = Shelf("By the window")
shelf.add(Book("Kindred", 287))
shelf.add(Book("Beloved", 324))

found = shelf.find("Kindred")
print(found)
missing = shelf.find("Dune")
if missing is not None:
    print(missing.pages)
else:
    print("not on this shelf")
