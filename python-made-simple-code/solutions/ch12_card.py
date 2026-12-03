name = input("Full name: ").strip()
mobile = input("Mobile number: ").strip()

words = name.split()
initials = words[0][0] + words[-1][0]

print("Name:     ", name.title())
print("Initials: ", initials.upper())
print("Mobile:   ", "*" * 7 + mobile[-3:])
print("Mobile OK:", len(mobile) == 10 and mobile.isdigit())
