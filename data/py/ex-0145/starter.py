class Record:
    def __init__(self, title, artist):
        self.title = title
        self.artist = artist

class Crate:
    def __init__(self):
        self._records = []

    def add(self, record):
        self._records.append(record)

    def __iter__(self):
        self._n = 0
        return self

    def __next__(self):
        if self._n < len(self._records):
            record = self._records[self._n]
            self._n += 1
            return record
        raise StopIteration

crate = Crate()
crate.add(Record("Kind of Blue", "Miles Davis"))
crate.add(Record("Blue", "Joni Mitchell"))
crate.add(Record("Hejira", "Joni Mitchell"))

for record in crate:
    print(record.title)
