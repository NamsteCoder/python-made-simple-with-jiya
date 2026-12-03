import functools
import time


def validate_positive(function):
    @functools.wraps(function)
    def wrapper(*args, **kwargs):
        for value in args:
            if isinstance(value, (int, float)) and value < 0:
                raise ValueError(f"{function.__name__} was given a negative number: {value}")
        return function(*args, **kwargs)

    return wrapper


def slow_down(seconds):
    def decorator(function):
        @functools.wraps(function)
        def wrapper(*args, **kwargs):
            time.sleep(seconds)
            return function(*args, **kwargs)

        return wrapper

    return decorator


@validate_positive
def deposit(balance, amount):
    return balance + amount


@validate_positive
def withdraw(balance, amount):
    return balance - amount


@slow_down(0.5)
def greet(name):
    return f"Hello, {name}"


print(deposit(1000, 250))
try:
    withdraw(1000, -50)
except ValueError as error:
    print("Refused:", error)

start = time.perf_counter()
print(greet("Asha"))
print(f"That took {time.perf_counter() - start:.1f} seconds")
print(deposit.__name__, greet.__name__)
