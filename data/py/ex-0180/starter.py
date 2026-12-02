def overlap(a, b):
    """a and b are rectangles (x, y, width, height)."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah


robot_size = 30
item_size = 20
step = 20

robot_x, robot_y = 0, 0
coins = [(60, 0), (60, 60), (120, 60)]  # in a real game: a random place each time
monster = (160, 60)
score = 0

path = "RRRDDDRRRRR"
directions = {"R": (step, 0), "D": (0, step)}

for number, key in enumerate(path, start=1):
    dx, dy = directions[key]
    robot_x += dx
    robot_y += dy
    robot = (robot_x, robot_y, robot_size, robot_size)

    if overlap(robot, monster + (item_size, item_size)):
        print(f"move {number}: robot at ({robot_x}, {robot_y}) hit the monster. Game over, score {score}")
        break
    if coins and overlap(robot, coins[0] + (item_size, item_size)):
        coins.pop(0)
        score += 1
        print(f"move {number}: robot at ({robot_x}, {robot_y}) took a coin. Score {score}")
else:
    print("the path is finished, score", score)
