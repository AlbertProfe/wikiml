sentence = "Love Python a lot"  # preset (no input() in the browser)
print("Please type in a sentence:", sentence)

words = sentence.split(' ')
for word in words:
    print(word[0])
