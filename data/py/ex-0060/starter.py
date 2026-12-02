# Sum each row of a matrix with two nested loops.
matrix = [[1, 2, 3],
          [4, 5, 6],
          [7, 8, 9]]

for row in matrix:
    total = 0
    for item in row:
        total += item
    print(row, "->", total)
