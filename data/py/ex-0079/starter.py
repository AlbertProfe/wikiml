with open("new_file.txt", "w") as my_file:
    my_file.write("Hello there!\n")

with open("new_file.txt", "a") as my_file:
    my_file.write("This is the 2nd line\n")
    my_file.write("This is the last line\n")

with open("new_file.txt") as my_file:
    print(my_file.read())
