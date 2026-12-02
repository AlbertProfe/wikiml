# pygame: (0, 0) is the top-left corner, x grows to the right, y grows DOWN
window_width, window_height = 640, 480
robot_width, robot_height = 64, 48  # what robot.get_width() and get_height() would return

corners = {
    "top left": (0, 0),
    "top right": (window_width, 0),
    "bottom left": (0, window_height),
    "bottom right": (window_width, window_height),
}
for name, position in corners.items():
    print(name, position)

# blit() wants the top-left corner of the image, so subtract half its size
x = window_width / 2 - robot_width / 2
y = window_height / 2 - robot_height / 2
print("centred:", (x, y))
print("standing on the floor:", (0, window_height - robot_height))
