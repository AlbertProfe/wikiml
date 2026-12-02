from datetime import datetime, timedelta

start = datetime(2026, 9, 1)
end = datetime(2026, 12, 18)

print(end > start)
difference = end - start
print(difference.days, "days")

one_week = timedelta(days=7)
print(start + one_week)
