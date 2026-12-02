from functools import reduce

my_list = [2, 3, 1, 5]
print(reduce(lambda reduced_sum, item: reduced_sum + item, my_list, 0))


def sum_helper(reduced_sum, item):
    print(f"the reduced sum is now {reduced_sum}, next item is {item}")
    return reduced_sum + item


print(reduce(sum_helper, my_list, 0))

print(reduce(lambda product, item: product * item, [2, 2, 4, 3, 5, 2], 1))


class BankAccount:
    def __init__(self, name, balance):
        self.name = name
        self.__balance = balance

    def get_balance(self):
        return self.__balance


accounts = [
    BankAccount("Randy Riches", 5000),
    BankAccount("Paul Pauper", 1),
    BankAccount("Mary Millionaire", 1000000),
]


def balance_sum_helper(balance_sum, account):
    return balance_sum + account.get_balance()


# the initial value 0 is needed: the items are accounts, the result is a number
print("The total of the bank's balances:")
print(reduce(balance_sum_helper, accounts, 0))
