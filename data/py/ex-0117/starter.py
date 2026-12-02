class BankAccount:
    def __init__(self, account_number, owner, balance, annual_interest):
        self.account_number = account_number
        self.owner = owner
        self.balance = balance
        self.annual_interest = annual_interest

    def add_interest(self):
        self.balance += self.balance * self.annual_interest

peters = BankAccount("12345-678", "Peter Python", 1500.0, 0.015)
paulas = BankAccount("99999-999", "Paula Pythonen", 1500.0, 0.05)
pippas = BankAccount("1111-222", "Pippa Programmer", 1500.0, 0.001)

peters.add_interest()
paulas.add_interest()
print(peters.balance)
print(paulas.balance)
print(pippas.balance)
