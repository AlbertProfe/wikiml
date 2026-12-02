class Notebook:
    def __init__(self):
        self._pages = []

    def add(self, page):
        self._pages.append(page)

    def all_pages(self):
        return ", ".join(self._pages)

class SearchNotebook(Notebook):
    def __init__(self):
        super().__init__()

    def find(self, word):
        found = []
        for page in self._pages:
            if word in page:
                found.append(page)
        return found

book = SearchNotebook()
book.add("buy bread")
book.add("call the workshop")
book.add("buy stamps")
print(book.find("buy"))
print(book.all_pages())
