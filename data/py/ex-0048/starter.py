# Write a log with "w" (start fresh), add to it with "a", then read it back.
with open("log.txt", "w") as f:
    f.write("training started\n")

with open("log.txt", "a") as f:
    f.write("epoch 1: loss 0.92\n")
    f.write("epoch 2: loss 0.61\n")

with open("log.txt") as f:
    lines = f.readlines()

print("Lines in the log:", len(lines))
print(lines[-1].strip())
