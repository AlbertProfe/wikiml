# A word is a palindrome if it reads the same backwards. A slice with step -1 reverses it.
def is_palindrome(word: str) -> bool:
    return word == word[::-1]

words = ["level", "python", "racecar", "Anna"]
for word in words:
    print(f"{word:<8} {is_palindrome(word)}")
