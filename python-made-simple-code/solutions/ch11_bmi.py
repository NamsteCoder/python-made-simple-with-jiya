weight = float(input("Weight in kg: "))
height = float(input("Height in metres: "))
bmi = weight / height ** 2
print("BMI:", round(bmi, 1))
