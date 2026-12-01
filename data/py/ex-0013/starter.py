class Tray:
    def __init__(self):
        self._items = []

    def add(self, item):
        self._items.append(item)

class SearchTray(Tray):
    def __init__(self):
        super().__init__()

    def containing(self, word):
        found = []
        for item in self._items:
            if word in item:
                found.append(item)
        return found

tray = SearchTray()
tray.add("red mug")
tray.add("blue bowl")
tray.add("red plate")
print(tray.containing("red"))
