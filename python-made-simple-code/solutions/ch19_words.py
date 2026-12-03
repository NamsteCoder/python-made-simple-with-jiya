sentence = "the cat and the hat and the bat"
counts = {}

for word in sentence.split():
    counts[word] = counts.get(word, 0) + 1

print(counts)

pairs = []
for word, count in counts.items():
    pairs.append((count, word))
pairs.sort(reverse=True)

print("Most frequent:", pairs[0][1], "and", pairs[1][1])
