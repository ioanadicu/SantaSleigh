'''
Imports
'''
from tkinter import Tk, Canvas  # Basic Tkinter imports
from time import sleep, time    # For adding delays in animations
from random import randint as rand  # For generating random numbers



'''
Defining constants  
'''
canvasWidth = 800
canvasHeight = 400
santaSize = 40
obstacleWidth = 30
obstacleHeight = 100
giftSize = 35
gravity = 0.4
jumpStrength = -0.4
obstacleSpeed = 5
isJumping = False   
maxVelocity = 5
lastGiftTime = time()
  

'''  
Initial setup
'''
window = Tk()
window.title("Santa's Sleigh Journey")
canvas = Canvas(window, width = canvasWidth, height = canvasHeight, bg = "blue")
canvas.pack()



'''
Initialising and adding santa to canvas
'''
santaY = (canvasHeight // 2) - (santaSize // 2)
santaX = 50
santaVelocity = 0

santa = canvas.create_rectangle(santaX, santaY, santaX + santaSize, santaY + santaSize, fill = "red")



'''
Lists of obstacles and gifts
'''
obstacles = []
gifts = []



'''
Functions
'''
def santa_physics():
    ''' 
    Physics for santa's motion
    '''
    global santaY, santaVelocity  # We'll modify these global values
    
    # Elevate or apply gravity
    if isJumping:
        santaVelocity += jumpStrength
    else:
        santaVelocity += gravity

    # Limiting maximum speed for better control
    if santaVelocity > maxVelocity:
        santaVelocity = maxVelocity 
    elif santaVelocity < -maxVelocity:
        santaVelocity = -maxVelocity  

    # Update Santa's y coordinate
    santaY += santaVelocity

    # Ensure Santa is within the canvas bound
    if santaY < 0:
        santaY = 0
        santaVelocity = 0
    elif santaY > canvasHeight - santaSize:
        santaY = canvasHeight - santaSize
        santaVelocity = 0  

    # Moving Santa
    canvas.coords(santa, santaX, santaY, santaX + santaSize, santaY + santaSize)

def santa_jump(event):
    global santaVelocity, isJumping
    isJumping = True
    
def stop_jump(event):
    global santaVelocity, isJumping
    isJumping = False

def create_gift():
    # Setting the gift on the right part of the screen at a random y
    x = canvasWidth
    y = rand(0, canvasHeight - giftSize)

    # Creating the shape and adding it into the list
    gift = canvas.create_rectangle(x, y, x + giftSize, y + giftSize)
    gifts.append(gift)

def move_gifts():
    for gift in gifts:
        canvas.move(gift, -obstacleSpeed, 0)

        # Check if Santa collides with any gift
        gift_coords = canvas.coords(gift)
        santa_coords = canvas.coords(santa)

        # Collision detection
        if (santa_coords[0] < gift_coords[2] and santa_coords[2] > gift_coords[0] and
            santa_coords[1] < gift_coords[3] and santa_coords[3] > gift_coords[1]):
            canvas.delete(gift)
            gifts.remove(gift)  # Remove collected gift

        # Remove gift if it moves off the screen
        elif gift_coords[2] < 0:  # If the right edge of the gift is off-screen
            canvas.delete(gift)
            gifts.remove(gift)

'''
Setting up controls
'''
window.bind("<KeyPress-space>", santa_jump)
window.bind("<KeyRelease-space>", stop_jump)



'''
Main game loop
'''
def game_loop():
    global lastGiftTime

    santa_physics()
    move_gifts()

    currentTime = time()
    if currentTime - lastGiftTime >= 2:
        create_gift()
        lastGiftTime = currentTime

    window.after(20, game_loop)

game_loop()
window.mainloop()