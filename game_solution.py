import json
import os
from tkinter import (
    Tk,
    Canvas,
    PhotoImage,
    Button,
    Entry
)  # Basic Tkinter imports
from time import time  # For timing control
from random import randint as rand  # For generating random numbers

"""
Game Parameters Initialization
"""
# These are the settings for the game environment and mechanics
canvasWidth = 800  # Width of the game canvas
canvasHeight = 400  # Height of the game canvas
santaSize = 40  # Size of Santa's character
obstacleWidth = 40  # Width of each obstacle
obstacleHeight = 40  # Height of each obstacle
giftSize = 35  # Size of each gift
gravity = 0.4  # Gravity affecting Santa's movement
jumpStrength = -0.4  # Strength of Santa's jump (negative to move up)
obstacleSpeed = 5  # Speed at which obstacles move
giftSpeed = 5  # Speed at which gifts move
isJumping = False  # Flag to indicate if Santa is jumping
maxVelocity = 5  # Maximum velocity for Santa's movement
lastGiftTime = time()  # Last time a gift was created
lastObstacleTime = time()  # Last time an obstacle was created
lives = 3  # Number of lives Santa has
score = 0  # Player's score
gameRunning = True  # Flag to indicate if the game is running
santaCollision = False  # Flag to indicate if Santa has collided
lastScoreTime = time()  # Last time the score was updated
difficulty_increment_time = time()  # Time when the game difficulty
# was last increased
heartSize = 20  # Size of heart icons representing lives
paused = False  # Flag to indicate if the game is paused
use_space_bar = True   # Default jump control setting
# (True for space bar, False for mouse click)

"""
Load Settings and Leaderboard Data
"""
# Load settings and leaderboard data from JSON file if available
try:
    # Check if the file exists and is not empty
    if os.stat("game_data.json").st_size == 0:  # Check if file is empty
        raise ValueError("File is empty")

    # Load game data from JSON file
    with open("game_data.json", "r") as file:
        data = json.load(file)
        leaderboard_data = data.get("leaderboard", [])  # Load leaderboard data
        use_space_bar = data.get("settings", {}).get(
            "use_space_bar", True
        )  # Load jump control setting
except (FileNotFoundError, ValueError, json.JSONDecodeError):
    # Create default data if file is not found, empty, or contains invalid JSON
    leaderboard_data = []  # Default leaderboard data is an empty list
    use_space_bar = True  # Default jump control setting

data_to_save = {}  # Dictionary to save game data

"""
Initialize Game Window
"""
# Create and configure the main game window
window = Tk()
window.title("Santa's Sleigh Journey")  # Set window title

"""
Load Images for Game Elements
"""
# Load all necessary images for the game
heartImage = PhotoImage(file="Images/heart.png")
lostHeartImage = PhotoImage(file="Images/empty_heart.png")
grinchImage = PhotoImage(file="Images/grinch.png")
santaImage = PhotoImage(file="Images/santa.png")
giftImage = PhotoImage(file="Images/gift.png")
cloudUpImage = PhotoImage(file="Images/cloud_up.png")
cloudDownImage = PhotoImage(file="Images/cloud_down.png")
background_image = PhotoImage(file="Images/background.png")
# Images were generated using OpenAI's DALL·E.
# Usage complies with OpenAI's terms of service, which allow
# royalty-free use for personal and educational purposes.
spreadsheet_image = PhotoImage(file="Images/spreadsheet.png")  # Screenshot


"""
Initialize Game Elements
"""
# Initialize game-related UI components and elements to None or empty values
game_canvas = None  # Canvas for game display
play_button = None  # Button to start the game
settings_button = None  # Button to open settings
view_leaderboard_button = None  # Button to view leaderboard
player_entry = None  # Entry widget for player name input
clouds = []  # List to store cloud objects
obstacles = []  # List to store obstacle objects (Grinch)
gifts = []  # List to store gift objects
hearts = []  # List to store heart objects representing lives
santa = None  # Reference to the Santa character on the canvas
back_button = None  # Button to return to the previous screen
resume_button = None  # Button to resume the game from pause
end_game_button = None  # Button to end the game
pause_overlay = None  # Overlay to show when the game is paused
boss_overlay = None  # Overlay to show when using the boss key
player_name = ""  # Name of the player (entered at the start of the game)

"""
Front Screen Setup
"""


def show_front_screen():
    """
    Display the front screen of the game, allowing the player to enter their
    name and start or adjust settings.
    """
    global play_button, settings_button, main_canvas, player_entry

    # Create the main canvas for the front screen
    main_canvas = Canvas(
        window,
        width=canvasWidth,
        height=canvasHeight,
        bg="lightblue"
    )
    main_canvas.pack()
    main_canvas.create_image(
        0, 0, anchor="nw", image=background_image
    )  # Set background image

    # Display the game title
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 4 - 25,
        text="Santa's Sleigh Journey",
        font=("Arial Bold", 24),
        fill="black",
    )

    # Display player name entry prompt
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 - 60,
        text="Enter Your Name:",
        font=("Arial Bold", 14),
        fill="black",
    )
    player_entry = Entry(window, font=("Arial", 14))  # Input box
    player_entry.place(x=canvasWidth // 2 - 120, y=canvasHeight // 2 - 30)

    # Play button to start the game
    play_button = Button(
        window,
        text="Play",
        font=("Arial Bold", 14),
        bg="white",
        fg="black",
        command=start_game,
    )
    play_button.place(x=canvasWidth // 2 - 40, y=canvasHeight // 2 + 10)

    # Settings button to open the settings screen
    settings_button = Button(
        window,
        text="Settings",
        font=("Arial Bold", 14),
        bg="white",
        fg="black",
        command=show_settings,
    )
    settings_button.place(x=canvasWidth // 2 - 58, y=canvasHeight // 2 + 50)

    # Instructions for gameplay
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 + 120,
        text="Collect the gifts and avoid the Grinches.",
        font=("Arial Bold", 14),
        fill="black",
    )
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 + 150,
        text="Enter cheatcodes as your name for more fun.",
        font=("Arial Bold", 10),
        fill="black",
    )
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 + 165,
        text="Hint 1: The name of a person who doesn’t play by the rules.",
        font=("Arial Bold", 10),
        fill="black",
    )


"""
Hide Front Screen
"""


def hide_front_screen():
    """
    Hide the front screen elements to transition to another screen
    (like settings or game screen).
    """
    global play_button, settings_button, main_canvas, player_entry

    # Hide the canvas and delete all elements from it
    if main_canvas:
        main_canvas.pack_forget()
        main_canvas.delete("all")  # Clear the canvas

    # Destroy buttons and player entry widget
    if play_button:
        play_button.destroy()
    if settings_button:
        settings_button.destroy()
    if player_entry:
        player_entry.destroy()


"""
Show Settings Screen
"""


def show_settings():
    """
    Display the settings screen where players can adjust game settings.
    """
    global back_button, jump_option_button

    # Hide the front screen to display the settings screen
    hide_front_screen()

    # Display the settings screen
    main_canvas.pack()
    main_canvas.create_image(0, 0, anchor="nw", image=background_image)
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 4,
        text="Settings",
        font=("Arial Bold", 24),
        fill="black",
    )

    # Display the jump control setting
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 - 60,
        text="Select Jump Control Method:",
        font=("Arial", 14),
        fill="black",
    )
    jump_option_button = Button(
        window,
        text=f"Jump with {'Space Bar' if use_space_bar else 'Mouse Click'}",
        font=("Arial", 14),
        bg="white",
        fg="black",
        command=toggle_jump_method,
    )
    jump_option_button.place(
        x=canvasWidth // 2 - 110,
        y=canvasHeight // 2 - 20
    )

    # Display additional game control options
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 + 50,
        text="Press 'P' to Pause the game",
        font=("Arial", 12),
        fill="black",
    )
    main_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 + 80,
        text="Press 'B' for Boss Key",
        font=("Arial", 12),
        fill="black",
    )

    # Back button to return to the front screen
    back_button = Button(
        window,
        text="Save and Return",
        font=("Arial Bold", 14),
        bg="red",
        fg="black",
        command=hide_settings,
    )
    back_button.place(x=canvasWidth // 2 - 93, y=canvasHeight // 2 + 110)


"""
Hide Settings Screen
"""


def hide_settings():
    """
    Hide the settings screen and return to the front screen.
    """
    global back_button, jump_option_button

    # Save current settings before leaving the screen
    save_progress()

    # Hide the main canvas
    main_canvas.pack_forget()

    # Destroy buttons
    if back_button:
        back_button.destroy()
    if jump_option_button:
        jump_option_button.destroy()

    # Show the front screen again
    show_front_screen()


"""
Toggle Jump Method
"""


def toggle_jump_method():
    """
    Toggle the jump control method between using the Space Bar and Mouse Click.
    """
    global use_space_bar, jump_option_button
    use_space_bar = not use_space_bar  # Switch controls
    jump_option_button.config(
        text=f"Jump with {'Space Bar' if use_space_bar else 'Mouse Click'}"
    )


"""
Start Game Setup
"""


def start_game():
    """
    Initialize all game variables and start the game loop.
    """
    global santa, santaY, santaVelocity, game_canvas, lives, score, gameRunning
    global clouds, obstacles, gifts, hearts, player_name, santaCollision
    global difficulty_increment_time, obstacleSpeed, giftSpeed

    # Get the player's name from the entry or use "Player" if none is provided
    player_name = player_entry.get().strip() or "Player"

    # Secret cheat code to disable Grinch collisions
    if player_name == "Cheater":
        santaCollision = False

    # Hide the front screen to display the game canvas
    hide_front_screen()

    # Reset game variables to initial values
    obstacleSpeed = 5
    giftSpeed = 5
    difficulty_increment_time = time()
    lives = 3
    score = 0
    gameRunning = True
    clouds = []
    obstacles = []
    gifts = []
    hearts = []

    # Create the game canvas
    if player_name == "Pinkie Pie":  # Cheat code to change background color
        game_canvas = Canvas(
            window, width=canvasWidth, height=canvasHeight, bg="lightpink"
        )
    else:
        game_canvas = Canvas(
            window, width=canvasWidth, height=canvasHeight, bg="lightblue"
        )
        game_canvas.create_image(0, 0, anchor="nw", image=background_image)
    game_canvas.pack()

    # Set up Santa's initial position and velocity
    santaY = (canvasHeight // 2) - (santaSize // 2)
    santaVelocity = 0
    santaX = 50
    santa = game_canvas.create_image(
        santaX,
        santaY,
        anchor="nw",
        image=santaImage
    )

    # Create initial game elements
    create_clouds()
    create_hearts()
    create_score_display()
    setup_controls()  # Ensure the correct controls are set up

    # Start the game loop
    game_loop()


"""
Create Hearts Display
"""


def create_hearts():
    """
    Create heart icons to represent the player's lives.
    """
    global hearts
    x = canvasWidth - (heartSize + 10) * 3  # Positioning hearts with spacing
    y = 10  # Top margin for hearts
    hearts.clear()  # Clear any existing hearts

    # Create and add hearts to the list to display lives
    for i in range(3):
        heart = game_canvas.create_image(
            x + i * (heartSize + 10), y, anchor="nw", image=heartImage
        )
        hearts.append(heart)


"""
Update Hearts Display
"""


def update_hearts():
    """
    Update the heart icons based on the player's current number of lives.
    """
    global hearts

    # Update each heart icon to be full or empty based on the player's lives
    for i in range(3):
        if i < lives:  # Full heart
            game_canvas.itemconfig(hearts[i], image=heartImage)
        else:  # Empty heart
            game_canvas.itemconfig(hearts[i], image=lostHeartImage)


"""
Score Display Setup
"""


def create_score_display():
    """
    Create the score display at the top-left corner of the game canvas.
    """
    global score_label
    # Create the score label with an initial score of 0
    score_label = game_canvas.create_text(
        10,
        10,
        anchor="nw",
        text="Score: 0",
        font=("Arial Bold", 16),
        fill="black"
    )


"""
Update Score Display
"""


def update_score_display():
    """
    Update the score display with the current score.
    """
    # Update the score label text to reflect the player's current score
    game_canvas.itemconfig(score_label, text=f"Score: {score}")


"""
Create Clouds
"""


def create_clouds():
    """
    Create clouds for the game environment. Clouds are positioned at the top
    and bottom of the canvas.
    """
    global clouds
    clouds.clear()  # Clear existing clouds if restarting

    # Create top section clouds
    startX = 0
    for _ in range(4):
        x = startX
        startX += 270  # Space between clouds
        y = rand(-40, -30)  # Random Y position for top section clouds
        cloud = game_canvas.create_image(x, y, anchor="nw", image=cloudUpImage)
        clouds.append(cloud)

    # Create bottom section clouds
    startX = 0
    for _ in range(4):
        x = startX
        startX += 267  # Space between clouds
        y = rand(320, 330)  # Random Y position for bottom section clouds
        cloud = game_canvas.create_image(
            x,
            y,
            anchor="nw",
            image=cloudDownImage)
        clouds.append(cloud)


"""
Move Clouds
"""


def move_clouds():
    """
    Move the clouds continuously to the left, creating a scrolling effect.
    Clouds that move off-screen are repositioned to the right.
    """
    for cloud in clouds:
        # Move cloud to the left
        game_canvas.move(cloud, -2, 0)
        cloud_coords = game_canvas.bbox(cloud)

        # If the cloud moves off-screen to the left, reposition it to the right
        if cloud_coords is not None and cloud_coords[2] < 0:
            new_x = canvasWidth + rand(0, 100)
            new_y = cloud_coords[1]  # Keep the same Y position
            game_canvas.coords(cloud, new_x, new_y)


"""
Santa Physics
"""


def santa_physics():
    """
    Handle Santa's physics, including movement, collision detection, and life
    management.
    """
    global santaY, santaVelocity, lives, gameRunning

    # Adjust Santa's velocity
    if isJumping:
        santaVelocity += jumpStrength
    else:
        santaVelocity += gravity

    # Clamp Santa's velocity to ensure it does not exceed maximum limits
    santaVelocity = max(-maxVelocity, min(santaVelocity, maxVelocity))

    # Update Santa's Y-coordinate based on current velocity
    santaY += santaVelocity

    # Prevent Santa from going above the screen
    if santaY < 0:
        santaY = 0
        santaVelocity = 0

    # Handle when Santa falls to the ground or collides with an obstacle
    elif santaY > canvasHeight - santaSize or santaCollision:
        santaY = canvasHeight - santaSize
        santaVelocity = 0
        lives -= 1  # Lose a life
        update_hearts()  # Update heart display

        # If Santa still has lives, reset his position after a brief pause
        if lives > 0:
            gameRunning = False
            window.after(500, reset_santa_position)

        # If no lives are left, end the game
        else:
            update_leaderboard()
            save_progress()
            show_game_over_screen()
            gameRunning = False

    # Update Santa's position on the canvas
    game_canvas.coords(santa, 50, santaY)


"""
Reset Santa Position
"""


def reset_santa_position():
    """
    Reset Santa's position to the middle of the screen after losing a life.
    """
    global santaY, gameRunning, santaCollision

    # Target Y position is the middle of the screen
    targetY = canvasHeight // 2 - santaSize // 2

    # Gradually move Santa upwards until he reaches the target Y position
    if santaY > targetY:
        santaY -= 5  # Move up by 5 pixels per step
        game_canvas.coords(santa, 50, santaY)
        window.after(20, reset_santa_position)  # Continue adjusting position
    else:
        # Once Santa is reset, resume the game
        santaY = targetY
        gameRunning = True
        santaCollision = False
        game_loop()  # Restart the game loop


"""
Santa Jump Controls
"""


def santa_jump(event):
    """
    Set the jump flag to True, initiating Santa's jump.
    """
    global santaVelocity, isJumping
    isJumping = True


def stop_jump(event):
    """
    Set the jump flag to False, stopping Santa's jump.
    """
    global santaVelocity, isJumping
    isJumping = False


"""
Setup Controls
"""


def setup_controls():
    """
    Set up controls for Santa's jump, depending on the selected control
    method (Space Bar or Mouse Click).
    """
    if use_space_bar:
        # Bind jump and release actions to the Space Bar
        window.bind("<KeyPress-space>", santa_jump)
        window.bind("<KeyRelease-space>", stop_jump)

        # Unbind mouse click actions if using the Space Bar
        window.unbind("<Button-1>")
        window.unbind("<ButtonRelease-1>")
    else:
        # Bind jump and release actions to Mouse Click
        window.bind("<Button-1>", santa_jump)
        window.bind("<ButtonRelease-1>", stop_jump)

        # Unbind Space Bar actions if using Mouse Click
        window.unbind("<KeyPress-space>")
        window.unbind("<KeyRelease-space>")


"""
Toggle Pause
"""


def toggle_pause(event):
    """
    Toggle the pause state of the game. When paused, add an overlay, show
    options to resume or end the game, and add a snowflake effect in the
    background.
    """
    global gameRunning, paused, pause_overlay, resume_button, end_game_button
    global snowflakes

    if not paused:
        # Pause the game
        gameRunning = False
        paused = True

        # Create an overlay to indicate the game is paused
        pause_overlay = game_canvas.create_rectangle(
            0, 0, canvasWidth, canvasHeight, fill="lightblue", stipple="gray50"
        )

        # Add snowflakes to the pause screen
        snowflakes = []
        colors = ["white", "#fefefe", "#dfdfdf"]

        for _ in range(100):  # Adjust the number of snowflakes as needed
            x = rand(0, canvasWidth - 1)
            y = rand(0, canvasHeight - 1)
            size = rand(2, 5)
            color = colors[rand(0, 2)]
            snowflake = game_canvas.create_oval(
                x, y, x + size, y + size, fill=color, outline=color
            )
            snowflakes.append(snowflake)

        # Create resume and end game buttons on the pause screen
        resume_button = Button(
            window,
            text="Resume",
            font=("Arial Bold", 14),
            bg="white",
            fg="black",
            command=resume_game,
        )
        resume_button.place(
            x=canvasWidth // 2 - 50,
            y=canvasHeight // 2 - 30
        )
        end_game_button = Button(
            window,
            text="End Game",
            font=("Arial Bold", 14),
            bg="white",
            fg="black",
            command=end_game_from_pause,
        )
        end_game_button.place(
            x=canvasWidth // 2 - 60,
            y=canvasHeight // 2 + 10
        )
    else:
        # Resume the game if it is currently paused
        resume_game()


"""
Boss Key
"""


def boss_key(event):
    """
    Show or hide a "boss key" overlay that disguises the game as a
    spreadsheet to avoid detection.
    """
    global gameRunning, paused, boss_overlay

    if not paused:
        # Pause the game and add the boss key overlay
        gameRunning = False
        paused = True
        boss_overlay = game_canvas.create_image(
            0, 0, anchor="nw", image=spreadsheet_image
        )
    else:
        # Remove the boss key overlay and resume the game
        if boss_overlay:
            game_canvas.delete(boss_overlay)
        paused = False
        gameRunning = True
        game_loop()  # Restart the game loop


"""
Resume Game
"""


def resume_game():
    """
    Resume the game after being paused, removing any pause overlays
    and buttons.
    """
    global gameRunning, paused, pause_overlay, resume_button, end_game_button

    # Remove pause overlay from the canvas
    if pause_overlay:
        game_canvas.delete(pause_overlay)

    # Destroy resume and end game buttons
    if resume_button:
        resume_button.destroy()
    if end_game_button:
        end_game_button.destroy()

    # Remove snowflakes
    for snowflake in snowflakes:
        game_canvas.delete(snowflake)
    snowflakes.clear()

    # Update game state to resume
    paused = False
    gameRunning = True

    # Set up controls again and restart the game loop
    setup_controls()  # Ensure the correct controls are set up
    game_loop()


"""
End Game from Pause
"""


def end_game_from_pause():
    """
    End the game from the paused state, remove any pause overlays,
    update leaderboard, and show the Game Over screen.
    """
    global resume_button, end_game_button, pause_overlay

    # Destroy resume and end game buttons if they exist
    if resume_button:
        resume_button.destroy()
    if end_game_button:
        end_game_button.destroy()

    # Remove pause overlay if it exists
    if pause_overlay:
        game_canvas.delete(pause_overlay)

    # Update leaderboard data and save game progress
    update_leaderboard()  # Update leaderboard data
    save_progress()  # Save progress to JSON file

    # Show Game Over screen
    show_game_over_screen()


"""
Create Gift
"""


def create_gift():
    """
    Create a new gift at a random vertical position on the right edge
    of the canvas.
    """
    x = canvasWidth  # Start at the right edge of the canvas
    y = rand(120, canvasHeight - giftSize - 120)  # Random Y position
    gift = game_canvas.create_image(x, y, anchor="nw", image=giftImage)
    gifts.append(gift)  # Add the new gift to the list of gifts


"""
Move Gifts
"""


def move_gifts():
    """
    Move the gifts across the canvas and handle collision with Santa
    or removal if off-screen.
    """
    global score

    # Iterate through a copy of the gifts list
    for gift in gifts[:]:
        # Move the gift to the left
        game_canvas.move(gift, -giftSpeed, 0)

        # Get the coordinates of the gift and Santa
        gift_coords = game_canvas.bbox(gift)
        santa_coords = game_canvas.bbox(santa)

        # Check if the gift is colliding with Santa
        if gift_coords and santa_coords:
            if (
                santa_coords[0] < gift_coords[2]
                and santa_coords[2] > gift_coords[0]
                and santa_coords[1] < gift_coords[3]
                and santa_coords[3] > gift_coords[1]
            ):
                # Delete the gift and update the score if collected
                game_canvas.delete(gift)
                gifts.remove(gift)
                score += 10
                update_score_display()
            elif gift_coords[2] < 0:
                # Remove the gift if it moves off the screen to the left
                game_canvas.delete(gift)
                gifts.remove(gift)


"""
Create Obstacle
"""


def create_obstacle():
    """
    Create a new obstacle at a random vertical position on the right
    edge of the canvas.
    """
    x = canvasWidth  # Start at the right edge of the canvas
    y = rand(120, canvasHeight - obstacleHeight - 120)  # Random Y position
    obstacle = game_canvas.create_image(x, y, anchor="nw", image=grinchImage)
    obstacles.append(obstacle)  # Add the new obstacle to the list of obstacles


"""
Move Obstacles
"""


def move_obstacles():
    """
    Move obstacles across the canvas and handle collision with Santa
    or removal if off-screen.
    """
    global santaCollision

    # Iterate through a copy of the obstacles list
    for obstacle in obstacles[:]:
        # Move the obstacle to the left
        game_canvas.move(obstacle, -obstacleSpeed, 0)

        # Get the coordinates of the obstacle and Santa
        obstacle_coords = game_canvas.bbox(obstacle)
        santa_coords = game_canvas.bbox(santa)

        # Check if the obstacle is colliding with Santa
        if obstacle_coords and santa_coords:
            if (
                santa_coords[0] < obstacle_coords[2]
                and santa_coords[2] > obstacle_coords[0]
                and santa_coords[1] < obstacle_coords[3]
                and santa_coords[3] > obstacle_coords[1]
            ):
                # Delete the obstacle if it collides with Santa
                game_canvas.delete(obstacle)
                obstacles.remove(obstacle)

                # Handle collision unless the player name is "Cheater"
                if player_name != "Cheater":
                    santaCollision = True
            elif obstacle_coords[2] < 0:
                # Remove the obstacle if it moves off the screen to the left
                game_canvas.delete(obstacle)
                obstacles.remove(obstacle)


"""
Show Game Over Screen
"""


def show_game_over_screen():
    """
    Display the Game Over screen with a snowflake effect, game over text,
    and buttons for main menu and leaderboard.
    """
    global back_button, view_leaderboard_button, game_canvas, snowflakes

    # Clear the canvas and change the background color
    game_canvas.delete("all")
    game_canvas.configure(bg="lightblue")

    # Destroy back button if it already exists
    if back_button:
        back_button.destroy()

    # Add snowflakes effect in the background
    snowflakes = []
    colors = ["white", "#fefefe", "#dfdfdf"]

    # Create multiple snowflakes with random positions, sizes, and colors
    for _ in range(100):  # You can adjust the number of snowflakes
        x = rand(0, canvasWidth - 1)
        y = rand(0, canvasHeight - 1)
        size = rand(2, 5)
        color = colors[rand(0, 2)]
        snowflake = game_canvas.create_oval(
            x, y, x + size, y + size, fill=color, outline=color
        )
        snowflakes.append(snowflake)

    # Add "Game Over" text to the canvas
    game_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 4 - 30,
        text="Game Over",
        font=("Arial Bold", 28),
        fill="black",
    )
    game_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 2 - 30,
        text=f"Your Score: {score}",
        font=("Arial Bold", 20),
        fill="black",
    )

    # Create buttons to navigate back to the main menu or view the leaderboard
    back_button = Button(
        window,
        text="Main Menu",
        font=("Arial Bold", 14),
        bg="white",
        fg="black",
        command=back_to_main_menu,
    )
    back_button.place(x=canvasWidth // 2 - 60, y=canvasHeight // 2 + 10)

    view_leaderboard_button = Button(
        window,
        text="View Leaderboard",
        font=("Arial Bold", 14),
        bg="white",
        fg="black",
        command=show_leaderboard,
    )
    view_leaderboard_button.place(
        x=canvasWidth // 2 - 90,
        y=canvasHeight // 2 + 50
    )

    # Add Autosave notice
    game_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 4 + 250,
        text="Progress and leaderboard get automatically saved.",
        font=("Arial Bold", 12),
        fill="black",
    )


"""
Update Leaderboard
"""


def update_leaderboard():
    """
    Update the leaderboard with the player's current score, sort it, and keep
    only the top 10 scores.
    """
    global leaderboard_data, player_name

    # Only update leaderboard if the score is greater than zero
    if score > 0:
        leaderboard_data.append((player_name, score))  # Add name and score
        leaderboard_data.sort(
            key=lambda x: x[1], reverse=True
        )  # Sort leaderboard by score
        leaderboard_data = leaderboard_data[:10]  # Keep only the top 10 scores


"""
Back to Main Menu
"""


def back_to_main_menu():
    """
    Navigate back to the main menu, removing any existing game elements
    from the screen.
    """
    global back_button, view_leaderboard_button, game_canvas

    # Hide the game canvas and clear all elements from it
    game_canvas.pack_forget()
    game_canvas.delete("all")

    # Destroy any existing buttons to avoid duplicates
    if back_button:
        back_button.destroy()
    if view_leaderboard_button:
        view_leaderboard_button.destroy()

    # Show the front screen again
    show_front_screen()


"""
Show Leaderboard
"""


def show_leaderboard():
    """
    Display the leaderboard with the top 10 scores, including a snowflake
    effect in the background.
    """
    global back_button, game_canvas, view_leaderboard_button, snowflakes

    # Clear existing elements from the canvas and configure the background
    game_canvas.delete("all")
    game_canvas.configure(bg="lightblue")

    # Create leaderboard title
    game_canvas.create_text(
        canvasWidth // 2,
        canvasHeight // 8,
        text="Leaderboard",
        font=("Arial Bold", 28),
        fill="black",
    )

    # Add snowflakes effect in the background
    snowflakes = []
    colors = ["white", "#fefefe", "#dfdfdf"]

    # Create multiple snowflakes with random positions, sizes, and colors
    for _ in range(100):  # You can adjust the number of snowflakes
        x = rand(0, canvasWidth - 1)
        y = rand(0, canvasHeight - 1)
        size = rand(2, 5)
        color = colors[rand(0, 2)]
        snowflake = game_canvas.create_oval(
            x, y, x + size, y + size, fill=color, outline=color
        )
        snowflakes.append(snowflake)

    # Display leaderboard entries
    for i in range(10):
        if i < len(leaderboard_data):
            name, score = leaderboard_data[i]
            game_canvas.create_text(
                canvasWidth // 4,
                canvasHeight // 4 + i * 30,
                text=f"{i + 1}. {name}",
                font=("Arial", 16),
                fill="black",
            )
            game_canvas.create_text(
                3 * canvasWidth // 4,
                canvasHeight // 4 + i * 30,
                text=f"{score}",
                font=("Arial", 16),
                fill="black",
            )
        else:
            # If no entry exists for the rank, display placeholder text
            game_canvas.create_text(
                canvasWidth // 4,
                canvasHeight // 4 + i * 30,
                text=f"{i + 1}. --",
                font=("Arial", 16),
                fill="gray",
            )
            game_canvas.create_text(
                3 * canvasWidth // 4,
                canvasHeight // 4 + i * 30,
                text="--",
                font=("Arial", 16),
                fill="gray",
            )

    # Destroy any existing buttons to avoid duplicates
    if view_leaderboard_button:
        view_leaderboard_button.destroy()
        view_leaderboard_button = None
    if back_button:
        back_button.destroy()
        back_button = None

    # Create the new "Back" button to return to the game over screen
    back_button = Button(
        window,
        text="Back",
        font=("Arial Bold", 14),
        bg="white",
        fg="black",
        command=show_game_over_screen,
    )
    back_button.place(x=30, y=30)


"""
Save Game Progress
"""


def save_progress():
    """
    Save the leaderboard data and game settings to a JSON file.
    """
    global leaderboard_data, use_space_bar

    # Data to be saved, including leaderboard and settings
    data_to_save = {
        "leaderboard": leaderboard_data,
        "settings": {"use_space_bar": use_space_bar},
    }

    # Write the data to "game_data.json"
    with open("game_data.json", "w") as file:
        json.dump(data_to_save, file)


"""
Game Loop
"""


def game_loop():
    """
    Main game loop that updates game elements such as clouds, gifts, obstacles,
    and score. The loop runs continuously while the game is running.
    """
    global lastGiftTime, lastObstacleTime, lastScoreTime, score
    global gameRunning, obstacleSpeed, difficulty_increment_time

    if gameRunning:
        # Update game elements
        move_clouds()  # Move the clouds across the screen
        santa_physics()  # Update Santa's position and physics
        move_gifts()  # Move gifts and check for collisions with Santa
        move_obstacles()  # Move obstacles and check for collisions with Santa

        # Get the current time to manage game events
        currentTime = time()

        # Update the score every second
        if currentTime - lastScoreTime >= 1:
            if player_name == "Speedy":  # Cheat code to increase score faster
                score += 100
            else:
                score += 10
            lastScoreTime = currentTime
            update_score_display()

        # Create a new gift every 3 seconds
        if currentTime - lastGiftTime >= 3:
            create_gift()
            lastGiftTime = currentTime

        # Create a new obstacle every 5 seconds
        if currentTime - lastObstacleTime >= 5:
            create_obstacle()
            lastObstacleTime = currentTime

        # Increase difficulty by increasing obstacle speed every 5 seconds
        if currentTime - difficulty_increment_time >= 5:
            obstacleSpeed += 1
            difficulty_increment_time = currentTime

        # Call the game loop again after 20 milliseconds
        window.after(20, game_loop)


"""
Initialize Game Window
"""
# Display the front screen of the game
show_front_screen()

# Set up the controls for the game
setup_controls()

# Bind keys for pause and boss key functionalities
window.bind("<KeyPress-p>", toggle_pause)
window.bind("<KeyPress-b>", boss_key)

# Start the main event loop of the window
window.mainloop()
