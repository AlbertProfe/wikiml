import math

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    @classmethod
    def origo(cls):
        return Point(0, 0)

    @classmethod
    def mirrored(cls, point, mirror_x, mirror_y):
        x = -point.x if mirror_y else point.x
        y = -point.y if mirror_x else point.y
        return Point(x, y)

    def __str__(self):
        return f"({self.x}, {self.y})"

class Line:
    def __init__(self, beginning, end):
        self.beginning = beginning
        self.end = end

    def length(self):
        dx = self.end.x - self.beginning.x
        dy = self.end.y - self.beginning.y
        return math.sqrt(dx * dx + dy * dy)

    def centre_point(self):
        return Point(
            (self.beginning.x + self.end.x) / 2,
            (self.beginning.y + self.end.y) / 2,
        )

    def __str__(self):
        return f"{self.beginning} ... {self.end}"

p = Point(1, 3)
print(p, Point.origo(), Point.mirrored(p, True, True))
line = Line(p, Point.mirrored(p, True, True))
print(line.length())
print(line.centre_point())
print(line)
