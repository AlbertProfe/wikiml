class Sokoban:
    """The game logic only: no pygame, no window."""

    def __init__(self, level):
        self.start = [row[:] for row in level]
        self.new_game()

    def new_game(self):
        self.map = [row[:] for row in self.start]
        self.height = len(self.map)
        self.width = len(self.map[0])
        self.moves = 0

    def find_robot(self):
        for y in range(self.height):
            for x in range(self.width):
                if self.map[y][x] in [4, 6]:
                    return (y, x)

    def game_solved(self):
        for y in range(self.height):
            for x in range(self.width):
                if self.map[y][x] in [2, 6]:
                    return False
        return True

    def move(self, move_y, move_x):
        """Try to move the robot. Returns True if something moved."""
        if self.game_solved():
            return False
        robot_old_y, robot_old_x = self.find_robot()
        robot_new_y = robot_old_y + move_y
        robot_new_x = robot_old_x + move_x

        if self.map[robot_new_y][robot_new_x] == 1:
            return False

        if self.map[robot_new_y][robot_new_x] in [3, 5]:
            box_new_y = robot_new_y + move_y
            box_new_x = robot_new_x + move_x
            if self.map[box_new_y][box_new_x] in [1, 3, 5]:
                return False
            self.map[robot_new_y][robot_new_x] -= 3
            self.map[box_new_y][box_new_x] += 3

        self.map[robot_old_y][robot_old_x] -= 4
        self.map[robot_new_y][robot_new_x] += 4
        self.moves += 1
        return True

    def show(self):
        symbols = [" ", "#", ".", "$", "@", "*", "+"]
        for row in self.map:
            print("".join(symbols[square] for square in row))


level = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1],
    [1, 2, 3, 0, 0, 0, 1, 0, 0, 1, 2, 3, 0, 0, 0, 0, 1],
    [1, 0, 0, 1, 2, 3, 0, 2, 3, 0, 0, 0, 1, 0, 0, 0, 1],
    [1, 0, 4, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
]

game = Sokoban(level)
print("robot starts at", game.find_robot())

directions = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
for name in ["up", "up", "up", "left", "left", "right", "right"]:
    moved = game.move(*directions[name])
    print(f"{name:>5}: {'moved' if moved else 'blocked'}, robot at {game.find_robot()}")

game.show()
print("moves counted:", game.moves)

# why += and -= work: the images are ordered so that +3 adds a box, +4 adds the robot
print("floor + box =", 0 + 3, ", target + box =", 2 + 3, ", target + robot =", 2 + 4)
