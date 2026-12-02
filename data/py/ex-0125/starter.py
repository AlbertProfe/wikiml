class Person:
    def __init__(self, name, year_of_birth):
        self.name = name
        self.year_of_birth = year_of_birth

    def older_than(self, another):
        return self.year_of_birth < another.year_of_birth

ada = Person("Ada", 1815)
alan = Person("Alan", 1912)
print(ada.older_than(alan))
print(alan.older_than(ada))
