from math import sqrt
# presets (no input() in the browser); change the list and run again

for raw in ["5", "4", "-4", "0"]:
    print("Please type in a number:", raw)
    number = int(raw)
    if number == 0:
        break
    elif number < 0:
        print("Invalid number")
    else:
        print(sqrt(number))
print("Exiting...")
