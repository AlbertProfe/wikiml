class BankAccount:
    def __init__(self, balance, owner):
        self.balance = balance
        self.owner = owner

def open_account(name):
    return BankAccount(0, name)

def deposit(account, amount):
    account.balance += amount

account = open_account("Peter Python")
print(account.balance)
deposit(account, 500)
print(account.balance)
