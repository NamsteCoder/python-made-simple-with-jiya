employees = [
    {"name": "Asha", "department": "Sales", "salary": 50000},
    {"name": "Ravi", "department": "Accounts", "salary": 45000},
    {"name": "Meera", "department": "Sales", "salary": 65000},
    {"name": "John", "department": "Accounts", "salary": 52000},
]

ordered = sorted(employees, key=lambda e: (e["department"], -e["salary"]))

for employee in ordered:
    print(employee["department"], employee["name"], employee["salary"])
