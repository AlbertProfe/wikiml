words = "the model saw the data and the model learned".split()

counts = {}
for word in words:
    if word not in counts:
        counts[word] = 0
    counts[word] += 1

print(counts)
