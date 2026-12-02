class Person:
    def __init__(self, name):
        self._name = self._title_case(name)

    def _title_case(self, name):
        parts = []
        for part in name.split(" "):
            parts.append(part.capitalize())
        return " ".join(parts)

class Player(Person):
    def __init__(self, name, nickname, role):
        super().__init__(name)
        self._nickname = self._title_case(nickname)
        self._role = role

    def __str__(self):
        return f"{self._name} ({self._nickname}), {self._role}"

print(Player("ada lovelace", "ada", "captain"))
