class Trip:
    def __init__(self, name, price):
        self.name = name
        self.price = price

class TravelCard:
    def __init__(self):
        self.trips = []

    def add_trip(self, trip):
        self.trips.append(trip)

    def bonus(self):
        total = 0
        for trip in self.trips:
            total += trip.price * 0.05
        return total

class GoldCard(TravelCard):
    def __init__(self):
        super().__init__()

    def bonus(self):
        return super().bonus() * 1.05

ordinary = TravelCard()
ordinary.add_trip(Trip("Coast line", 20))
ordinary.add_trip(Trip("Hill walk", 10))

gold = GoldCard()
gold.add_trip(Trip("Coast line", 20))
gold.add_trip(Trip("Hill walk", 10))

print(ordinary.bonus())
print(gold.bonus())
