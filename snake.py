import os
import random
import pygame

pygame.init()

# Colors (red, green, blue), each from 0 to 255
white, red, black = (255, 255, 255), (230, 50, 50), (0, 0, 0)
yellow, gray = (255, 215, 0), (150, 150, 160)
board_dark, board_light = (28, 32, 48), (34, 39, 58)   # checkerboard squares
bar_color = (16, 18, 28)                               # score bar at the top
snake_head_color = (110, 230, 110)
snake_body_colors = [(60, 190, 80), (50, 170, 70)]     # body stripes
gold = (255, 195, 0)

# Board size: 30 x 20 squares of 20 pixels, plus a score bar on top
snake_block = 20
dis_width, dis_height = 600, 400
TOP_BAR = 40
window = pygame.display.set_mode((dis_width, dis_height + TOP_BAR))
pygame.display.set_caption('Heather & Max Programming：Snake Block')
# The board, drawn below the score bar. SRCALPHA makes every pixel fully solid. Without it,
# on Macs the pixels can end up "see-through", and text drawn on top shows up as solid boxes.
dis = pygame.Surface((dis_width, dis_height), pygame.SRCALPHA)

clock = pygame.time.Clock()
snake_speed = 10  # moves per second

# Golden bonus food
BONUS_CHANCE = 0.3     # chance (30%) a golden food appears after eating a red one
BONUS_POINTS = 3       # golden food is worth 3 points
BONUS_SECONDS = 5      # it disappears after 5 seconds

# Fonts for the text on screen
big_font = pygame.font.SysFont(None, 72)
font = pygame.font.SysFont(None, 32)
small_font = pygame.font.SysFont(None, 24)

# The high score is saved in this file, in the same folder as snake.py
HIGH_SCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.txt")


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

def draw_text(text, text_font, color, y):
    """Draw text in the middle of the window (left to right), at height y."""
    surface = text_font.render(text, True, color)
    window.blit(surface, surface.get_rect(center=(dis_width / 2, y)))


def draw_board():
    """Checkerboard background."""
    dis.fill(board_dark)
    for col in range(dis_width // snake_block):
        for row in range(dis_height // snake_block):
            if (col + row) % 2 == 0:
                pygame.draw.rect(dis, board_light, [col * snake_block, row * snake_block, snake_block, snake_block])


def draw_apple(surface, x, y, color):
    """A round apple with a stem, a leaf and a shine, in the square at (x, y)."""
    cx, cy = int(x) + snake_block // 2, int(y) + snake_block // 2 + 1
    pygame.draw.line(surface, (110, 70, 30), (cx, cy - 6), (cx + 2, cy - 10), 2)     # stem
    pygame.draw.ellipse(surface, (70, 200, 70), [cx + 2, cy - 11, 7, 4])               # leaf
    pygame.draw.circle(surface, color, (cx, cy), snake_block // 2 - 2)                 # apple
    shine = tuple(min(255, c + 110) for c in color)
    pygame.draw.circle(surface, shine, (cx - 3, cy - 3), 2)                            # shine


def draw_snake_part(surface, x, y, color):
    pygame.draw.rect(surface, color, [int(x) + 1, int(y) + 1, snake_block - 2, snake_block - 2], border_radius=6)


def draw_eyes(surface, x, y, dx, dy):
    """Two eyes on the head, looking in the direction (dx, dy) the snake is going."""
    cx, cy = int(x) + snake_block // 2, int(y) + snake_block // 2
    for side in (-1, 1):
        ex = cx + dx * 3 - dy * 5 * side
        ey = cy + dy * 3 + dx * 5 * side
        pygame.draw.circle(surface, white, (ex, ey), 4)
        pygame.draw.circle(surface, black, (ex + dx * 2, ey + dy * 2), 2)


def our_snake(snake_block, snake_list, dx, dy):
    """Draw the snake. The last item in snake_list is the head."""
    for i, (x, y) in enumerate(reversed(snake_list[:-1])):
        draw_snake_part(dis, x, y, snake_body_colors[i % 2])
    head_x, head_y = snake_list[-1]
    draw_snake_part(dis, head_x, head_y, snake_head_color)
    draw_eyes(dis, head_x, head_y, dx, dy)


def draw_score_bar(score, high_score):
    pygame.draw.rect(window, bar_color, [0, 0, dis_width, TOP_BAR])
    window.blit(font.render(f"Score: {score}", True, white), (12, 10))
    best = font.render(f"High score: {high_score}", True, yellow)
    window.blit(best, (dis_width - best.get_width() - 12, 10))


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
    window.fill(bar_color)
    draw_text("SNAKE", big_font, snake_head_color, 70)

    # A little snake chasing an apple
    left = dis_width // 2 - 3 * snake_block
    for i in range(4):
        draw_snake_part(window, left + i * snake_block, 115, snake_body_colors[i % 2])
    draw_snake_part(window, left + 4 * snake_block, 115, snake_head_color)
    draw_eyes(window, left + 4 * snake_block, 115, 1, 0)
    draw_apple(window, left + 6 * snake_block, 115, red)

    draw_text("Use the arrow keys to steer", font, white, 190)
    draw_text("Eat the red apples to grow", font, white, 225)
    draw_text("Golden apple = 3 points, but grab it fast!", font, gold, 260)
    draw_text("Don't hit the walls!", font, white, 295)
    draw_text(f"High score: {high_score}", font, yellow, 345)
    draw_text("Press SPACE to start    Q to quit", small_font, gray, 405)
    pygame.display.update()
    return wait_for_key()


def game_over_screen(score, high_score, new_record):
    # Darken the last picture of the game and write on top of it
    shade = pygame.Surface(window.get_size(), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 170))
    window.blit(shade, (0, 0))
    draw_text("GAME OVER", big_font, red, 140)
    draw_text(f"Score: {score}", font, white, 215)
    if new_record:
        draw_text("New high score!", font, yellow, 255)
    else:
        draw_text(f"High score: {high_score}", font, yellow, 255)
    draw_text("Press SPACE to play again    Q to quit", small_font, gray, 340)
    pygame.display.update()
    return wait_for_key()


# ---------- The game ----------

def random_spot():
    """Pick a random square on the board for food."""
    x = random.randrange(0, dis_width // snake_block) * snake_block
    y = random.randrange(0, dis_height // snake_block) * snake_block
    return x, y


def gameLoop(high_score):
    """Play one game. Returns the score, or None if the window was closed."""
    game_over = False
    x1, y1 = dis_width / 2, dis_height / 2
    x1_change, y1_change = 0, 0
    snake_List = []
    Length_of_snake = 1
    score = 0

    foodx, foody = random_spot()

    # Golden food: bonus is None when there is no golden food on screen
    bonus = None
    bonus_frames_left = 0

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    x1_change, y1_change = -snake_block, 0
                elif event.key == pygame.K_RIGHT:
                    x1_change, y1_change = snake_block, 0
                elif event.key == pygame.K_UP:
                    x1_change, y1_change = 0, -snake_block
                elif event.key == pygame.K_DOWN:
                    x1_change, y1_change = 0, snake_block

        # Hit a wall? Stop before moving, so the last picture shows the snake at the edge
        next_x, next_y = x1 + x1_change, y1 + y1_change
        if next_x >= dis_width or next_x < 0 or next_y >= dis_height or next_y < 0:
            break
        x1, y1 = next_x, next_y

        draw_board()
        draw_apple(dis, foodx, foody, red)

        # Golden apple blinks during its last 1.5 seconds
        if bonus is not None:
            ending_soon = bonus_frames_left < snake_speed * 1.5
            if not ending_soon or bonus_frames_left % 4 < 2:
                draw_apple(dis, bonus[0], bonus[1], gold)

        snake_Head = [x1, y1]
        snake_List.append(snake_Head)
        if len(snake_List) > Length_of_snake:
            del snake_List[0]

        # Which way the eyes look (right, before the snake starts moving)
        dx, dy = (x1_change // snake_block, y1_change // snake_block)
        if (dx, dy) == (0, 0):
            dx = 1
        our_snake(snake_block, snake_List, dx, dy)

        window.blit(dis, (0, TOP_BAR))
        draw_score_bar(score, max(score, high_score))
        pygame.display.update()

        if x1 == foodx and y1 == foody:
            foodx, foody = random_spot()
            Length_of_snake += 1
            score += 1
            # Sometimes a golden apple appears (only one at a time)
            if bonus is None and random.random() < BONUS_CHANCE:
                bonus = random_spot()
                while bonus == (foodx, foody):  # not on top of the red apple
                    bonus = random_spot()
                bonus_frames_left = BONUS_SECONDS * snake_speed

        if bonus is not None:
            if (x1, y1) == bonus:
                Length_of_snake += 1
                score += BONUS_POINTS
                bonus = None
            else:
                bonus_frames_left -= 1
                if bonus_frames_left <= 0:
                    bonus = None  # too slow, it's gone

        clock.tick(snake_speed)

    return score


def main():
    high_score = load_high_score()
    if not start_screen(high_score):
        pygame.quit()
        return

    while True:
        score = gameLoop(high_score)
        if score is None:  # window was closed
            break
        new_record = score > high_score
        if new_record:
            high_score = score
            save_high_score(high_score)
        if not game_over_screen(score, high_score, new_record):
            break

    pygame.quit()


main()
