window_height = 100
robot = {"x": 20, "width": 30, "height": 20}
robot_top = window_height - robot["height"]
item_size = 10
fall_speed = 10

# frame -> (kind, x): in a real game the x would be random
spawns = {0: ("coin", 25), 2: ("monster", 80), 3: ("coin", 70), 6: ("monster", 30)}
robot_moves = {8: 60}  # at frame 8 the player has moved the robot to x = 60

items = []
score = 0
lives = 3

for frame in range(17):
    if frame in robot_moves:
        robot["x"] = robot_moves[frame]
    if frame in spawns:
        kind, x = spawns[frame]
        items.append({"kind": kind, "x": x, "y": 0})

    for item in items[:]:
        item["y"] += fall_speed
        over_robot = item["y"] + item_size > robot_top
        sideways = robot["x"] < item["x"] + item_size and item["x"] < robot["x"] + robot["width"]
        if over_robot and sideways:
            items.remove(item)
            if item["kind"] == "coin":
                score += 1
            else:
                lives -= 1
            print(f"frame {frame}: caught a {item['kind']}. score {score}, lives {lives}")
        elif item["y"] >= window_height:
            items.remove(item)
            print(f"frame {frame}: a {item['kind']} fell off the screen")

print("final: score", score, "lives", lives)
