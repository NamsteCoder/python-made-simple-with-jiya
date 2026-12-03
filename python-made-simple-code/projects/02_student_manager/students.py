"""Student records: every function works on a list of dictionaries.

A student looks like this:
    {"roll": 101, "name": "Asha Rao", "marks": {"Maths": 88, "Science": 92}}
"""

SUBJECTS = ["Maths", "Science", "English"]
PASS_MARK = 40
FIRST_ROLL = 101


def next_roll(students):
    """Return the roll number for a new student."""
    if not students:
        return FIRST_ROLL
    return max([student["roll"] for student in students]) + 1


def add_student(students, name):
    """Add a student with no marks yet. Return the new record."""
    student = {"roll": next_roll(students), "name": name.strip().title(), "marks": {}}
    students.append(student)
    return student


def find_by_roll(students, roll):
    """Return the student with this roll number, or None."""
    for student in students:
        if student["roll"] == roll:
            return student
    return None


def search_by_name(students, text):
    """Return the students whose names contain the text, ignoring case."""
    text = text.strip().lower()
    return [student for student in students if text in student["name"].lower()]


def set_mark(student, subject, mark):
    """Record one mark. Return True if it was accepted."""
    if subject not in SUBJECTS or not 0 <= mark <= 100:
        return False
    student["marks"][subject] = mark
    return True


def remove_student(students, roll):
    """Delete a student. Return True if the student existed."""
    student = find_by_roll(students, roll)
    if student is None:
        return False
    students.remove(student)
    return True


def average(student):
    """Return the student's average mark, or None if there are no marks."""
    marks = student["marks"].values()
    if not marks:
        return None
    return sum(marks) / len(marks)


def grade(average_mark):
    """Convert an average mark to a grade letter."""
    if average_mark is None:
        return "-"
    if average_mark >= 80:
        return "A"
    if average_mark >= 60:
        return "B"
    if average_mark >= PASS_MARK:
        return "C"
    return "F"


def ranked(students):
    """Return students who have marks, best average first."""
    with_marks = [student for student in students if student["marks"]]
    return sorted(with_marks, key=lambda student: average(student), reverse=True)


def class_summary(students):
    """Return a dictionary of statistics for the whole class."""
    order = ranked(students)
    averages = [average(student) for student in order]
    grades = {}
    for value in averages:
        letter = grade(value)
        grades[letter] = grades.get(letter, 0) + 1
    return {
        "students": len(students),
        "with_marks": len(order),
        "class_average": sum(averages) / len(averages) if averages else None,
        "topper": order[0]["name"] if order else None,
        "passed": len([value for value in averages if value >= PASS_MARK]),
        "grades": grades,
    }
