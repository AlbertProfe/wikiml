class Country:
    def __init__(self, name, population):
        self.name = name
        self.population = population


countries = [
    Country("Finland", 6000000),
    Country("Malta", 500000),
    Country("Sweden", 10000000),
    Country("Iceland", 350000),
]
print([country.name for country in countries if country.population > 5000000])


class RunningEvent:
    def __init__(self, length, name="no name"):
        self.length = length
        self.name = name

    def __repr__(self):
        return f"{self.length} m. ({self.name})"


events = [RunningEvent(length) for length in [100, 200, 1500, 3000, 42195]]
print(events)
events[-1].name = "Marathon"
print(events)
