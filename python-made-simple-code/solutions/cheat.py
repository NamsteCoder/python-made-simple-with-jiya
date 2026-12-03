print(7 / 2, 7 // 2, 7 % 2, 2 ** 10)
print(round(3.14159, 2), abs(-5), max(3, 9), min(3, 9), sum([1, 2, 3]))
print(int("42") + 1, float("2.5") * 2, str(42) + "!", bool(0), bool("hi"))
s = "  Hello, World  "
print(s.strip().lower(), s.strip().upper(), s.strip().replace("World", "Jiya"))
t = "Python"
print(t[0], t[-1], t[0:3], t[::-1], len(t), "th" in t)
print("a,b,c".split(","), "-".join(["a", "b", "c"]), "hi".center(6, "*"))
name, price = "Tea", 12.5
print(f"{name} costs {price:.2f}", f"{name:<6}|{price:>8.2f}|", f"{1234567:,}")
nums = [3, 1, 2]
nums.append(4); nums.insert(0, 9); nums.remove(1); last = nums.pop()
print(nums, last, sorted(nums), nums[1:], len(nums))
print([n * n for n in range(5) if n % 2 == 0], {n: n * n for n in range(3)}, {c for c in "hello"} == set("hello"))
point = (3, 4); x, y = point; print(x, y)
a, b = {1, 2, 3}, {3, 4}
print(a | b, a & b, a - b)
d = {"a": 1}; d["b"] = 2
print(d.get("z", 0), list(d.keys()), list(d.values()), list(d.items()), "a" in d)
for i, v in enumerate(["x", "y"], start=1): print(i, v, end="; ")
print()
for p, q in zip([1, 2], "ab"): print(p, q, end="; ")
print()
print(list(range(5)), list(range(2, 10, 3)))
def area(w, h=1, *args, **kwargs): return w * h
print(area(3), area(3, h=4), (lambda v: v * 2)(5))
try:
    int("x")
except ValueError as error:
    print("Problem:", error)
else:
    print("no problem")
finally:
    print("always")
class Animal:
    def __init__(self, name): self.name = name
    def speak(self): return "..."
    def __str__(self): return f"Animal({self.name})"
class Dog(Animal):
    def speak(self): return "Woof"
print(Dog("Tommy"), Dog("Tommy").speak(), isinstance(Dog("T"), Animal))
import json, tempfile, os
from pathlib import Path
folder = Path(tempfile.mkdtemp()); f = folder / "notes.txt"
f.write_text("one\ntwo\n", encoding="utf-8")
with open(f, encoding="utf-8") as file:
    for line in file: print(line.strip(), end="; ")
print()
with open(f, "a", encoding="utf-8") as file: file.write("three\n")
print(f.read_text(encoding="utf-8").splitlines(), f.exists(), f.suffix, f.stem, f.name)
print(json.dumps({"a": [1, 2]}), json.loads('{"a": [1, 2]}')["a"])
def countdown(n):
    while n > 0:
        yield n
        n -= 1
print(list(countdown(3)), sorted(["pear", "fig"], key=len), sorted([3, 1, 2], reverse=True))
print(10 if 5 > 3 else 20, 3 == 3.0, 1 < 2 < 3, not True, None is None)
