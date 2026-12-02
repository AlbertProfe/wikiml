with open("example.txt", "w") as f:          # set-up: create the sample file
    f.write("Hello there!\nThis file has three lines.\nThe last line.\n")

with open("example.txt") as new_file:
    contents = new_file.read()
    print(contents)
