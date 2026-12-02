try:
    with open("does_not_exist.txt") as f:
        print(f.read())
except FileNotFoundError:
    print("The file was not found")

values = [1, 2, 3]
for index in [1, 5]:
    try:
        print(10 / values[index])
    except (IndexError, ZeroDivisionError) as e:
        print("Problem:", e)
