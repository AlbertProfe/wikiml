class Notebook:
    def __init__(self):
        self.__pages = []

    def add(self, page):
        self.__pages.append(page)

class SearchNotebook(Notebook):
    def __init__(self):
        super().__init__()

    def find(self, word):
        found = []
        for page in self.__pages:
            if word in page:
                found.append(page)
        return found

book = SearchNotebook()
book.add("buy bread")
try:
    print(book.find("bread"))
except AttributeError as err:
    print(err)
