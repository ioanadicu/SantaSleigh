def printState():
    print("Red Light is " + redLight)
    print("Yellow Light is " + yellowLight)
    print("Green Light is " + greenLight)

redLight = "blinking"
yellowLight = "off"
greenLight = "off"

printState()

def PedesrianCrossing():
    if redLight == "blinking" and greenLight == "off" and yellowLight == "off":
        print("Pedestrians must wait (preparing for vehicles to move)")
    elif redLight == "on" and greenLight == "off" and yellowLight == "off":
        print("Pedestrians can cross")
    elif greenLight == "on" and yellowLight == "off" and redLight == "off":
        print("Vehicles can move")
    elif yellowLight == "on" and greenLight == "off" and redLight == "off":
        print("Prepare to stop")
    else:
        print("The traffic light is broken")