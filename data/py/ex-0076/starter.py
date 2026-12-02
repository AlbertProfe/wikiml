with open("people.csv", "w") as f:
    f.write("name;birth_year\nAda;1815\nAlan;1912\nGrace;1906\n")

people = {}
with open("people.csv") as new_file:
    for line in new_file:
        parts = line.strip().split(";")
        if parts[0] == "name":          # skip the header line
            continue
        people[parts[0]] = int(parts[1])

print(people)

oldest = ""
for name, year in people.items():
    if oldest == "" or year < people[oldest]:
        oldest = name
print("Oldest:", oldest)
