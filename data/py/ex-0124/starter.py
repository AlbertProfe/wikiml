class Student:
    def __init__(self, name, number):
        self.name = name
        self.number = number

    def __str__(self):
        return f"{self.name} ({self.number})"

def change_name(student):
    student.name = "Saul Student"

steve = Student("Steve Student", "12345")
print(steve)
change_name(steve)
print(steve)
