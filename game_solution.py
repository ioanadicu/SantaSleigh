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

# Loading images
grinchImage = PhotoImage(file="Images/grinch.png")
santaImage = PhotoImage(file="Images/santa.png")
giftImage = PhotoImage(file="Images/gift.png")
cloudUpImage = PhotoImage(file="Images/cloud_up.png") 
cloudDownImage = PhotoImage(file="Images/cloud_down.png") 

background_image = PhotoImage(file="Images/background.png")
canvas.create_image(0, 0, anchor="nw", image=background_image)

'''
Initializing and adding Santa to canvas
'''
santaY = (canvasHeight // 2) - (santaSize // 2)
santaX = 50
santaVelocity = 0

santa = canvas.create_image(santaX, santaY, anchor='nw', image=santaImage)

'''
Lists of clouds, obstacles, and gifts
'''
clouds = []
obstacles = []
gifts = []

'''
Functions
'''

'''
Clouds
'''
def create_clouds():
    startX = 0
    # 5 clouds on the top
    for _ in range(4):  # Adjust the number to control the amount of clouds
        x = startX
        startX = startX + 270
        y = rand(-40, -30)  # Top section
        
        cloud = canvas.create_image(x, y, anchor="nw", image=cloudUpImage)
        clouds.append(cloud)

    # 5 clouds on the bottom
    startX = 0
    for _ in range(4):  # Adjust the number to control the amount of clouds
        x = startX
        startX = startX + 267
        y = rand(320, 330)  # Bottom section
        
        cloud = canvas.create_image(x, y, anchor="nw", image=cloudDownImage)
        clouds.append(cloud)

def move_clouds():
    for cloud in clouds:
        canvas.move(cloud, -2, 0)  # Move clouds left at a slower speed than obstacles
        cloud_coords = canvas.bbox(cloud)

        # If the cloud moves off the screen to the left, reset it to the right side
        if cloud_coords[2] < 0:  # If the cloud is fully off the left edge
            new_x = canvasWidth + rand(0, 100)  # Reset to the right with some random offset
            new_y = cloud_coords[1]  # Keep the current y position
            canvas.coords(cloud, new_x, new_y)  # Move the cloud to the right side at the same y position

'''
Santa Physics
'''
def santa_physics():
    ''' 
    Physics for Santa's motion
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
    x = canvasWidth
    y = rand(120, canvasHeight - giftSize - 120)
    gift = canvas.create_image(x, y, anchor="nw", image=giftImage)
    gifts.append(gift)

def move_gifts():
    global santaCollision
    for gift in gifts:
        canvas.move(gift, -obstacleSpeed, 0)
        gift_coords = canvas.bbox(gift)
        santa_coords = canvas.bbox(santa)
        if (santa_coords[0] < gift_coords[2] and santa_coords[2] > gift_coords[0] and
            santa_coords[1] < gift_coords[3] and santa_coords[3] > gift_coords[1]):
            canvas.delete(gift)
            gifts.remove(gift)
        elif gift_coords[2] < 0:
            canvas.delete(gift)
            gifts.remove(gift)

'''
Obstacles
'''
def create_obstacle():
    x = canvasWidth
    y = rand(120, canvasHeight - obstacleHeight - 120)
    obstacle = canvas.create_image(x, y, anchor='nw', image=grinchImage)
    obstacles.append(obstacle)

def move_obstacles():
    global santaCollision
    for obstacle in obstacles:
        canvas.move(obstacle, -obstacleSpeed, 0)
        obstacle_coords = canvas.bbox(obstacle)
        santa_coords = canvas.bbox(santa)
        if (santa_coords[0] < obstacle_coords[2] and santa_coords[2] > obstacle_coords[0] and
            santa_coords[1] < obstacle_coords[3] and santa_coords[3] > obstacle_coords[1]):
            canvas.delete(obstacle)
            obstacles.remove(obstacle) 
            santaCollision = True
        elif obstacle_coords[2] < 0:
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
