import pygame
import random

# Initialize Pygame
pygame.init()

# Screen dimensions and setup
WIDTH, HEIGHT = 600, 500
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Whack-a-Mole")

# Color definitions
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (50, 50, 50)
RED = (239, 68, 68)
GREEN = (34, 197, 94)

# Define 9 hole positions for the moles (3x3 grid)
holes = [
    (150, 150), (300, 150), (450, 150),
    (150, 270), (300, 270), (450, 270),
    (150, 390), (300, 390), (450, 390)
]
hole_radius = 40
mole_radius = 30

# Game variables
score = 0
timer = 30 * 60  # 30 seconds at 60 FPS
current_mole = random.randint(0, 8)
mole_timer = 0
mole_interval = 45  # Mole changes position every 45 frames (0.75 seconds)

font = pygame.font.SysFont(None, 35)

# Game clock and main loop control
clock = pygame.time.Clock()
running = True

while running:
    clock.tick(60) # Lock to 60 frames per second
    
    # Handle window close and mouse click events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            # Check if the player clicked on the mole
            mole_pos = holes[current_mole]
            distance = ((mouse_pos[0] - mole_pos[0]) ** 2 + (mouse_pos[1] - mole_pos[1]) ** 2) ** 0.5
            if distance <= mole_radius:
                score += 1
                current_mole = random.randint(0, 8) # Move mole immediately on hit
                mole_timer = 0

    # Update mole position periodically
    mole_timer += 1
    if mole_timer >= mole_interval:
        current_mole = random.randint(0, 8)
        mole_timer = 0

    # Update countdown timer
    timer -= 1
    if timer <= 0:
        running = False # End game when time is up

    # Drawing graphics on screen
    win.fill(BLACK)

    # Draw all holes
    for pos in holes:
        pygame.draw.circle(win, GRAY, pos, hole_radius)

    # Draw the active mole
    mole_pos = holes[current_mole]
    pygame.draw.circle(win, RED, mole_pos, mole_radius)

    # Draw score and remaining time
    seconds_left = max(0, timer // 60)
    score_text = font.render(f"Score: {score}", True, WHITE)
    time_text = font.render(f"Time: {seconds_left}s", True, GREEN)
    
    win.blit(score_text, (30, 30))
    win.blit(time_text, (WIDTH - 130, 30))

    pygame.display.flip()

print(f"Time's up! Final Score: {score}")
pygame.quit()