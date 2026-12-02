import re

tests = [
    ("aa|ee|ii", ["aardvark", "feelings", "radii", "smooch", "continuum"]),
    ("[C-FRSO]", ["C", "E", "G", "R", "O", "T"]),
    ("1[234]*5", ["15", "125", "145", "12342345", "126", "165"]),
    ("^[123]*$", ["4", "1221", "333333333"]),
    (r"^\*", ["moi*", "m*o*i", "*moi"]),
    ("^(jabba).*(hut)$", ["jabba the hut", "jabba a hut", "jarjar the hut", "jabba the smut"]),
]

for expression, strings in tests:
    print("Expression:", expression)
    for text in strings:
        result = "Found!" if re.search(expression, text) else "Not found."
        print(f"  {text}: {result}")
