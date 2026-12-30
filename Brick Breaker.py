import os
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
ORANGE = (245, 158, 11)
YELLOW = (255, 215, 0)
GRAY = (150, 150, 160)
PADDLE_COLOR = (90, 200, 250)
BALL_COLOR = (235, 240, 255)
BAR_COLOR = (12, 14, 26)          # score bar at the top
BG_TOP = (16, 20, 40)             # background gradient: color at the top...
BG_BOTTOM = (45, 30, 75)          # ...and at the bottom

# Fonts for the text on screen
big_font = pygame.font.SysFont(None, 72)
font = pygame.font.SysFont(None, 32)
small_font = pygame.font.SysFont(None, 24)

# Score bar at the top; the ball bounces off its bottom edge
TOP_BAR = 40
POINTS_PER_BRICK = 10

# Paddle properties
PADDLE_WIDTH, PADDLE_HEIGHT = 100, 15
paddle_y = HEIGHT - 40
paddle_speed = 8

# Ball properties
BALL_RADIUS = 8

# Brick layout configuration
BRICK_ROWS = 4
BRICK_COLS = 8
BRICK_WIDTH = 65
BRICK_HEIGHT = 20
BRICK_PADDING = 8
OFFSET_TOP = 70
OFFSET_LEFT = (WIDTH - (BRICK_COLS * (BRICK_WIDTH + BRICK_PADDING))) // 2
TOTAL_BRICKS = BRICK_ROWS * BRICK_COLS
colors = [RED, BLUE, GREEN, ORANGE]

# Game clock
clock = pygame.time.Clock()

# The high score is saved in this file, in the same folder as the game
HIGH_SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "brickbreaker_highscore.txt")


def load_high_score():
    try:
        with open(HIGH_SCORE_FILE) as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return 0  # no file yet, or it can't be read


def save_high_score(score):
    try:
        with open(HIGH_SCORE_FILE, "w") as f:
            f.write(str(score))
    except OSError:
        pass  # if saving fails, the game still works


# ---------- Drawing ----------

def lighter(color, amount):
    return tuple(min(255, c + amount) for c in color)


def darker(color, amount):
    return tuple(max(0, c - amount) for c in color)


def make_background():
    """A gradient from BG_TOP to BG_BOTTOM with a faint grid. Made once, then reused."""
    # SRCALPHA makes every pixel fully solid. Without it, on Macs the pixels can end up
    # "see-through", and text drawn on top shows up as solid boxes instead of letters.
    bg = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for y in range(HEIGHT):
        t = y / HEIGHT
        color = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        pygame.draw.line(bg, color, (0, y), (WIDTH, y))
    grid = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for x in range(0, WIDTH, 40):
        pygame.draw.line(grid, (255, 255, 255, 12), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, 40):
        pygame.draw.line(grid, (255, 255, 255, 12), (0, y), (WIDTH, y))
    bg.blit(grid, (0, 0))
    return bg


background = make_background()


def draw_block(rect, color, radius=4):
    """A rounded block that looks 3D: darker bottom edge, shiny top edge."""
    pygame.draw.rect(win, darker(color, 70), rect, border_radius=radius)                      # shadow
    pygame.draw.rect(win, color, (rect.x, rect.y, rect.width, rect.height - 4), border_radius=radius)
    pygame.draw.rect(win, lighter(color, 70), (rect.x + 4, rect.y + 2, rect.width - 8, 3), border_radius=2)  # shine


def draw_ball(x, y):
    glow = pygame.Surface((BALL_RADIUS * 6, BALL_RADIUS * 6), pygame.SRCALPHA)
    pygame.draw.circle(glow, (180, 200, 255, 50), (BALL_RADIUS * 3, BALL_RADIUS * 3), BALL_RADIUS * 2)
    win.blit(glow, (x - BALL_RADIUS * 3, y - BALL_RADIUS * 3))
    pygame.draw.circle(win, BALL_COLOR, (x, y), BALL_RADIUS)
    pygame.draw.circle(win, WHITE, (x - 3, y - 3), 3)  # shine


def draw_score_bar(score, bricks_left, high_score):
    pygame.draw.rect(win, BAR_COLOR, (0, 0, WIDTH, TOP_BAR))
    pygame.draw.line(win, (60, 60, 90), (0, TOP_BAR - 1), (WIDTH, TOP_BAR - 1))
    win.blit(font.render(f"Score: {score}", True, WHITE), (12, 10))
    left = font.render(f"Bricks left: {bricks_left}", True, GRAY)
    win.blit(left, left.get_rect(center=(WIDTH / 2, TOP_BAR / 2)))
    best = font.render(f"High score: {high_score}", True, YELLOW)
    win.blit(best, (WIDTH - best.get_width() - 12, 10))


def draw_text(text, text_font, color, y):
    """Draw text centered left-to-right, at height y."""
    surface = text_font.render(text, True, color)
    win.blit(surface, surface.get_rect(center=(WIDTH / 2, y)))


# ---------- Screens ----------

def wait_for_key():
    """Wait for a key. Returns True for SPACE (play), False for Q or closing the window (quit)."""
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    return True
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    return False
        clock.tick(30)


def start_screen(high_score):
    win.blit(background, (0, 0))
    draw_text("BRICK BREAKER", big_font, ORANGE, 100)

    # A small row of bricks in the four colors
    left = WIDTH // 2 - 2 * (BRICK_WIDTH + BRICK_PADDING) + BRICK_PADDING // 2
    for i, color in enumerate(colors):
        draw_block(pygame.Rect(left + i * (BRICK_WIDTH + BRICK_PADDING), 150, BRICK_WIDTH, BRICK_HEIGHT), color)

    draw_text("Move the paddle with the arrow keys", font, WHITE, 230)
    draw_text("Bounce the ball to break all the bricks", font, WHITE, 270)
    draw_text("Don't let the ball fall!", font, WHITE, 310)
    draw_text(f"High score: {high_score}", font, YELLOW, 360)
    draw_text("Press SPACE to start    Q to quit", small_font, GRAY, 430)
    pygame.display.update()
    return wait_for_key()


def end_screen(won, bricks_broken, score, high_score, new_record):
    # Darken the last picture of the game and write on top of it
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 170))
    win.blit(shade, (0, 0))
    if won:
        draw_text("YOU WIN!", big_font, YELLOW, 210)
        draw_text("You broke every brick!", font, WHITE, 270)
    else:
        draw_text("GAME OVER", big_font, RED, 210)
        draw_text(f"Bricks broken: {bricks_broken} of {TOTAL_BRICKS}", font, WHITE, 270)
    draw_text(f"Score: {score}", font, WHITE, 310)
    if new_record:
        draw_text("New high score!", font, YELLOW, 350)
    else:
        draw_text(f"High score: {high_score}", font, YELLOW, 350)
    draw_text("Press SPACE to play again    Q to quit", small_font, GRAY, 420)
    pygame.display.update()
    return wait_for_key()


# ---------- The game ----------

def play_game(high_score):
    """Play one game. Returns (won, bricks_broken).
    won is True if every brick is broken, False if the ball fell, or None if the window was closed."""
    paddle_x = (WIDTH - PADDLE_WIDTH) // 2

    ball_x = WIDTH // 2
    ball_y = HEIGHT // 2
    ball_dx = 4 * random.choice((1, -1))
    ball_dy = -4

    # Create the grid of bricks
    bricks = []
    for row in range(BRICK_ROWS):
        for col in range(BRICK_COLS):
            bx = OFFSET_LEFT + col * (BRICK_WIDTH + BRICK_PADDING)
            by = OFFSET_TOP + row * (BRICK_HEIGHT + BRICK_PADDING)
            bricks.append((pygame.Rect(bx, by, BRICK_WIDTH, BRICK_HEIGHT), colors[row]))

    while True:
        clock.tick(60)  # Lock to 60 frames per second

        # Handle window close event
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None, 0

        # Handle keyboard input for paddle movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and paddle_x > 0:
            paddle_x -= paddle_speed
        if keys[pygame.K_RIGHT] and paddle_x < WIDTH - PADDLE_WIDTH:
            paddle_x += paddle_speed

        # Update ball position
        ball_x += ball_dx
        ball_y += ball_dy

        # Wall collision detection (left, right, and the score bar at the top)
        if ball_x - BALL_RADIUS <= 0 or ball_x + BALL_RADIUS >= WIDTH:
            ball_dx *= -1
        if ball_y - BALL_RADIUS <= TOP_BAR:
            ball_dy *= -1
        # Bottom collision (Game Over)
        if ball_y + BALL_RADIUS >= HEIGHT:
            return False, TOTAL_BRICKS - len(bricks)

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
        win.blit(background, (0, 0))
        for brick, color in bricks:
            draw_block(brick, color)
        draw_block(paddle_rect, PADDLE_COLOR, radius=7)
        draw_ball(int(ball_x), int(ball_y))

        score = (TOTAL_BRICKS - len(bricks)) * POINTS_PER_BRICK
        draw_score_bar(score, len(bricks), max(score, high_score))

        pygame.display.flip()

        # All bricks gone? You win!
        if not bricks:
            return True, TOTAL_BRICKS


def main():
    high_score = load_high_score()
    if not start_screen(high_score):
        pygame.quit()
        return

    while True:
        won, bricks_broken = play_game(high_score)
        if won is None:  # window was closed
            break
        score = bricks_broken * POINTS_PER_BRICK
        new_record = score > high_score
        if new_record:
            high_score = score
            save_high_score(high_score)
        if not end_screen(won, bricks_broken, score, high_score, new_record):
            break

    pygame.quit()


main()
