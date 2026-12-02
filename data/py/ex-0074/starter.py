with open("example.txt", "w") as f:
    f.write("Hello there!\nThis file has three lines.\nThe last line.\n")

with open("example.txt") as new_file:
    count = 0
    total_length = 0
    for line in new_file:
        line = line.strip()
        count += 1
        total_length += len(line)
        print(f"Line {count}: {line}")

print("Total length of lines:", total_length)
