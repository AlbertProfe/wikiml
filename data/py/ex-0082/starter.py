age_text = "17"          # imagine this came from input()

if age_text.isdigit() and 0 <= int(age_text) <= 150:
    print("Age is", int(age_text))
else:
    print("That is not a valid age")
