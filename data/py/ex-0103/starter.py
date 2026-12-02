my_list = [3, 5, 9, 1]
for x in my_list:
    if x % 2 == 0:
        print("found an even number", x)
        break
else:
    print("there were no even numbers")
