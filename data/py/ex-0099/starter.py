import csv

with open("test.csv", "w") as f:
    f.write('012121212;5\n012345678;2\n"aaa;bbb";4\n')

with open("test.csv") as my_file:
    for line in csv.reader(my_file, delimiter=";"):
        print(line)
