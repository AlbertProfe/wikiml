class Dog:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return self.name

dogs = []
fluffy = Dog("Fluffy")
dogs.append(fluffy)
dogs.append(fluffy)
dogs.append(Dog("Fluffy"))  # a different object, same name

dogs[0].name = "Pooch"
print(dogs[0], dogs[1], dogs[2])
