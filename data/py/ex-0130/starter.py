class SavingsAccount:
    general_rate = 0.03

    def __init__(self, number, balance, extra_rate):
        self.__balance = balance
        self.__extra_rate = extra_rate
        self.number = number

    def add_interest(self):
        total = SavingsAccount.general_rate + self.__extra_rate
        self.__balance += self.__balance * total

    @property
    def balance(self):
        return self.__balance

    @property
    def total_interest(self):
        return self.__extra_rate + SavingsAccount.general_rate

print("General rate:", SavingsAccount.general_rate)
a = SavingsAccount("12345", 100, 0.03)
b = SavingsAccount("54321", 200, 0.06)
print(a.total_interest, b.total_interest)
SavingsAccount.general_rate = 0.10
print("General rate:", SavingsAccount.general_rate)
print(a.total_interest, b.total_interest)
