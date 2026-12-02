class Student:
    def __init__(self, name, completed_courses=None):
        self.name = name
        if completed_courses is None:
            self.completed_courses = []
        else:
            self.completed_courses = completed_courses

    def add_course(self, course):
        self.completed_courses.append(course)

sally = Student("Sally Student")
sassy = Student("Sassy Student")
sally.add_course("ItP")
sally.add_course("ACiP")
print(sally.completed_courses)
print(sassy.completed_courses)
