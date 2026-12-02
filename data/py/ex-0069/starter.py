people = [
    {"name": "Ada", "height": 165, "languages": ["English", "French"]},
    {"name": "Alan", "height": 178, "languages": ["English"]},
]

for person in people:
    print(person["name"], person["height"], len(person["languages"]))
