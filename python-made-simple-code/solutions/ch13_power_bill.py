units = int(input("Units used: "))

if units <= 100:
    bill = units * 3
elif units <= 300:
    bill = 100 * 3 + (units - 100) * 5
else:
    bill = 100 * 3 + 200 * 5 + (units - 300) * 8

print("Bill:", bill)
