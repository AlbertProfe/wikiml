# Convert each text to an int; report the bad ones instead of crashing.
def parse(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise ValueError(f"not an integer: '{text}'")

for text in ["12", "-4", "seven", "100"]:
    try:
        print(text, "->", parse(text))
    except ValueError as e:
        print("Skipped,", e)
