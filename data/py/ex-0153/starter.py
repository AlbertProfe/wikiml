sentence = "hello there"
char_counts = {character: sentence.count(character) for character in sentence}
print(char_counts)

def factorial(n):
    """Factorial of n, for n >= 0."""
    k = 1
    while n >= 2:
        k *= n
        n -= 1
    return k

numbers = [-2, 3, 2, 1, 4, -10, 5, 1, 6]
print({number: factorial(number) for number in numbers if number > 0})
