# Import necessary modules
from tkinter import Tk, Canvas, PhotoImage, Button, Entry, Label
from time import time  # For timing control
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
score = 0
gameRunning = True
santaCollision = False
lastScoreTime = time()
heartSize = 20
player_name = ""
leaderboard_data = []

'''  
Initial setup
'''
window = Tk()
window.title("Santa's Sleigh Journey")
#main_canvas = Canvas(window, width=canvasWidth, height=canvasHeight, bg="lightblue")
#main_canvas.pack()

# Loading images
heartImage = PhotoImage(file="Images/heart.png")
lostHeartImage = PhotoImage(file="Images/empty_heart.png")
grinchImage = PhotoImage(file="Images/grinch.png")
santaImage = PhotoImage(file="Images/santa.png")
giftImage = PhotoImage(file="Images/gift.png")
cloudUpImage = PhotoImage(file="Images/cloud_up.png")
cloudDownImage = PhotoImage(file="Images/cloud_down.png")
background_image = PhotoImage(file="Images/background.png")

# Game canvas (used after "Play" button is clicked)
game_canvas = None
main_canvas = None

# Global variables for buttons
play_button = None
settings_button = None
clouds = []
obstacles = []
gifts = []
hearts = []
santa = None
back_button = None

'''
Front Screen
'''
def show_front_screen():
    global play_button, settings_button, player_entry, main_canvas
    
    # Reinitialize main_canvas

    main_canvas = Canvas(window, width=canvasWidth, height=canvasHeight, bg="lightblue")
    main_canvas.pack()
    # Display background image
    main_canvas.create_image(0, 0, anchor="nw", image=background_image)

    # Add title
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 4,
        text="Santa's Sleigh Journey",
        font=("Arial Bold", 24),
        fill="white",
    )

    # Add name entry
    name_label = Label(window, text="Enter Your Name:", font=("Arial Bold", 12))
    name_label.place(x=canvasWidth // 2 - 80, y=canvasHeight // 2 - 50)
    player_entry = Entry(window, font=("Arial", 12))
    player_entry.place(x=canvasWidth // 2 - 80, y=canvasHeight // 2 - 20)

    # Add "Play" button
    play_button = Button(
        window,
        text="Play",
        font=("Arial Bold", 14),
        bg="green",
        fg="white",
        command=start_game
    )
    play_button.place(x=canvasWidth // 2 - 50, y=canvasHeight // 2 + 10)

    # Add "Settings" button
    settings_button = Button(
        window,
        text="Settings",
        font=("Arial Bold", 14),
        bg="blue",
        fg="white",
        command=show_settings
    )
    settings_button.place(x=canvasWidth // 2 - 50, y=canvasHeight // 2 + 40)


def hide_front_screen():
    """Hides the front screen elements."""
    global play_button, settings_button
    main_canvas.delete("all")
    if play_button:
        play_button.destroy()
    if settings_button:
        settings_button.destroy()

def show_settings():
    global back_button
    # Clear front screen
    hide_front_screen()

    # Add settings placeholder text
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 4,
        text="Settings (Coming Soon)",
        font=("Arial Bold", 24),
        fill="white",
    )

    # Add "Back" button to return to the front screen
    back_button = Button(
        window,
        text="Back",
        font=("Arial Bold", 14),
        bg="red",
        fg="white",
        command=hide_settings
    )
    back_button.place(x=canvasWidth // 2 - 50, y=canvasHeight // 2)

def hide_settings():
    """Hides the settings screen and Back button."""
    global back_button
    main_canvas.delete("all")
    if back_button:
        back_button.destroy()  # Remove the Back button
    show_front_screen()

'''
Game Over Screen
'''
def show_game_over_screen():
    global back_to_front_button, view_leaderboard_button, leaderboard_data, player_name, score
    game_canvas.pack_forget()

    # Save the player's score to the leaderboard
    if player_name and score > 0:
        leaderboard_data.append((player_name, score))
        leaderboard_data.sort(key=lambda x: x[1], reverse=True)  # Sort by score in descending order
        leaderboard_data = leaderboard_data[:10]  # Keep only the top 10 entries

    # Debugging: Print the leaderboard data
    print("Updated Leaderboard:", leaderboard_data)

    # Create a new canvas for the "Game Over" screen
    game_over_canvas = Canvas(window, width=canvasWidth, height=canvasHeight, bg="black")
    game_over_canvas.pack()


    # Display "Game Over" text and score
    game_over_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 4,
        text="Oh No! You Died!",
        font=("Arial Bold", 28),
        fill="red"
    )
    game_over_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 - 20,
        text=f"Your Score: {score}",
        font=("Arial Bold", 20),
        fill="white"
    )

    # Add button to return to the main page
    back_to_front_button = Button(
        window,
        text="Main Menu",
        font=("Arial Bold", 14),
        bg="green",
        fg="white",
        command=lambda: back_to_main_menu(game_over_canvas)
    )
    back_to_front_button.place(x=canvasWidth // 2 - 80, y=canvasHeight // 2 + 20)

    # Add button to view the leaderboard
    view_leaderboard_button = Button(
        window,
        text="View Leaderboard",
        font=("Arial Bold", 14),
        bg="blue",
        fg="white",
        command=lambda: show_leaderboard(game_over_canvas)
    )
    view_leaderboard_button.place(x=canvasWidth // 2 - 90, y=canvasHeight // 2 + 60)

def back_to_main_menu(game_over_canvas):
    """Transition back to the main menu from the Game Over screen."""
    global back_to_front_button, view_leaderboard_button

    # Clear the game over canvas
    game_over_canvas.pack_forget()

    # Destroy any leftover buttons
    if back_to_front_button:
        back_to_front_button.destroy()
    if view_leaderboard_button:
        view_leaderboard_button.destroy()

    # Show the front screen
    show_front_screen()


'''
Leaderboard Screen
'''
def show_leaderboard(game_over_canvas):
    """Display the leaderboard with top scores."""
    global back_to_game_over_button
    game_over_canvas.pack_forget()

    # Create a new canvas for the leaderboard screen
    leaderboard_canvas = Canvas(window, width=canvasWidth, height=canvasHeight, bg="black")
    leaderboard_canvas.pack()

    # Display leaderboard title
    leaderboard_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 8,
        text="Leaderboard",
        font=("Arial Bold", 28),
        fill="gold"
    )

    # Display the top 10 scores
    for i, (name, score) in enumerate(leaderboard_data):
        leaderboard_canvas.create_text(
            canvasWidth // 4,
            canvasHeight // 4 + i * 30,
            text=f"{i + 1}. {name}",
            font=("Arial", 16),
            fill="white"
        )
        leaderboard_canvas.create_text(
            3 * canvasWidth // 4,
            canvasHeight // 4 + i * 30,
            text=f"{score}",
            font=("Arial", 16),
            fill="white"
        )

    # Display placeholders for empty leaderboard spots
    for i in range(len(leaderboard_data), 10):
        leaderboard_canvas.create_text(
            canvasWidth // 4,
            canvasHeight // 4 + i * 30,
            text=f"{i + 1}. --",
            font=("Arial", 16),
            fill="gray"
        )
        leaderboard_canvas.create_text(
            3 * canvasWidth // 4,
            canvasHeight // 4 + i * 30,
            text="--",
            font=("Arial", 16),
            fill="gray"
        )

    # Add a button to return to the Game Over screen
    back_to_game_over_button = Button(
        window,
        text="Back",
        font=("Arial Bold", 14),
        bg="red",
        fg="white",
        command=lambda: back_to_game_over(leaderboard_canvas)
    )
    back_to_game_over_button.place(x=canvasWidth // 2 - 50, y=canvasHeight - 50)

def back_to_game_over(leaderboard_canvas):
    """Transition back to the Game Over screen from the leaderboard."""
    leaderboard_canvas.pack_forget()
    back_to_game_over_button.destroy()
    show_game_over_screen()

'''
Updating Lives and Game Over Transition
'''
def start_game():
    global santa, santaY, santaVelocity, game_canvas, player_name

    # Retrieve the player's name from the entry box
    player_name = player_entry.get().strip() or "Player"
    player_entry.destroy()  # Remove the name entry box
    play_button.destroy()  # Remove the Play button
    settings_button.destroy()  # Remove the Settings button

    # Hide the main canvas and start the game canvas
    hide_front_screen()
    main_canvas.pack_forget()

    # Initialize game canvas
    game_canvas = Canvas(window, width=canvasWidth, height=canvasHeight, bg="lightblue")
    game_canvas.pack()

    # Load the game background
    game_canvas.create_image(0, 0, anchor="nw", image=background_image)

    # Initialize Santa
    santaY = (canvasHeight // 2) - (santaSize // 2)
    santaVelocity = 0
    santaX = 50
    santa = game_canvas.create_image(santaX, santaY, anchor='nw', image=santaImage)

    # Initialize game elements
    create_clouds()
    create_hearts()
    create_score_display()

    # Start the game loop
    game_loop()

'''
Hearts
'''
def create_hearts():
    """Display three hearts at the top-right corner of the screen."""
    global hearts
    x = canvasWidth - (heartSize + 5) * 3  # Positioning hearts
    y = 10  # Top margin
    hearts.clear()
    for i in range(3):
        heart = game_canvas.create_image(x + i * (heartSize + 5), y, anchor="nw", image=heartImage)
        hearts.append(heart)

def update_hearts():
    """Update the hearts display based on the number of lives."""
    global hearts
    for i in range(3):
        if i < lives:
            game_canvas.itemconfig(hearts[i], image=heartImage)  # Full heart
        else:
            game_canvas.itemconfig(hearts[i], image=lostHeartImage)  # Empty heart

'''
Score
'''
score_label = None

def create_score_display():
    """Create and initialize the score display."""
    global score_label
    score_label = game_canvas.create_text(
        10, 10, anchor="nw", text="Score: 0", font=("Arial Bold", 16), fill="white"
    )

def update_score_display():
    """Update the score display."""
    game_canvas.itemconfig(score_label, text=f"Score: {score}")

'''
Clouds
'''
def create_clouds():
    global clouds
    clouds.clear()  # Clear existing clouds if restarting
    startX = 0
    for _ in range(4):
        x = startX
        startX += 270
        y = rand(-40, -30)  # Top section
        cloud = game_canvas.create_image(x, y, anchor="nw", image=cloudUpImage)
        clouds.append(cloud)
    startX = 0
    for _ in range(4):
        x = startX
        startX += 267
        y = rand(320, 330)  # Bottom section
        cloud = game_canvas.create_image(x, y, anchor="nw", image=cloudDownImage)
        clouds.append(cloud)

def move_clouds():
    for cloud in clouds:
        game_canvas.move(cloud, -2, 0)
        cloud_coords = game_canvas.bbox(cloud)
        if cloud_coords[2] < 0:
            new_x = canvasWidth + rand(0, 100)
            new_y = cloud_coords[1]
            game_canvas.coords(cloud, new_x, new_y)

'''
Santa Physics
'''
def santa_physics():
    global santaY, santaVelocity, lives, gameRunning
    if isJumping:
        santaVelocity += jumpStrength
    else:
        santaVelocity += gravity

    santaVelocity = max(-maxVelocity, min(santaVelocity, maxVelocity))
    santaY += santaVelocity

    if santaY < 0:
        santaY = 0
        santaVelocity = 0
    elif santaY > canvasHeight - santaSize or santaCollision:
        santaY = canvasHeight - santaSize
        santaVelocity = 0
        lives -= 1
        update_hearts()
        if lives > 0:
            gameRunning = False
            window.after(500, reset_santa_position)  # Pause briefly and reset position
        else:
            print("Game Over")  # Debug message
            show_game_over_screen()
            gameRunning = False  # Stop further game actions

    game_canvas.coords(santa, 50, santaY)

def reset_santa_position():
    """Gradually move Santa back up to the center after collision."""
    global santaY, gameRunning, santaCollision
    targetY = canvasHeight // 2 - santaSize // 2
    if santaY > targetY:
        santaY -= 5  # Move up by 5 pixels per step
        game_canvas.coords(santa, 50, santaY)
        window.after(20, reset_santa_position)  # Continue adjusting position
    else:
        santaY = targetY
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
    gift = game_canvas.create_image(x, y, anchor="nw", image=giftImage)
    gifts.append(gift)

def move_gifts():
    global score
    for gift in gifts:
        game_canvas.move(gift, -obstacleSpeed, 0)
        gift_coords = game_canvas.bbox(gift)
        santa_coords = game_canvas.bbox(santa)
        if (santa_coords[0] < gift_coords[2] and santa_coords[2] > gift_coords[0] and
            santa_coords[1] < gift_coords[3] and santa_coords[3] > gift_coords[1]):
            game_canvas.delete(gift)
            gifts.remove(gift)
            score += 10
            update_score_display()
        elif gift_coords[2] < 0:
            game_canvas.delete(gift)
            gifts.remove(gift)

'''
Obstacles
'''
def create_obstacle():
    x = canvasWidth
    y = rand(120, canvasHeight - obstacleHeight - 120)
    obstacle = game_canvas.create_image(x, y, anchor='nw', image=grinchImage)
    obstacles.append(obstacle)

def move_obstacles():
    global santaCollision
    for obstacle in obstacles:
        game_canvas.move(obstacle, -obstacleSpeed, 0)
        obstacle_coords = game_canvas.bbox(obstacle)
        santa_coords = game_canvas.bbox(santa)
        if (santa_coords[0] < obstacle_coords[2] and santa_coords[2] > obstacle_coords[0] and
            santa_coords[1] < obstacle_coords[3] and santa_coords[3] > obstacle_coords[1]):
            game_canvas.delete(obstacle)
            obstacles.remove(obstacle) 
            santaCollision = True
        elif obstacle_coords[2] < 0:
            game_canvas.delete(obstacle)
            obstacles.remove(obstacle)

'''
Setting up controls
'''
window.bind("<KeyPress-space>", santa_jump)
window.bind("<KeyRelease-space>", stop_jump)

'''
Main Game Loop with Game Over Handling
'''
def game_loop():
    """Main game loop."""
    global lastGiftTime, lastObstacleTime, lastScoreTime, score, gameRunning
    if gameRunning:
        move_clouds()
        santa_physics()
        move_gifts()
        move_obstacles()

        currentTime = time()

        # Increment score every second
        if currentTime - lastScoreTime >= 1:
            score += 10
            lastScoreTime = currentTime
            update_score_display()

        # Spawn gifts and obstacles at intervals
        if currentTime - lastGiftTime >= 3:
            create_gift()
            lastGiftTime = currentTime
        if currentTime - lastObstacleTime >= 5:
            create_obstacle()
            lastObstacleTime = currentTime

        # Continue the loop
        window.after(20, game_loop)

'''
Input Player Name
'''
player_name = None

show_front_screen()
window.mainloop()