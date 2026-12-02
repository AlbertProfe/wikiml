board = [[0, 0, 0],
         [0, 0, 0],
         [0, 0, 0]]

board[1][1] = 1
board[0][2] = 2
board[2][0] = 1

symbols = {0: ".", 1: "X", 2: "O"}   # a dictionary: see below
for row in board:
    line = ""
    for cell in row:
        line += symbols[cell] + " "
    print(line)
