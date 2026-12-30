import pygame
import random

# Initialize Pygame
pygame.init()

# Screen dimensions and setup
WIDTH, HEIGHT = 600, 500
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Brick Breaker Game")

# Color definitions
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (239, 68, 68)
BLUE = (59, 130, 246)
GREEN = (34, 197, 94)

# Paddle properties
PADDLE_WIDTH, PADDLE_HEIGHT = 100, 15
paddle_x = (WIDTH - PADDLE_WIDTH) // 2
paddle_y = HEIGHT - 40
paddle_speed = 8

# Ball properties
BALL_RADIUS = 8
ball_x = WIDTH // 2
ball_y = HEIGHT // 2
ball_dx = 4 * random.choice((1, -1))
ball_dy = -4

# Brick layout configuration
BRICK_ROWS = 4
BRICK_COLS = 8
BRICK_WIDTH = 65
BRICK_HEIGHT = 20
BRICK_PADDING = 8
OFFSET_TOP = 50
OFFSET_LEFT = (WIDTH - (BRICK_COLS * (BRICK_WIDTH + BRICK_PADDING))) // 2

# Create the grid of bricks
bricks = []
colors = [RED, BLUE, GREEN, (245, 158, 11)]
for row in range(BRICK_ROWS):
    for col in range(BRICK_COLS):
        bx = OFFSET_LEFT + col * (BRICK_WIDTH + BRICK_PADDING)
        by = OFFSET_TOP + row * (BRICK_HEIGHT + BRICK_PADDING)
        bricks.append((pygame.Rect(bx, by, BRICK_WIDTH, BRICK_HEIGHT), colors[row]))

# Game clock and main loop control
clock = pygame.time.Clock()
running = True

while running:
    clock.tick(60) # Lock to 60 frames per second
    
    # Handle window close event
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Handle keyboard input for paddle movement
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and paddle_x > 0:
        paddle_x -= paddle_speed
    if keys[pygame.K_RIGHT] and paddle_x < WIDTH - PADDLE_WIDTH:
        paddle_x += paddle_speed

    # Update ball position
    ball_x += ball_dx
    ball_y += ball_dy

    # Wall collision detection (left, right, top)
    if ball_x - BALL_RADIUS <= 0 or ball_x + BALL_RADIUS >= WIDTH:
        ball_dx *= -1
    if ball_y - BALL_RADIUS <= 0:
        ball_dy *= -1
    # Bottom collision (Game Over)
    if ball_y + BALL_RADIUS >= HEIGHT:
        print("Game Over!")
        running = False

    # Paddle and ball collision detection
    paddle_rect = pygame.Rect(paddle_x, paddle_y, PADDLE_WIDTH, PADDLE_HEIGHT)
    ball_rect = pygame.Rect(ball_x - BALL_RADIUS, ball_y - BALL_RADIUS, BALL_RADIUS * 2, BALL_RADIUS * 2)
    
    if ball_rect.colliderect(paddle_rect) and ball_dy > 0:
        ball_dy *= -1

    # Brick collision detection
    for brick, color in bricks[:]:
        if ball_rect.colliderect(brick):
            ball_dy *= -1
            bricks.remove((brick, color))
            break

    # Drawing graphics on screen
    win.fill(BLACK)
    pygame.draw.rect(win, WHITE, paddle_rect)
    pygame.draw.circle(win, WHITE, (int(ball_x), int(ball_y)), BALL_RADIUS)

    for brick, color in bricks:
        pygame.draw.rect(win, color, brick)

    pygame.display.flip()

pygame.quit()