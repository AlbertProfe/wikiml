class Member:
    def __init__(self, name, number):
        self.name = name
        self.number = number

    def __str__(self):
        return f"{self.name} ({self.number})"

class Register:
    def __init__(self):
        self._members = {}

    def add(self, name, number):
        self._members[name] = Member(name, number)

    def find(self, name):
        return self._members.get(name)

    def all_members(self):
        return list(self._members.values())

class MemoryStore:
    def __init__(self, lines=None):
        self.lines = [] if lines is None else list(lines)

    def load(self):
        members = {}
        for line in self.lines:
            name, number = line.strip().split(";")
            members[name] = Member(name, number)
        return members

    def save(self, members):
        self.lines = []
        for member in members:
            self.lines.append(f"{member.name};{member.number}")

class ClubApp:
    def __init__(self, store):
        self._store = store
        self._register = Register()
        loaded = self._store.load()
        for member in loaded.values():
            self._register.add(member.name, member.number)

    def add(self, name, number):
        self._register.add(name, number)

    def search(self, name):
        found = self._register.find(name)
        if found is None:
            return "not in the register"
        return str(found)

    def list_all(self):
        return ", ".join(str(m) for m in self._register.all_members())

    def close(self):
        self._store.save(self._register.all_members())

store = MemoryStore(["Ada;A1"])
app = ClubApp(store)
app.add("Alan", "A2")
print(app.search("Ada"))
print(app.search("Grace"))
print(app.list_all())
app.close()
print(store.lines)
