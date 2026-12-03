"""Save the student records to a JSON file and load them back."""

import json

DATA_FILE = "students.json"


def load_students(path=DATA_FILE):
    """Return the saved records, or an empty list if there is no usable file."""
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print(f"{path} is damaged. Starting with an empty list.")
        return []


def save_students(students, path=DATA_FILE):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(students, file, indent=2)
