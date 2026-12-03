class AccountError(Exception):
    """Base class for everything that can go wrong with an account."""


class InvalidAmountError(AccountError):
    pass


class InsufficientFundsError(AccountError):
    pass


class BankAccount:
    def __init__(self, balance):
        self.balance = balance

    def withdraw(self, amount):
        if amount <= 0:
            raise InvalidAmountError("The amount must be more than zero")
        if amount > self.balance:
            raise InsufficientFundsError(f"Only {self.balance} is available")
        self.balance -= amount


def main():
    account = BankAccount(1000)
    while True:
        text = input("Withdraw (or done): ").strip()
        if text == "done":
            break
        try:
            account.withdraw(int(text))
        except ValueError:
            print("Please type a whole number.")
        except AccountError as error:
            print(f"Not done: {error}.")
        else:
            print("Balance is now", account.balance)
    print("Goodbye. Final balance:", account.balance)


main()
