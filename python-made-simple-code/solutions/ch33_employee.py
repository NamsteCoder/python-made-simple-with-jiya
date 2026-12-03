class Employee:
    count = 0

    def __init__(self, name, monthly_salary):
        if not Employee.is_valid_salary(monthly_salary):
            raise ValueError("Salary must be more than zero")
        self.name = name
        self.monthly_salary = monthly_salary
        Employee.count += 1

    def yearly_salary(self):
        return self.monthly_salary * 12

    @classmethod
    def from_csv_line(cls, line):
        name, salary = line.split(",")
        return cls(name.strip(), int(salary))

    @classmethod
    def headcount(cls):
        return cls.count

    @staticmethod
    def is_valid_salary(amount):
        return amount > 0


asha = Employee.from_csv_line("Asha,40000")
ravi = Employee("Ravi", 35000)
print(asha.name, asha.yearly_salary())
print("Headcount:", Employee.headcount())

try:
    Employee("Nobody", 0)
except ValueError as error:
    print("Refused:", error)
print("Headcount:", Employee.headcount())
