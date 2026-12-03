bill = 1000
share = round(bill / 3, 2)
print("Each share:", share)
print("Three shares:", share * 3)
# The three rounded shares are one paisa short of the bill.
# A real billing app works in whole paise and gives the
# leftover paisa to one person, so the shares always add up.
