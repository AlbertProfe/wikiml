class CreditCard:
    def __init__(self, number, name, balance):
        self.__number = number
        self.name = name
        self.__balance = balance

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount

    def withdraw(self, amount):
        if amount > 0 and amount <= self.__balance:
            self.__balance -= amount

    def balance(self):
        return self.__balance

card = CreditCard("123456", "Randy Riches", 5000)
print(card.balance())
card.deposit(100)
card.withdraw(500)
print(card.balance())
card.withdraw(10000)  # not enough; balance stays
print(card.balance())
try:
    print(card.__number)
except AttributeError as err:
    print(err)
