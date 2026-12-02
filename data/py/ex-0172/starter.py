def step(x, velocity, image_width, window_width):
    """One frame: move, then bounce off the left or the right wall."""
    x += velocity
    if velocity > 0 and x + image_width >= window_width:
        velocity = -velocity
    if velocity < 0 and x <= 0:
        velocity = -velocity
    return x, velocity


window_width = 20  # a tiny "window", so the whole trip fits on the page
image_width = 5
x, velocity = 0, 1

for frame in range(1, 41):
    old_velocity = velocity
    x, velocity = step(x, velocity, image_width, window_width)
    if velocity != old_velocity:
        print(f"frame {frame}: x={x}, bounce, velocity is now {velocity}")
print(f"after 40 frames: x={x}, velocity={velocity}")
