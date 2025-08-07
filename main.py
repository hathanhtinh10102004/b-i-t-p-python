import pygame
import random
import sys

# === Cấu hình ===
WIDTH, HEIGHT = 600, 600
ROWS, COLS = 10, 10
MINES_COUNT = 15
TILE_SIZE = WIDTH // COLS

WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
DARKGRAY = (100, 100, 100)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 200, 0)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gỡ Mìn")
font = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 50)

# === Nút đơn giản ===
class Button:
    def __init__(self, text, x, y, w, h, color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)
        text_surf = font.render(self.text, True, BLACK)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

# === Ô cờ ===
class Tile:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * TILE_SIZE
        self.y = row * TILE_SIZE
        self.is_mine = False
        self.is_open = False
        self.is_flagged = False
        self.neighbor_mines = 0

    def draw(self):
        rect = pygame.Rect(self.x, self.y, TILE_SIZE, TILE_SIZE)
        if self.is_open:
            pygame.draw.rect(screen, GRAY, rect)
            if self.is_mine:
                pygame.draw.circle(screen, RED, rect.center, TILE_SIZE // 4)
            elif self.neighbor_mines > 0:
                text = font.render(str(self.neighbor_mines), True, BLACK)
                screen.blit(text, text.get_rect(center=rect.center))
        else:
            pygame.draw.rect(screen, DARKGRAY, rect)
            if self.is_flagged:
                pygame.draw.circle(screen, GREEN, rect.center, TILE_SIZE // 4)
        pygame.draw.rect(screen, BLACK, rect, 2)

# === Các hàm game ===
def create_grid():
    return [[Tile(r, c) for c in range(COLS)] for r in range(ROWS)]

def place_mines(grid):
    placed = 0
    while placed < MINES_COUNT:
        r = random.randint(0, ROWS - 1)
        c = random.randint(0, COLS - 1)
        if not grid[r][c].is_mine:
            grid[r][c].is_mine = True
            placed += 1

def get_neighbors(grid, row, col):
    neighbors = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            nr, nc = row + dr, col + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and (dr != 0 or dc != 0):
                neighbors.append(grid[nr][nc])
    return neighbors

def count_mines(grid):
    for r in range(ROWS):
        for c in range(COLS):
            tile = grid[r][c]
            if tile.is_mine:
                continue
            neighbors = get_neighbors(grid, r, c)
            tile.neighbor_mines = sum(1 for n in neighbors if n.is_mine)

def open_tile(grid, tile):
    if tile.is_open or tile.is_flagged:
        return
    tile.is_open = True
    if tile.neighbor_mines == 0 and not tile.is_mine:
        for neighbor in get_neighbors(grid, tile.row, tile.col):
            open_tile(grid, neighbor)

def check_win(grid):
    for row in grid:
        for tile in row:
            if not tile.is_mine and not tile.is_open:
                return False
    return True

# === Khởi tạo ban đầu ===
game_state = "menu"  # menu / playing / gameover / win
grid = create_grid()
start_btn = Button("Begin", WIDTH//2 - 75, HEIGHT//2 - 30, 150, 60, GREEN)
replay_btn = Button("Replay", WIDTH//2 - 75, HEIGHT//2 + 50, 150, 50, GREEN)

def start_new_game():
    global grid, game_state
    grid = create_grid()
    place_mines(grid)
    count_mines(grid)
    game_state = "playing"

# === Vòng lặp game ===
running = True
while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()

            if game_state == "menu":
                if start_btn.is_clicked((mx, my)):
                    start_new_game()

            elif game_state == "playing":
                r, c = my // TILE_SIZE, mx // TILE_SIZE
                if 0 <= r < ROWS and 0 <= c < COLS:
                    tile = grid[r][c]

                    if event.button == 1:
                        if tile.is_mine:
                            tile.is_open = True
                            game_state = "gameover"
                        else:
                            open_tile(grid, tile)
                            if check_win(grid):
                                game_state = "win"

                    elif event.button == 3:
                        tile.is_flagged = not tile.is_flagged

            elif game_state in ["gameover", "win"]:
                if replay_btn.is_clicked((mx, my)):
                    start_new_game()

    # === Vẽ game ===
    if game_state == "menu":
        title = big_font.render("Remove mines", True, BLACK)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 100))
        start_btn.draw()

    elif game_state in ["playing", "gameover", "win"]:
        for row in grid:
            for tile in row:
                tile.draw()

        if game_state == "gameover":
            msg = big_font.render("lost!", True, RED)
            screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - 100))
            replay_btn.draw()
        elif game_state == "win":
            msg = big_font.render("win!", True, GREEN)
            screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - 100))
            replay_btn.draw()

    pygame.display.flip()
    pygame.time.Clock().tick(60)

pygame.quit()
