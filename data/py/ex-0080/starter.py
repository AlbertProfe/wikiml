results = [["Peter", 4.1], ["Paul", 2.9], ["Pippa", 4.5]]

with open("report.csv", "w") as my_file:
    my_file.write("name;average\n")
    for name, average in results:
        my_file.write(f"{name};{average}\n")

with open("report.csv") as my_file:
    print(my_file.read())
