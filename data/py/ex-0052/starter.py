# Parse JSON text, then search it with a for-else loop.
import json

text = """
[
  {"name": "Introduction to Programming", "periods": [1, 3]},
  {"name": "Advanced Course in Programming", "periods": [2, 4]}
]
"""
courses = json.loads(text)

def courses_in(period=1):
    for course in courses:
        if period in course["periods"]:
            print("Period", period, "->", course["name"])
            break
    else:
        print("Period", period, "-> no course")

courses_in()
courses_in(4)
courses_in(5)
