# 1. one step of 10 pixels per key press
presses = ["right", "right", "left", "right"]
x = 0
for key in presses:
    print(key)
    x += 10 if key == "right" else -10
print("x after the presses:", x)

# 2. hold the key: flags are set on KEYDOWN and cleared on KEYUP
events_by_frame = {
    1: [("KEYDOWN", "right")],
    5: [("KEYUP", "right")],
    6: [("KEYDOWN", "left")],
    8: [("KEYUP", "left")],
}
x = 0
to_right = False
to_left = False
for frame in range(10):
    for event_type, key in events_by_frame.get(frame, []):
        if event_type == "KEYDOWN":
            if key == "left":
                to_left = True
            if key == "right":
                to_right = True
        if event_type == "KEYUP":
            if key == "left":
                to_left = False
            if key == "right":
                to_right = False
    if to_right:
        x += 2
    if to_left:
        x -= 2
    print(f"frame {frame}: x={x}")
