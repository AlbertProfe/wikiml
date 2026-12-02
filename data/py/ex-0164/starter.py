squares = (x ** 2 for x in range(1, 64))
print(type(squares).__name__)

for i in range(5):
    print(next(squares))

alphabet = "abcdefghijklmnopqrstuvwxyz"
substrings = (alphabet[i:i + 3] for i in range(24))
for i in range(10):
    print(next(substrings))
