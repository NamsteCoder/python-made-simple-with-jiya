"""Project 2: Student Management System. Run this file."""

import storage
import students as db


def read_text(prompt):
    """Ask until the user types something."""
    text = input(prompt).strip()
    while text == "":
        text = input("This cannot be empty. " + prompt).strip()
    return text


def read_number(prompt, low, high):
    """Ask until the user types a whole number from low to high."""
    while True:
        text = input(prompt).strip()
        if text.isdigit() and low <= int(text) <= high:
            return int(text)
        print(f"Please type a whole number from {low} to {high}.")


def show_student(student):
    marks = ", ".join([f"{subject} {mark}" for subject, mark in student["marks"].items()])
    value = db.average(student)
    shown = f"{value:.1f}" if value is not None else "-"
    print(f"{student['roll']}  {student['name']:<16}{shown:>6}  {db.grade(value)}  {marks}")


def choose_student(records):
    """Ask for a roll number and return the student, or None."""
    roll = read_number("Roll number: ", 1, 9999)
    student = db.find_by_roll(records, roll)
    if student is None:
        print(f"No student has roll number {roll}.")
    return student


def add(records):
    student = db.add_student(records, read_text("Student's name: "))
    print(f"Added {student['name']} with roll number {student['roll']}.")


def enter_marks(records):
    student = choose_student(records)
    if student is None:
        return
    for subject in db.SUBJECTS:
        db.set_mark(student, subject, read_number(f"{subject} (0-100): ", 0, 100))
    print(f"Marks saved for {student['name']}.")


def list_all(records):
    if not records:
        print("No students yet.")
        return
    for student in records:
        show_student(student)


def search(records):
    found = db.search_by_name(records, read_text("Name contains: "))
    if not found:
        print("No match.")
    for student in found:
        show_student(student)


def delete(records):
    student = choose_student(records)
    if student is None:
        return
    if input(f"Delete {student['name']}? (y/n): ").strip().lower() == "y":
        db.remove_student(records, student["roll"])
        print("Deleted.")
    else:
        print("Nothing was deleted.")


def report(records):
    summary = db.class_summary(records)
    print(f"Students: {summary['students']} ({summary['with_marks']} with marks)")
    if summary["class_average"] is None:
        print("No marks have been entered yet.")
        return
    print(f"Class average: {summary['class_average']:.1f}")
    print(f"Topper: {summary['topper']}")
    print(f"Passed: {summary['passed']} of {summary['with_marks']}")
    for letter in sorted(summary["grades"]):
        print(f"  Grade {letter}: {summary['grades'][letter]}")
    print("Ranking:")
    for position, student in enumerate(db.ranked(records), start=1):
        print(f"  {position}. {student['name']} ({db.average(student):.1f})")


MENU = [
    "Add a student",
    "Enter marks",
    "List all students",
    "Search by name",
    "Delete a student",
    "Class report",
]


def main():
    records = storage.load_students()
    print(f"Loaded {len(records)} students.")
    while True:
        print("\n--- STUDENT MANAGEMENT ---")
        for number, label in enumerate(MENU, start=1):
            print(f"{number}. {label}")
        print("0. Quit")
        choice = read_number("Choose: ", 0, len(MENU))
        if choice == 0:
            storage.save_students(records)
            print(f"Saved {len(records)} students. Goodbye!")
            break
        elif choice == 1:
            add(records)
        elif choice == 2:
            enter_marks(records)
        elif choice == 3:
            list_all(records)
        elif choice == 4:
            search(records)
        elif choice == 5:
            delete(records)
        else:
            report(records)


if __name__ == "__main__":
    main()
