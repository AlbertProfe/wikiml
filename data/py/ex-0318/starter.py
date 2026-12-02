str_list = ["123", "-10", "23", "98", "0", "-110"]
integers = map(lambda x: int(x), str_list)
print(type(integers).__name__)
print(list(integers))


def capitalize(my_string):
    return my_string[0].upper() + my_string[1:]


capitalized = map(capitalize, ["first", "second", "third", "fourth"])
for word in capitalized:
    print(word)
print("print the same again:")
for word in capitalized:
    print(word)

as_list = list(map(capitalize, ["first", "second"]))
print(as_list)
print(as_list)
