numbers = [1, -3, 45, -110, 2, 9, -11]
abs_vals = [number if number >= 0 else -number for number in numbers]
print(abs_vals)


def string_lengths(my_list):
    """Length of every string in the list, and -1 for anything else."""
    return [len(item) if isinstance(item, str) else -1 for item in my_list]


test_list = ["hi", 3, True, "there", -123.344, "toodlepip", 2, False]
print(string_lengths(test_list))
