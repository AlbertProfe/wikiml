image_width, image_height = 4, 4  # a tiny robot, to keep the numbers small
robot_x = 0
robot_y = 0
target_x = 0
target_y = 0

events_by_frame = {
    0: [("MOUSEMOTION", (10, 6))],
    5: [("MOUSEBUTTONDOWN", (10, 6), 1)],
    6: [("MOUSEMOTION", (2, 2))],
}

for frame in range(12):
    for event in events_by_frame.get(frame, []):
        if event[0] == "MOUSEMOTION":
            target_x = event[1][0] - image_width // 2
            target_y = event[1][1] - image_height // 2
        if event[0] == "MOUSEBUTTONDOWN":
            print("you pressed the button number", event[2], "at location", event[1])

    if robot_x > target_x:
        robot_x -= 1
    if robot_x < target_x:
        robot_x += 1
    if robot_y > target_y:
        robot_y -= 1
    if robot_y < target_y:
        robot_y += 1
    print(f"frame {frame}: robot at ({robot_x}, {robot_y}), target ({target_x}, {target_y})")
