import json

text = """
[
  {"name": "Introduction to Programming", "abbreviation": "ItP", "periods": [1, 3]},
  {"name": "Advanced Course in Programming", "abbreviation": "ACiP", "periods": [2, 4]}
]
"""

courses = json.loads(text)
for course in courses:
    print(course["abbreviation"], "-", course["name"], course["periods"])

print(json.dumps({"model": "gpt", "layers": 12}))
