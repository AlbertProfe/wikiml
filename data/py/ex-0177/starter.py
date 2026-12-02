level = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1],
    [1, 2, 3, 0, 0, 0, 1, 0, 0, 1, 2, 3, 0, 0, 0, 0, 1],
    [1, 0, 0, 1, 2, 3, 0, 2, 3, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 4, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]

# position in the image list: floor, wall, target, box, robot, done, target_robot
names = ["floor", "wall", "target", "box", "robot", "done", "target_robot"]
symbols = [" ", "#", ".", "$", "@", "*", "+"]

height = len(level)
width = len(level[0])
print("height:", height, "width:", width)

for row in level:
    print("".join(symbols[square] for square in row))

count = {name: 0 for name in names}
for row in level:
    for square in row:
        count[names[square]] += 1
print(count)

scale = 64  # side of one square in pixels (the width of an image); assumed here
print("window:", scale * width, "x", scale * height)
# y first when indexing the list, x first when talking to pygame
print("level[2][1] =", level[2][1], "-> pygame position", (1 * scale, 2 * scale))
