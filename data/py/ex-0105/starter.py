def summary(*values):
    print("You passed", len(values), "arguments")
    print("Their sum is", sum(values))

summary(1, 2, 3, 4, 5)
summary(10)
