class Rectangle:
    def __init__(self, left_upper, right_lower):
        self.left_upper = left_upper
        self.right_lower = right_lower
        self.width = right_lower[0] - left_upper[0]
        self.height = right_lower[1] - left_upper[1]

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * self.width + 2 * self.height

    def move(self, dx, dy):
        x0, y0 = self.left_upper
        x1, y1 = self.right_lower
        self.left_upper = (x0 + dx, y0 + dy)
        self.right_lower = (x1 + dx, y1 + dy)

    def __str__(self):
        return f"rectangle {self.left_upper} ... {self.right_lower}"

box = Rectangle((1, 1), (4, 3))
print(box.width, box.height, box.perimeter(), box.area())
box.move(3, 3)
print(box)
