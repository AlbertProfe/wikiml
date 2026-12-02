def sort_by_price(items):
    def order_by_price(item):  # only used here, so it lives here
        return item[1]

    return sorted(items, key=order_by_price)


print(sort_by_price([("banana", 5.95), ("apple", 3.95), ("orange", 4.50)]))


class Student:
    def __init__(self, name, id, credits):
        self.name = name
        self.id = id
        self.credits = credits

    def __str__(self):
        return f"{self.name} ({self.id}), {self.credits} cr."


def by_id(item):
    return item.id


def by_credits(item):
    return item.credits


students = [
    Student("Archie", "a123", 220),
    Student("Marvin", "m321", 210),
    Student("Anna", "a999", 131),
]

print("Sort by id:")
for student in sorted(students, key=by_id):
    print(student)

print("Sort by credits:")
for student in sorted(students, key=by_credits):
    print(student)
