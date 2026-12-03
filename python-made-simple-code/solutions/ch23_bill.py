def bill(price, quantity, tax_percent):
    subtotal = price * quantity
    print(subtotal + subtotal * tax_percent / 100)


bill(200, 3, 5)
bill(3, 200, 5)     # price and quantity swapped: same answer, so nobody notices
bill(5, 3, 200)     # price and tax swapped: a wrong answer that looks possible
# Python cannot know that I mixed up the order. I would spot it by
# calling with keyword arguments, bill(price=200, quantity=3, tax_percent=5),
# and by testing with values whose correct answer I know.
