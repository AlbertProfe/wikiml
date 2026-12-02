class Slogan:
    def __init__(self, text):
        self.text = text

    def __str__(self):
        return self.text

    def __add__(self, other):
        return Slogan(self.text + " — " + other.text)

first = Slogan("Less, but better")
second = Slogan("Make it work")
print(first + second)
