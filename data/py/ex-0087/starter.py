def testing():
    x = 5            # local
    print("inside:", x)

x = 3                # global
testing()
print("outside:", x)
