with open("employees.csv", "w") as f:
    f.write("pic;name\n150;Peter\n200;Pippa\n")
with open("salaries.csv", "w") as f:
    f.write("pic;salary;bonus\n150;3000;100\n200;3500;0\n")

def read_table(filename):
    rows = {}
    with open(filename) as handle:
        for line in handle:
            parts = line.strip().split(";")
            if parts[0] == "pic":
                continue
            rows[parts[0]] = parts[1:]
    return rows

names = read_table("employees.csv")
salaries = read_table("salaries.csv")
for pic in names:
    name = names[pic][0]
    salary, bonus = salaries[pic]
    print(f"{name:<6} {int(salary) + int(bonus):>5}")
