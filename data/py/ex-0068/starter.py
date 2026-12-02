stock = {"apples": 4, "pears": 0, "plums": 7}
del stock["pears"]
removed = stock.pop("plums")
print(stock, removed)
