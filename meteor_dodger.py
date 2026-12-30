import pygame
import random

# Initialize Pygame
pygame.init()

# Screen dimensions and setup
WIDTH, HEIGHT = 600, 500
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Meteor Dodger")

# Color definitions
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (59, 130, 246)
RED = (239, 68, 68)

# Player ship properties
ship_width, ship_height = 50, 30
ship_x = WIDTH // 2 - ship_width // 2
ship_y = HEIGHT - 60
ship_speed = 7

# Meteor properties
meteor_x = random.randint(0, WIDTH - 30)
meteor_y = -50
meteor_size = 30
meteor_speed = 5

# Score and font
score = 0
font = pygame.font.SysFont(None, 30)

# Game clock and main loop control
clock = pygame.time.Clock()
running = True

while running:
    clock.tick(60) # Lock to 60 frames per second
    
    # Handle window close event
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Keyboard input for ship movement (Left and Right arrow keys)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and ship_x > 0:
        ship_x -= ship_speed
    if keys[pygame.K_RIGHT] and ship_x < WIDTH - ship_width:
        ship_x += ship_speed

    # Update meteor position
    meteor_y += meteor_speed

    # If meteor goes past the bottom, reset it to the top and add score
    if meteor_y > HEIGHT:
        meteor_y = -50
        meteor_x = random.randint(0, WIDTH - meteor_size)
        score += 1
        meteor_speed += 0.2 # Gradually increase difficulty!

    # Rectangles for collision detection
    ship_rect = pygame.Rect(ship_x, ship_y, ship_width, ship_height)
    meteor_rect = pygame.Rect(meteor_x, meteor_y, meteor_size, meteor_size)

    # Check collision between ship and meteor (Game Over!)
    if ship_rect.colliderect(meteor_rect):
        print(f"Game Over! Final Score: {score}")
        running = False

    # Drawing graphics on screen
    win.fill(BLACK)

    # Draw player ship, meteor, and score
    pygame.draw.rect(win, BLUE, ship_rect)
    pygame.draw.rect(win, RED, meteor_rect)

    score_text = font.render(f"Score: {score}", True, WHITE)
    win.blit(score_text, (20, 20))

    pygame.display.flip()

pygame.quit()