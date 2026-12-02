import math
names = []
for name in dir(math):
    if not name.startswith("_"):
        names.append(name)
print(names[:12])
