class BankAccount:
    def __init__(self, account_number, name, balance):
        self.__account_number = account_number
        self.name = name
        self.__balance = balance

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount

    def get_balance(self):
        return self.__balance


accounts = [
    BankAccount("123456", "Randy Riches", 5000),
    BankAccount("12321", "Paul Pauper", 1),
    BankAccount("223344", "Mary Millionaire", 1000000),
]

for name in map(lambda account: account.name, accounts):
    print(name)

for balance in map(lambda account: account.get_balance(), accounts):
    print(balance)
