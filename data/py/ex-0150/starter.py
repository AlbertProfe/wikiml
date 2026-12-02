name = "Peter Python"
print([character.upper() for character in name])

char_list = list("Peter")
print(char_list)
print("".join(char_list))
print(" and ".join(char_list))

test_string = "Hello there, this is a test!"
print("".join([character for character in test_string if character in "aeiou"]))

sentence = "Sheila keeps on selling seashells on the seashore"
print(" ".join([word[1:] for word in sentence.split()]))
