import pygame
import random

# Initialize Pygame
pygame.init()

# Screen dimensions and setup
WIDTH, HEIGHT = 600, 500
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Catch Game")

# Color definitions
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (34, 197, 94)
RED = (239, 68, 68)

# Player basket properties
basket_width, basket_height = 80, 20
basket_x = WIDTH // 2 - basket_width // 2
basket_y = HEIGHT - 50
basket_speed = 7

# Falling item properties
item_x = random.randint(0, WIDTH - 30)
item_y = -50
item_size = 25
item_speed = 4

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

    # Keyboard input for player movement (Left and Right arrow keys)
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and basket_x > 0:
        basket_x -= basket_speed
    if keys[pygame.K_RIGHT] and basket_x < WIDTH - basket_width:
        basket_x += basket_speed

    # Update falling item position
    item_y += item_speed

    # Check if item hits the bottom (missed)
    if item_y > HEIGHT:
        item_y = -50
        item_x = random.randint(0, WIDTH - item_size)
        score -= 1 # Lose a point for missing

    # Rectangles for collision detection
    basket_rect = pygame.Rect(basket_x, basket_y, basket_width, basket_height)
    item_rect = pygame.Rect(item_x, item_y, item_size, item_size)

    # Check collision between basket and falling item (caught!)
    if basket_rect.colliderect(item_rect):
        score += 1 # Gain a point
        item_y = -50
        item_x = random.randint(0, WIDTH - item_size)
        item_speed += 0.2 # Slightly increase speed for more challenge!

    # Drawing graphics on screen
    win.fill(BLACK)

    # Draw basket, falling item, and score
    pygame.draw.rect(win, GREEN, basket_rect)
    pygame.draw.rect(win, RED, item_rect)

    score_text = font.render(f"Score: {score}", True, WHITE)
    win.blit(score_text, (20, 20))

    pygame.display.flip()

pygame.quit()