a = [1, 2, 3]
c = a[:]         # a real copy
c[0] = 99
print(a, c)
print(a == c, a is c)
