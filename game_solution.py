import json
import os
from tkinter import Tk, Canvas, PhotoImage, Button, Entry, Label  # Basic Tkinter imports
from time import time  # For timing control
from random import randint as rand  # For generating random numbers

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
difficulty_increment_time = time()
heartSize = 20
paused = False
use_space_bar = True  # Default jump control setting

# Load settings and leaderboard data from JSON file
try:
    if os.stat("game_data.json").st_size == 0:  # Check if file is empty
        raise ValueError("File is empty")
    with open("game_data.json", "r") as file:
        data = json.load(file)
        leaderboard_data = data.get("leaderboard", [])
        use_space_bar = data.get("settings", {}).get("use_space_bar", True)
except (FileNotFoundError, ValueError, json.JSONDecodeError):
    # Create default data if file is not found, empty, or contains invalid JSON
    leaderboard_data = []
    use_space_bar = True

data_to_save = {}

window = Tk()
window.title("Santa's Sleigh Journey")

heartImage = PhotoImage(file="Images/heart.png")
lostHeartImage = PhotoImage(file="Images/empty_heart.png")
grinchImage = PhotoImage(file="Images/grinch.png")
santaImage = PhotoImage(file="Images/santa.png")
giftImage = PhotoImage(file="Images/gift.png")
cloudUpImage = PhotoImage(file="Images/cloud_up.png")
cloudDownImage = PhotoImage(file="Images/cloud_down.png")
background_image = PhotoImage(file="Images/background.png")
spreadsheet_image = PhotoImage(file="Images/spreadsheet.png")  # Image for boss key

game_canvas = None
play_button = None
settings_button = None
view_leaderboard_button = None
player_entry = None
clouds = []
obstacles = []
gifts = []
hearts = []
santa = None
back_button = None
resume_button = None
end_game_button = None
pause_overlay = None
boss_overlay = None
player_name = ""

def show_front_screen():
    global play_button, settings_button, main_canvas, player_entry
    main_canvas = Canvas(window, width=canvasWidth, height=canvasHeight, bg="lightblue")
    main_canvas.pack()
    main_canvas.create_image(0, 0, anchor="nw", image=background_image)

    main_canvas.create_text(canvasWidth // 2, canvasHeight // 4, text="Santa's Sleigh Journey", font=("Arial Bold", 24), fill="black")
    main_canvas.create_text(canvasWidth // 2, canvasHeight // 2 - 60, text="Enter Your Name:", font=("Arial Bold", 14), fill="black")

    player_entry = Entry(window, font=("Arial", 14))
    player_entry.place(x=canvasWidth // 2 - 120, y=canvasHeight // 2 - 30)

    play_button = Button(window, text="Play", font=("Arial Bold", 14), bg="white", fg="black", command=start_game)
    play_button.place(x=canvasWidth // 2 - 40, y=canvasHeight // 2 + 10)

    settings_button = Button(window, text="Settings", font=("Arial Bold", 14), bg="white", fg="black", command=show_settings)
    settings_button.place(x=canvasWidth // 2 - 60, y=canvasHeight // 2 + 50)

    main_canvas.create_text(canvasWidth // 2, canvasHeight // 2 + 120, text="Collect the gifts and avoid the Grinches.", font=("Arial Bold", 14), fill="black")
    main_canvas.create_text(canvasWidth // 2, canvasHeight // 2 + 150, text="Enter the secret code as your name and the grinches won’t disturb you anymore.", font=("Arial Bold", 10), fill="black")
    main_canvas.create_text(canvasWidth // 2, canvasHeight // 2 + 165, text="Hint: What’s the name of a person who doesn’t play by the rules?", font=("Arial Bold", 10), fill="black")

def hide_front_screen():
    global play_button, settings_button, main_canvas, player_entry
    if main_canvas:
        main_canvas.pack_forget()
        main_canvas.delete("all")  # Clear the canvas
    if play_button:
        play_button.destroy()
    if settings_button:
        settings_button.destroy()
    if player_entry:
        player_entry.destroy()


def show_settings():
    global back_button, jump_option_button
    hide_front_screen()
    main_canvas.pack()
    main_canvas.create_image(0, 0, anchor="nw", image=background_image)
    main_canvas.create_text(canvasWidth // 2, canvasHeight // 4, text="Settings", font=("Arial Bold", 24), fill="black")
    main_canvas.create_text(canvasWidth // 2, canvasHeight // 2 - 60, text="Select Jump Control Method:", font=("Arial", 14), fill="black")
    jump_option_button = Button(window, text=f"Jump with {'Space Bar' if use_space_bar else 'Mouse Click'}", font=("Arial", 14), bg="white", fg="black", command=toggle_jump_method)
    jump_option_button.place(x=canvasWidth // 2 - 120, y=canvasHeight // 2 - 20)
    main_canvas.create_text(canvasWidth // 2, canvasHeight // 2 + 50, text="Press 'P' to Pause the game", font=("Arial", 12), fill="black")
    main_canvas.create_text(canvasWidth // 2, canvasHeight // 2 + 80, text="Press 'B' for Boss Key", font=("Arial", 12), fill="black")
    back_button = Button(window, text="Back", font=("Arial Bold", 14), bg="red", fg="black", command=hide_settings)
    back_button.place(x=canvasWidth // 2 - 50, y=canvasHeight // 2 + 110)


def hide_settings():
    global back_button, jump_option_button
    save_progress()
    main_canvas.pack_forget()
    if back_button:
        back_button.destroy()
    if jump_option_button:
        jump_option_button.destroy()
    show_front_screen()

def toggle_jump_method():
    global use_space_bar, jump_option_button
    use_space_bar = not use_space_bar
    jump_option_button.config(text=f"Jump with {'Space Bar' if use_space_bar else 'Mouse Click'}")


def start_game():
    global santa, santaY, santaVelocity, game_canvas, lives, score, gameRunning, clouds, obstacles, gifts, hearts, player_name, difficulty_increment_time, obstacleSpeed
    player_name = player_entry.get().strip() or "Player"
    if player_name == "Cheater":
        santaCollision = False
    hide_front_screen()

    obstacleSpeed = 5
    difficulty_increment_time = time()
    lives = 3
    score = 0
    gameRunning = True
    clouds = []
    obstacles = []
    gifts = []
    hearts = []
    game_canvas = Canvas(window, width=canvasWidth, height=canvasHeight, bg="lightblue")
    game_canvas.pack()
    game_canvas.create_image(0, 0, anchor="nw", image=background_image)
    santaY = (canvasHeight // 2) - (santaSize // 2)
    santaVelocity = 0
    santaX = 50
    santa = game_canvas.create_image(santaX, santaY, anchor='nw', image=santaImage)
    create_clouds()
    create_hearts()
    create_score_display()
    setup_controls()  # Ensure the correct controls are set up
    game_loop()


def create_hearts():
    global hearts
    x = canvasWidth - (heartSize + 5) * 3  # Positioning hearts
    y = 10  # Top margin
    hearts.clear()
    for i in range(3):
        heart = game_canvas.create_image(x + i * (heartSize + 5), y, anchor="nw", image=heartImage)
        hearts.append(heart)

def update_hearts():
    global hearts
    for i in range(3):
        if i < lives:
            game_canvas.itemconfig(hearts[i], image=heartImage)  # Full heart
        else:
            game_canvas.itemconfig(hearts[i], image=lostHeartImage)  # Empty heart

score_label = None

def create_score_display():
    global score_label
    score_label = game_canvas.create_text(10, 10, anchor="nw", text="Score: 0", font=("Arial Bold", 16), fill="black")


def update_score_display():
    game_canvas.itemconfig(score_label, text=f"Score: {score}")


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
            update_leaderboard()  # Update leaderboard data
            save_progress()  # Save progress to JSON file
            show_game_over_screen()
            gameRunning = False
    game_canvas.coords(santa, 50, santaY)


def reset_santa_position():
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


def setup_controls():
    if use_space_bar:
        window.bind("<KeyPress-space>", santa_jump)
        window.bind("<KeyRelease-space>", stop_jump)
        window.unbind("<Button-1>")
        window.unbind("<ButtonRelease-1>")
    else:
        window.bind("<Button-1>", santa_jump)
        window.bind("<ButtonRelease-1>", stop_jump)
        window.unbind("<KeyPress-space>")
        window.unbind("<KeyRelease-space>")


def toggle_pause(event):
    global gameRunning, paused, pause_overlay, resume_button, end_game_button, snowflakes
    if not paused:
        # Pause the game
        gameRunning = False
        paused = True
        pause_overlay = game_canvas.create_rectangle(0, 0, canvasWidth, canvasHeight, fill="lightblue", stipple="gray50")
        
        # Add snowflakes
        snowflakes = []
        colors = ["white", "#fefefe", "#dfdfdf"]
        
        for i in range(100):  # You can adjust the number of snowflakes
            x = rand(0, canvasWidth - 1)
            y = rand(0, canvasHeight - 1)
            size = rand(2, 5)
            color = colors[rand(0, 2)]
            snowflake = game_canvas.create_oval(x, y, x + size, y + size, fill=color, outline=color)
            snowflakes.append(snowflake)

        # Create resume and end game buttons
        resume_button = Button(window, text="Resume", font=("Arial Bold", 14), bg="white", fg="black", command=resume_game)
        resume_button.place(x=canvasWidth // 2 - 50, y=canvasHeight // 2 - 30)
        end_game_button = Button(window, text="End Game", font=("Arial Bold", 14), bg="white", fg="black", command=end_game_from_pause)
        end_game_button.place(x=canvasWidth // 2 - 60, y=canvasHeight // 2 + 10)
    else:
        # Resume the game
        resume_game()

def boss_key(event):
    global gameRunning, paused, boss_overlay
    if not paused:
        gameRunning = False
        paused = True
        boss_overlay = game_canvas.create_image(0, 0, anchor="nw", image=spreadsheet_image)
    else:
        if boss_overlay:
            game_canvas.delete(boss_overlay)
        paused = False
        gameRunning = True
        game_loop()

def resume_game():
    global gameRunning, paused, pause_overlay, resume_button, end_game_button
    if pause_overlay:
        game_canvas.delete(pause_overlay)
    if resume_button:
        resume_button.destroy()
    if end_game_button:
        end_game_button.destroy()
    paused = False
    gameRunning = True
    setup_controls()  # Ensure the correct controls are set up
    game_loop()


def end_game_from_pause():
    global resume_button, end_game_button, pause_overlay
    if resume_button:
        resume_button.destroy()
    if end_game_button:
        end_game_button.destroy()
    if pause_overlay:
        game_canvas.delete(pause_overlay)
    update_leaderboard()  # Update leaderboard data
    save_progress()  # Save progress to JSON file
    show_game_over_screen()

def create_gift():
    x = canvasWidth
    y = rand(120, canvasHeight - giftSize - 120)
    gift = game_canvas.create_image(x, y, anchor="nw", image=giftImage)
    gifts.append(gift)

def create_gift():
    x = canvasWidth
    y = rand(120, canvasHeight - giftSize - 120)
    gift = game_canvas.create_image(x, y, anchor="nw", image=giftImage)
    gifts.append(gift)

def move_gifts():
    global score
    for gift in gifts[:]:
        game_canvas.move(gift, -obstacleSpeed, 0)
        gift_coords = game_canvas.bbox(gift)
        santa_coords = game_canvas.bbox(santa)
        if gift_coords and santa_coords:
            if (santa_coords[0] < gift_coords[2] and santa_coords[2] > gift_coords[0] and
                    santa_coords[1] < gift_coords[3] and santa_coords[3] > gift_coords[1]):
                game_canvas.delete(gift)
                gifts.remove(gift)
                score += 10
                update_score_display()
            elif gift_coords[2] < 0:
                game_canvas.delete(gift)
                gifts.remove(gift)

def create_obstacle():
    x = canvasWidth
    y = rand(120, canvasHeight - obstacleHeight - 120)
    obstacle = game_canvas.create_image(x, y, anchor='nw', image=grinchImage)
    obstacles.append(obstacle)

def move_obstacles():
    global santaCollision
    for obstacle in obstacles[:]:
        game_canvas.move(obstacle, -obstacleSpeed, 0)
        obstacle_coords = game_canvas.bbox(obstacle)
        santa_coords = game_canvas.bbox(santa)
        if obstacle_coords and santa_coords:
            if (santa_coords[0] < obstacle_coords[2] and santa_coords[2] > obstacle_coords[0] and
                    santa_coords[1] < obstacle_coords[3] and santa_coords[3] > obstacle_coords[1]):
                game_canvas.delete(obstacle)
                obstacles.remove(obstacle)
                if player_name != "Cheater":  # Ensure collision doesn't affect cheater
                    santaCollision = True
            elif obstacle_coords[2] < 0:
                game_canvas.delete(obstacle)
                obstacles.remove(obstacle)

def show_game_over_screen():
    global back_button, view_leaderboard_button, game_canvas, snowflakes
    game_canvas.delete("all")
    game_canvas.configure(bg="lightblue")
    
    # Destroy back button if it already exists
    if back_button:
        back_button.destroy()

    # Add "Game Over" text
    game_canvas.create_text(canvasWidth // 2, canvasHeight // 4, text="Game Over", font=("Arial Bold", 28), fill="black")
    game_canvas.create_text(canvasWidth // 2, canvasHeight // 2, text=f"Your Score: {score}", font=("Arial Bold", 20), fill="black")
    
    # Create new buttons for main menu and leaderboard
    back_button = Button(window, text="Main Menu", font=("Arial Bold", 14), bg="white", fg="black", command=back_to_main_menu)
    back_button.place(x=canvasWidth // 2 - 60, y=canvasHeight // 2 + 40)
    view_leaderboard_button = Button(window, text="View Leaderboard", font=("Arial Bold", 14), bg="white", fg="black", command=show_leaderboard)
    view_leaderboard_button.place(x=canvasWidth // 2 - 90, y=canvasHeight // 2 + 80)

    # Add snowflakes effect in the background
    snowflakes = []
    colors = ["white", "#fefefe", "#dfdfdf"]

    for i in range(100):  # You can adjust the number of snowflakes
        x = rand(0, canvasWidth - 1)
        y = rand(0, canvasHeight - 1)
        size = rand(2, 5)
        color = colors[rand(0, 2)]
        snowflake = game_canvas.create_oval(x, y, x + size, y + size, fill=color, outline=color)
        snowflakes.append(snowflake)

def update_leaderboard():
    global leaderboard_data, player_name
    if score > 0:
        leaderboard_data.append((player_name, score))
        leaderboard_data.sort(key=lambda x: x[1], reverse=True)
        leaderboard_data = leaderboard_data[:10]

def back_to_main_menu():
    global back_button, view_leaderboard_button, game_canvas
    game_canvas.pack_forget()
    game_canvas.delete("all")
    if back_button:
        back_button.destroy()
    if view_leaderboard_button:
        view_leaderboard_button.destroy()
    show_front_screen()

def show_leaderboard():
    global back_button, game_canvas, view_leaderboard_button, snowflakes

    # Clear existing elements from the canvas and configure background
    game_canvas.delete("all")
    game_canvas.configure(bg="lightblue")
    
    # Create leaderboard title
    game_canvas.create_text(canvasWidth // 2, canvasHeight // 8, text="Leaderboard", font=("Arial Bold", 28), fill="black")
    
     # Add snowflakes effect in the background
    snowflakes = []
    colors = ["white", "#fefefe", "#dfdfdf"]

    for i in range(100):  # You can adjust the number of snowflakes
        x = rand(0, canvasWidth - 1)
        y = rand(0, canvasHeight - 1)
        size = rand(2, 5)
        color = colors[rand(0, 2)]
        snowflake = game_canvas.create_oval(x, y, x + size, y + size, fill=color, outline=color)
        snowflakes.append(snowflake)

    # Display leaderboard entries
    for i in range(10):
        if i < len(leaderboard_data):
            name, score = leaderboard_data[i]
            game_canvas.create_text(canvasWidth // 4, canvasHeight // 4 + i * 30, text=f"{i + 1}. {name}", font=("Arial", 16), fill="black")
            game_canvas.create_text(3 * canvasWidth // 4, canvasHeight // 4 + i * 30, text=f"{score}", font=("Arial", 16), fill="black")
        else:
            game_canvas.create_text(canvasWidth // 4, canvasHeight // 4 + i * 30, text=f"{i + 1}. --", font=("Arial", 16), fill="gray")
            game_canvas.create_text(3 * canvasWidth // 4, canvasHeight // 4 + i * 30, text="--", font=("Arial", 16), fill="gray")

    # Destroy any existing buttons
    if view_leaderboard_button:
        view_leaderboard_button.destroy()
        view_leaderboard_button = None
    if back_button:
        back_button.destroy()
        back_button = None

    # Create the new "Back" button to return to the game over screen
    back_button = Button(window, text="Back", font=("Arial Bold", 14), bg="white", fg="black", command=show_game_over_screen)
    back_button.place(x= 30, y = 30)

def save_progress():
    global leaderboard_data, use_space_bar
    data_to_save = {
        "leaderboard": leaderboard_data,
        "settings": {
            "use_space_bar": use_space_bar
        }
    }
    with open("game_data.json", "w") as file:
        json.dump(data_to_save, file)

def game_loop():
    global lastGiftTime, lastObstacleTime, lastScoreTime, score, gameRunning, obstacleSpeed, difficulty_increment_time
    if gameRunning:
        move_clouds()
        santa_physics()
        move_gifts()
        move_obstacles()

        currentTime = time()

        if currentTime - lastScoreTime >= 1:
            score += 10
            lastScoreTime = currentTime
            update_score_display()
        if currentTime - lastGiftTime >= 3:
            create_gift()
            lastGiftTime = currentTime
        if currentTime - lastObstacleTime >= 5:
            create_obstacle()
            lastObstacleTime = currentTime
        if currentTime - difficulty_increment_time >= 5:
            obstacleSpeed += 1
            difficulty_increment_time = currentTime
        window.after(20, game_loop)


show_front_screen()
setup_controls()
window.bind("<KeyPress-p>", toggle_pause)
window.bind("<KeyPress-b>", boss_key)
window.mainloop()
