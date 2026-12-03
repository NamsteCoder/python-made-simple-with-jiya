class Invoice:
    next_number = 1001

    def __init__(self, customer):
        self.customer = customer
        self.number = f"INV-{Invoice.next_number}"
        Invoice.next_number += 1

    def __str__(self):
        return f"{self.number} for {self.customer}"


for customer in ["Asha", "Ravi", "Meera"]:
    print(Invoice(customer))

print("Next number:", Invoice.next_number)
