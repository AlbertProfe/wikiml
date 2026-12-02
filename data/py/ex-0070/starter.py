# Count words with a dictionary, then report the most frequent one.
text = "to be or not to be that is the question"

counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1

print(counts)

top_word = ""
for word in counts:
    if top_word == "" or counts[word] > counts[top_word]:
        top_word = word
print("Most frequent:", top_word, counts[top_word])
