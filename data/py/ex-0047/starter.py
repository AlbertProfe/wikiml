words = ["data", "transformer", "loss", "gradient"]

longest = words[0]
for word in words:
    if len(word) > len(longest):
        longest = word

print("The longest word is", longest)
