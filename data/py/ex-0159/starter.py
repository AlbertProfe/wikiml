products = [("banana", 5.95), ("apple", 3.95), ("orange", 4.50), ("watermelon", 4.95)]
print(sorted(products))


def order_by_price(item):
    return item[1]


print(sorted(products, key=order_by_price))
print(sorted(products, key=order_by_price, reverse=True))


def traced_price(item):
    print(f"Function call: traced_price({item})")
    return item[1]


products.sort(key=traced_price)
print(products)
