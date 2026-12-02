class Shirt:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __str__(self):
        return f"{self.name} (price {self.price})"

    def on_sale(self):
        return Shirt(self.name, self.price * 0.75)

plain = Shirt("Linen shirt", 40)
sale = plain.on_sale()
print(plain)
print(sale)
