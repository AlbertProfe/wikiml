with open("grades.csv", "w") as f:
    f.write("Peter;5;4;5;3;4;5;5;4;2;4\n")
    f.write("Paul;3;4;2;4;4;2;3;1;3;3\n")
    f.write("Pippa;4;5;5;4;5;5;4;5;4;4\n")

with open("grades.csv") as new_file:
    for line in new_file:
        parts = line.strip().split(";")
        name = parts[0]
        grades = []
        for g in parts[1:]:
            grades.append(int(g))
        print(f"{name}: best {max(grades)}, average {sum(grades) / len(grades):.1f}")
