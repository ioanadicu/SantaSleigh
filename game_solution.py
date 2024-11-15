'''
Imports
'''
from tkinter import Tk, Canvas, PhotoImage  # Basic Tkinter imports
from time import sleep, time    # For adding delays in animations
from random import randint as rand  # For generating random numbers

'''
Defining constants  
'''
canvasWidth = 800
canvasHeight = 400
santaSize = 40
obstacleWidth = 40
obstacleHeight = 40
giftSize = 35
gravity = 0.4
jumpStrength = -0.4
obstacleSpeed = 5
isJumping = False   
maxVelocity = 5
lastGiftTime = time()
lastObstacleTime = time()
retrievingSpeed = -5
lives = 3
gameRunning = True
santaCollision = False
  
'''  
Initial setup
'''
window = Tk()
window.title("Santa's Sleigh Journey")
canvas = Canvas(window, width = canvasWidth, height = canvasHeight, bg = "lightblue")
canvas.pack()

grinchImage = PhotoImage(file = "grinch.png")
santaImage = PhotoImage(file = "santa.png")
giftImage = PhotoImage(file = "gift.png")

background_image = PhotoImage(file="background.png")
canvas.create_image(0, 0, anchor="nw", image=background_image)
'''
Initialising and adding santa to canvas
'''
santaY = (canvasHeight // 2) - (santaSize // 2)
santaX = 50
santaVelocity = 0

santa = canvas.create_image(santaX, santaY, anchor = 'nw', image = santaImage)

'''
Lists of obstacles and gifts
'''
cloud_colors = ["#ffffff", "#f5f5f5", "#ebebeb", "#e0e0e0", "#d6d6d6", "#ccf0ff", "#cceeff", "#e6f7ff"]
clouds = []
obstacles = []
gifts = []

'''
Functions
'''

def create_clouds():
    for _ in range(100):  # Number of cloud circles
        x = rand(0, canvasWidth)
        y = rand(canvasHeight - 100, canvasHeight)  # Place clouds on lower half
        radius = rand(50, 100)  # Random radius for variety
        color = cloud_colors[rand(0, len(cloud_colors) - 1)]
        
        # Create an oval (circle) to represent a cloud part and add to the list
        cloud = canvas.create_oval(x, y, x + radius, y + radius, fill=color, outline="")
        clouds.append(cloud)

        y = canvasHeight - y - 100
        cloud = canvas.create_oval(x, y, x + radius, y + radius, fill=color, outline="")
        clouds.append(cloud)

def move_clouds():
    for cloud in clouds:
        canvas.move(cloud, -2, 0)  # Move clouds left with speed 2
        cloud_coords = canvas.coords(cloud)

        # If the cloud is off-screen, reset its position to the right side
        if cloud_coords[2] < 0:  # If the right edge is off the screen
            x_offset = canvasWidth - cloud_coords[0]
            canvas.move(cloud, x_offset, 0)


'''
Santa
'''
def santa_physics():
    ''' 
    Physics for santa's motion
    '''
    global santaY, santaVelocity, lives, gameRunning  # We'll modify these global values
    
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
    elif santaY > canvasHeight - santaSize or santaCollision:
        santaY = canvasHeight - santaSize  # Snap to the bottom edge
        santaVelocity = 0
        lives -= 1  # Reduce a life when Santa hits the bottom

        # Pause the game and reset Santa to the center
        if lives > 0:
            gameRunning = False
            window.after(500, reset_santa_position)  # Pause briefly, then reset position
        else:
            gameRunning = False
            print("Game Over")  # Handle game over if needed
    # Moving Santa
    canvas.coords(santa, santaX, santaY)

def reset_santa_position():
    global santaY, gameRunning, santaCollision

    # Gradually move Santa back up to the center
    targetY = canvasHeight // 2 - santaSize // 2
    if santaY > targetY:
        santaY -= 5  # Move up by 5 pixels each step
        canvas.coords(santa, santaX, santaY)
        window.after(20, reset_santa_position)  # Continue moving up every 20ms
    else:
        santaY = targetY  # Snap to the center
        gameRunning = True
        santaCollision = False
        game_loop()  # Restart the game loop

def santa_jump(event):
    global santaVelocity, isJumping
    isJumping = True
    
def stop_jump(event):
    global santaVelocity, isJumping
    isJumping = False

'''
Gifts
'''
def create_gift():
    # Setting the gift on the right part of the screen at a random y
    x = canvasWidth
    y = rand(0, canvasHeight - giftSize)

    # Creating the shape and adding it into the list
    gift = canvas.create_image(x, y, anchor = "nw", image = giftImage)
    gifts.append(gift)

def move_gifts():
    global santaCollision
    for gift in gifts:
        canvas.move(gift, -obstacleSpeed, 0)

        # Check if Santa collides with any gift
        gift_coords = canvas.bbox(gift)
        santa_coords = canvas.bbox(santa)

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
Obstacles
'''
def create_obstacle():
    # Setting the obstacle on the right part of the screen at a random y
    x = canvasWidth
    y = rand(0, canvasHeight - obstacleHeight)

    # Creating the shape and adding it into the list
    obstacle = canvas.create_image(x, y, anchor='nw', image = grinchImage)
    obstacles.append(obstacle)

def move_obstacles():
    global santaCollision
    for obstacle in obstacles:
        canvas.move(obstacle, -obstacleSpeed, 0)

        # Check if Santa collides with any gift
        obstacle_coords = canvas.bbox(obstacle)
        santa_coords = canvas.bbox(santa)

        # Collision detection
        if (santa_coords[0] < obstacle_coords[2] and santa_coords[2] > obstacle_coords[0] and
            santa_coords[1] < obstacle_coords[3] and santa_coords[3] > obstacle_coords[1]):
            canvas.delete(obstacle)
            obstacles.remove(obstacle) 
            santaCollision = True
            

        # Remove obstacle if it moves off the screen
        elif obstacle_coords[2] < 0:  # If the right edge of the gift is off-screen
            canvas.delete(obstacle)
            obstacles.remove(obstacle)

'''
Setting up controls
'''
window.bind("<KeyPress-space>", santa_jump)
window.bind("<KeyRelease-space>", stop_jump)

'''
Main game loop
'''
def game_loop():
    global lastGiftTime, lastObstacleTime
    if gameRunning:
        move_clouds()
        santa_physics()
        move_gifts()
        move_obstacles()

        currentTime = time()
        if currentTime - lastGiftTime >= 3:
            create_gift()
            lastGiftTime = currentTime
        if currentTime - lastObstacleTime >= 5:
            create_obstacle()
            lastObstacleTime = currentTime
        window.after(20, game_loop)

create_clouds()
game_loop()
window.mainloop()