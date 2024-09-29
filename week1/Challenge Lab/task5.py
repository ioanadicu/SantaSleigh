number = float(input("Please enter a floating-point number: "))

# 1 - Print the number rounded to 2 decimal places.

roundedNumber = round(number, 2)
print("The number rounded to 2 decimal places is: ", roundedNumber)


# 2 - Print the number in scientific notation.
scientificNumber = format(number, ".2e")
print("The number in scientific notation is: ", scientificNumber)


# 3 - Print the number as a percentage.
percentageNumber = format(number, ".2%")
print("The number as a percentage is: ", percentageNumber)