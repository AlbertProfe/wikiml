# Find the best and the worst score with a for loop and a helper variable.
names = ["Ada", "Alan", "Grace", "Linus"]
scores = [88, 92, 75, 92]

best = 0
worst = 0
for i in range(len(scores)):
    if scores[i] > scores[best]:
        best = i
    if scores[i] < scores[worst]:
        worst = i

print("Best:", names[best], scores[best])
print("Worst:", names[worst], scores[worst])
