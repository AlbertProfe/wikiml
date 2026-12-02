class BankAccount:
    def __init__(self, owner, balance):
        self.owner = owner
        self.balance = balance

    def withdraw(self, amount):
        if amount <= self.balance:
            self.balance -= amount
            return True
        return False

account = BankAccount("Peter Python", 1500.0)
print("first 1000:", account.withdraw(1000), "balance", account.balance)
print("second 1000:", account.withdraw(1000), "balance", account.balance)
