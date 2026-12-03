class SavingsAccount:
    OVERDRAFT_LIMIT = 0

    def __init__(self, balance):
        self.balance = balance

    def withdraw(self, amount):
        if self.balance - amount < -self.OVERDRAFT_LIMIT:
            return False
        self.balance -= amount
        return True


class PremiumAccount(SavingsAccount):
    OVERDRAFT_LIMIT = 1000


savings = SavingsAccount(500)
print(savings.withdraw(1200), savings.balance)

premium = PremiumAccount(500)
print(premium.withdraw(1200), premium.balance)
print(premium.withdraw(500), premium.balance)
