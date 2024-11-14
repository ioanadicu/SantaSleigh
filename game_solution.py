'''
Imports
'''
from tkinter import Tk, Canvas  # Basic Tkinter imports
from time import sleep           # For adding delays in animations
from random import randint as rand  # For generating random numbers



'''
Defining constants  
'''
canvasWidth = 800
canvasHeight = 400
santaSize = 40
obstacleWidth = 30
obstacleHeight = 100
giftSize = 20
gravity = 0.4
jumpStrength = -0.4
obstacleSpeed = 5
isJumping = False   
maxVelocity = 5

  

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
    '''
    Start Santa's jump
    '''
    global santaVelocity, isJumping
    isJumping = True
    
def stop_jump(event):
    '''
    Stop Santa's jump
    '''
    global santaVelocity, isJumping
    isJumping = False



'''
Setting up controls
'''
window.bind("<KeyPress-space>", santa_jump)
window.bind("<KeyRelease-space>", stop_jump)



'''
Main game loop
'''
def game_loop():
    santa_physics()

    window.after(20, game_loop)

game_loop()
window.mainloop()