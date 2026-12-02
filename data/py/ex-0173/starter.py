import math

centre_x, centre_y = 320, 240
radius = 100
robot_width, robot_height = 64, 48


def position(angle):
    """Top-left corner of the robot when it is at this angle (in radians)."""
    x = centre_x + math.cos(angle) * radius - robot_width / 2
    y = centre_y + math.sin(angle) * radius - robot_height / 2
    return x, y


for quarter in range(4):
    angle = quarter * math.pi / 2
    x, y = position(angle)
    print(f"angle {angle:.2f}: ({x:.1f}, {y:.1f})")

frames_per_lap = round(2 * math.pi / 0.01)  # the angle grows by 0.01 per frame
print(frames_per_lap, "frames for a full circle")
print(f"{frames_per_lap / 60:.1f} seconds at 60 frames per second")
