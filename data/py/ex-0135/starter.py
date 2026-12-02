class Record:
    def __init__(self, title, artist):
        self.title = title
        self.artist = artist

class Crate:
    def __init__(self):
        self.records = []

    def add(self, record):
        self.records.append(record)

    def list_records(self):
        for record in self.records:
            print(f"{record.title} ({record.artist})")

class Rack(Crate):
    def __init__(self):
        super().__init__()

    def add(self, record, location):
        self.records.insert(location, record)

r1 = Record("Kind of Blue", "Miles Davis")
r2 = Record("Blue", "Joni Mitchell")
r3 = Record("Hejira", "Joni Mitchell")

crate = Crate()
crate.add(r1)
crate.add(r2)
crate.add(r3)

rack = Rack()
rack.add(r1, 0)
rack.add(r2, 0)
rack.add(r3, 0)

print("Crate:")
crate.list_records()
print()
print("Rack:")
rack.list_records()
