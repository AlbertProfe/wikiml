from datetime import date

class CompletedCourse:
    def __init__(self, name, credits, when):
        self.name = name
        self.credits = credits
        self.when = when

completed = [
    CompletedCourse("Mathematics 1", 5, date(2020, 3, 11)),
    CompletedCourse("Programming 1", 6, date(2019, 12, 17)),
    CompletedCourse("Physics 2", 4, date(2019, 11, 10)),
]

total = 0
for course in completed:
    print(course.name)
    total += course.credits
print("Total credits:", total)
