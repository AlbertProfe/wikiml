# Set-up: write a small CSV file (on your machine it would already exist).
with open("exam.csv", "w") as f:
    f.write("name;points\n")
    f.write("Ada;18\n")
    f.write("Alan;12\n")
    f.write("Grace;25\n")

# Read it, skip the header, and compute the average.
total = 0
count = 0
with open("exam.csv") as handle:
    for line in handle:
        name, points = line.strip().split(";")
        if name == "name":
            continue
        total += int(points)
        count += 1
        print(f"{name:<6}{points:>4}")

print(f"Average: {total / count:.1f}")
