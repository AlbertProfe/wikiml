from datetime import datetime

moment = datetime(2026, 12, 2, 8, 45)
print(moment.strftime("%d.%m.%Y"))
print(moment.strftime("%A %d %B %Y, %H:%M"))

parsed = datetime.strptime("24.12.2026", "%d.%m.%Y")
print(parsed.strftime("%A"))
