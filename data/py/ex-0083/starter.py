def read_int(text):
    try:
        return int(text)
    except ValueError:
        print(f"'{text}' is not an integer")
        return None

print(read_int("42"))
print(read_int("forty-two"))
