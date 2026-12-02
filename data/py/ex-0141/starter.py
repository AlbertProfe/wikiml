class Shirt:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.name} (price {self.price})"

    def cheaper(self, other):
        if self.price < other.price:
            return self
        return other

linen = Shirt("Linen shirt", 40)
wool = Shirt("Wool shirt", 55)
print(linen.cheaper(wool))
