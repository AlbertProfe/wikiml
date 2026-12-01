class Wallet:
    def __init__(self, owner, balance):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount

    def withdraw(self, amount):
        if amount <= self.balance:
            self.balance -= amount
            return True
        return False

    def __str__(self):
        return f"Wallet({self.owner}, {self.balance})"

pocket = Wallet("Ada", 40)
pocket.deposit(10)
print(pocket)
print("withdraw 30:", pocket.withdraw(30), "->", pocket)
print("withdraw 30 again:", pocket.withdraw(30), "->", pocket)
