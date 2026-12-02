a = [1, 2, 3]
b = a            # same list, two names
b[0] = 10
print(a)         # a changed too
print(a is b)
