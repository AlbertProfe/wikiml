class Wallet:
    def __init__(self):
        self.__money = 0

    @property
    def money(self):
        return self.__money

    @money.setter
    def money(self, money):
        if money >= 0:
            self.__money = money
        else:
            raise ValueError("The amount must not be below zero")

wallet = Wallet()
wallet.money = 50
print(wallet.money)
try:
    wallet.money = -30
except ValueError as err:
    print(err)
print(wallet.money)
