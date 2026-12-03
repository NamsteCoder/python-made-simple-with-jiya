"""Project 1: a multiple-choice quiz game."""

import random

QUESTIONS = [
    {
        "text": "Which symbol starts a comment in Python?",
        "options": ["//", "#", "--", "/*"],
        "answer": "#",
        "topic": "basics",
    },
    {
        "text": "What is the result of 7 // 2?",
        "options": ["3.5", "3", "4", "1"],
        "answer": "3",
        "topic": "operators",
    },
    {
        "text": "Which data type is written with square brackets?",
        "options": ["tuple", "set", "list", "dictionary"],
        "answer": "list",
        "topic": "collections",
    },
    {
        "text": "Which keyword leaves a loop immediately?",
        "options": ["stop", "exit", "continue", "break"],
        "answer": "break",
        "topic": "loops",
    },
    {
        "text": "What does len('Jiya') return?",
        "options": ["3", "4", "5", "an error"],
        "answer": "4",
        "topic": "basics",
    },
    {
        "text": "Which collection cannot contain duplicate values?",
        "options": ["list", "tuple", "set", "string"],
        "answer": "set",
        "topic": "collections",
    },
]
LETTERS = ["a", "b", "c", "d"]
QUESTIONS_PER_GAME = 5
PASS_MARK = 60

print("=" * 40)
print("        PYTHON QUIZ")
print("=" * 40)

name = input("Your name: ").strip().title()
while name == "":
    name = input("Please type your name: ").strip().title()

play_again = "y"
best_score = 0
games_played = 0

while play_again == "y":
    questions = QUESTIONS.copy()
    random.shuffle(questions)
    questions = questions[:QUESTIONS_PER_GAME]

    score = 0
    wrong = []
    weak_topics = set()

    for number, question in enumerate(questions, start=1):
        print(f"\nQuestion {number} of {len(questions)}")
        print(question["text"])

        options = question["options"].copy()
        random.shuffle(options)
        for letter, option in zip(LETTERS, options):
            print(f"  {letter}) {option}")

        choice = input("Your answer (a-d): ").strip().lower()
        while choice not in LETTERS:
            choice = input("Please type a, b, c or d: ").strip().lower()

        chosen = options[LETTERS.index(choice)]
        if chosen == question["answer"]:
            print("Correct!")
            score += 1
        else:
            print(f"Not quite. The answer is: {question['answer']}")
            wrong.append((question["text"], chosen, question["answer"]))
            weak_topics.add(question["topic"])

    percent = score * 100 // len(questions)
    games_played += 1
    if score > best_score:
        best_score = score

    print("\n" + "-" * 40)
    print(f"{name}, you scored {score} out of {len(questions)} ({percent}%)")
    if percent == 100:
        print("Perfect score!")
    elif percent >= PASS_MARK:
        print("Well done, you passed.")
    else:
        print("Keep practising. You will get there.")

    if wrong:
        print("\nReview:")
        for text, chosen, answer in wrong:
            print(f"- {text}")
            print(f"  You said: {chosen}. Correct: {answer}")
        print("Topics to revise:", ", ".join(sorted(weak_topics)))

    play_again = input("\nPlay again? (y/n): ").strip().lower()
    while play_again not in ("y", "n"):
        play_again = input("Please type y or n: ").strip().lower()

print(f"\nGames played: {games_played}. Best score: {best_score}.")
print(f"Goodbye, {name}!")
