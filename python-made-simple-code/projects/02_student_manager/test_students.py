import students as db


def test_roll_numbers_count_up_from_101():
    records = []
    assert db.add_student(records, "asha rao")["roll"] == 101
    assert db.add_student(records, "ravi")["roll"] == 102


def test_average_of_no_marks_is_none():
    records = []
    assert db.average(db.add_student(records, "asha")) is None


def test_grade_boundaries():
    assert [db.grade(mark) for mark in [80, 79.9, 60, 40, 39.9, None]] == [
        "A", "B", "B", "C", "F", "-",
    ]
