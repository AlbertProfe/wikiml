ages = {"Ada": 36, "Alan": 41, "Grace": 85}

for name in ages:                 # keys
    print(name)

for name, age in ages.items():    # pairs
    print(f"{name} lived {age} years")

print(sorted(ages.values()))
