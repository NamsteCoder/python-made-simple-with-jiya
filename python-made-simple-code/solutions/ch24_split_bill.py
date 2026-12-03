def split_bill(total, people):
    return total // people, total % people


each, left_over = split_bill(1000, 3)
print(f"Each person pays {each} and {left_over} is left over.")
