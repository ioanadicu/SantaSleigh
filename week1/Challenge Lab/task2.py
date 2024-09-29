from statistics import mean

print("You will have to enter 3 numbers.", '\n')

a = int(input("Please enter the first number: "))
b = int(input("Please enter the second number: "))
c = int(input("Please enter the third number: "))

print('\n')

print("The sum of the three numbers is: ", a + b + c)
print("The product of the three numbers is: ", a * b * c)
print("The average of the three numbers is: ", (a + b + c) / 3)
print("The maximum of the three numbers is: ", max(a, b, c))
print("The minimum of the three numbers is: ", min(a, b, c))