# How many days between two dates, and which weekday was the first one?
from datetime import datetime

birthday = datetime.strptime("10.12.1815", "%d.%m.%Y")   # Ada Lovelace
course_end = datetime(2026, 12, 18)

print("Weekday:", birthday.strftime("%A"))
print("Days between:", (course_end - birthday).days)
