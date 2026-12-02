from datetime import date

my_date = date(2020, 12, 24)
weekday = my_date.isoweekday()  # a method: needs parentheses
my_month = my_date.month        # an attribute: no parentheses
print("The day of the week:", weekday)
print("The month:", my_month)
