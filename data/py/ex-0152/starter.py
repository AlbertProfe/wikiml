class Book:
    def __init__(self, name, author, page_count):
        self.name = name
        self.author = author
        self.page_count = page_count


class Bookshelf:
    def __init__(self):
        self._books = []

    def add_book(self, book):
        self._books.append(book)

    def __iter__(self):
        self.n = 0
        return self

    def __next__(self):
        if self.n < len(self._books):
            book = self._books[self.n]
            self.n += 1
            return book
        raise StopIteration


shelf = Bookshelf()
shelf.add_book(Book("The Life of Python", "Montague Python", 123))
shelf.add_book(Book("The Old Man and the C", "Ernest Hemingjavay", 204))
shelf.add_book(Book("A Good Cup of Java", "Caffee Coder", 997))

print([book.name for book in shelf])
print([book.name for book in shelf if book.page_count > 200])
