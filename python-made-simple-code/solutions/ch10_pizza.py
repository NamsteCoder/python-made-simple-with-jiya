bill = 3 * 200 - 50
each = bill // 4
left_over = bill % 4
print("Bill:", bill)
print("Each friend pays:", each)
print("Left over:", left_over)

day = "Saturday"
is_weekend_offer = (day == "Saturday" or day == "Sunday") and bill >= 500
print("Weekend offer:", is_weekend_offer)
