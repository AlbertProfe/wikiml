import math

# the same numbers as the drawing example
rect = (50, 100, 200, 250)  # x, y, width, height
circle_centre = (200, 150)
circle_radius = 40


def in_rect(point, rect):
    x, y, width, height = rect
    return x <= point[0] < x + width and y <= point[1] < y + height


def in_circle(point, centre, radius):
    return math.dist(point, centre) <= radius


for click in [(60, 110), (200, 150), (240, 300), (400, 400), (230, 150)]:
    hits = []
    if in_rect(click, rect):
        hits.append("rectangle")
    if in_circle(click, circle_centre, circle_radius):
        hits.append("circle")
    print(click, "->", " and ".join(hits) if hits else "nothing")
