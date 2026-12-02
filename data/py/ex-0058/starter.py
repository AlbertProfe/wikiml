matrix = [[1, 2, 3],
          [4, 5, 6],
          [7, 8, 9]]

print(matrix[0])        # first row
print(matrix[1][2])     # row 1, column 2
matrix[2][0] = 70
print(matrix[2])

for row in matrix:
    for item in row:
        print(item, end=" ")
    print()
