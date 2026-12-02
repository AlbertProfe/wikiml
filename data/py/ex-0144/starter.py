class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def __repr__(self):
        return f"Person({repr(self.name)}, {self.age})"

    def __str__(self):
        return f"{self.name} ({self.age} years)"

anna = Person("Anna", 25)
print(anna)
print(repr(anna))
print([anna, Person("Peter", 99)])
