number = 29

for divisor in range(2, number):
    if number % divisor == 0:
        print(number, "is not prime:", divisor, "divides it")
        break
else:
    print(number, "is prime")
