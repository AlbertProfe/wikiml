import re

words = ["Python", "Pantone", "Pontoon", "Pollute", "Pantheon"]
for word in words:
    # begins with "P" and ends with "on"
    if re.search("^P.*on$", word):
        print(word, "found!")

sentence = "First, 2 !#third 44 five 678xyz962"
print(re.findall(r"\d+", sentence))
