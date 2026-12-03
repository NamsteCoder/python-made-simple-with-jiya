seen = set()

while True:
    word = input("Word: ").strip().lower()
    if word == "done":
        break
    if word in seen:
        print("Seen before!")
    seen.add(word)

print("Different words:", len(seen))
