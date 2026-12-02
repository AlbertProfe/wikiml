def line(width, char):
    print(char * width)

def box(width, height, char):
    for i in range(height):
        line(width, char)

box(6, 3, "#")
