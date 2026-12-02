from datetime import date

def is_it_weekend(my_date):
    weekday = my_date.isoweekday()
    return weekday == 6 or weekday == 7

print(is_it_weekend(date(2020, 12, 24)))  # Thursday
print(is_it_weekend(date(2020, 6, 20)))   # Saturday
