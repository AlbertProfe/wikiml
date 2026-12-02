class Shirt:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.name} (price {self.price})"

    def __gt__(self, other):
        return self.price > other.price

linen = Shirt("Linen shirt", 40)
wool = Shirt("Wool shirt", 55)
if wool > linen:
    print("Wool is greater")
else:
    print("Linen is greater")
