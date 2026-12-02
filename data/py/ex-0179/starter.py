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


# robot (4), box (3), target (2) in a corridor
level = [
    [1, 1, 1, 1, 1, 1],
    [1, 4, 3, 2, 0, 1],
    [1, 1, 1, 1, 1, 1],
]

game = Sokoban(level)
print("solved at the start?", game.game_solved())
print("move right:", game.move(0, 1), "- moves:", game.moves)
print("solved?", game.game_solved())
game.show()

print("move right again:", game.move(0, 1), "(no moves once solved)")
print("moves:", game.moves)

game.new_game()  # F2 in the game
print("after new_game: moves =", game.moves, ", solved?", game.game_solved())
