import pygame
import random
import sys
import math
from collections import deque

# Инициализация
pygame.init()

# Настройки поля
CELL = 25
COLS = 24
ROWS = 22
WIDTH = CELL * COLS
HEIGHT = CELL * ROWS

# Получаем размеры экрана
info = pygame.display.Info()
SCREEN_W = info.current_w
SCREEN_H = info.current_h

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.FULLSCREEN)
pygame.display.set_caption("Слизарио отдыхает")

# Холст для игры
game_surface = pygame.Surface((WIDTH, HEIGHT))

clock = pygame.time.Clock()

# Шрифты
font = pygame.font.SysFont("arial", 20, bold=True)
big_font = pygame.font.SysFont("arial", 50, bold=True)
menu_font = pygame.font.SysFont("arial", 28, bold=True)
title_font = pygame.font.SysFont("arial", 70, bold=True)
small_font = pygame.font.SysFont("arial", 16, bold=True)

# Цвета
BG_COLOR = (20, 25, 35)
GRID_COLOR = (35, 40, 55)
SNAKE_COLOR = (50, 255, 100)
HEAD_COLOR = (100, 255, 150)
FOOD_COLOR = (255, 80, 80)
TEXT_COLOR = (255, 255, 255)
YELLOW = (255, 220, 80)
HIGHLIGHT = (255, 180, 0)
SHADOW = (10, 10, 15)
PANEL_BG = (30, 35, 50)

settings = {
    "speed": 7,
    "walls": True
}

def draw_text_with_shadow(surface, text, font, color, x, y, center=False):
    shadow_surf = font.render(text, True, SHADOW)
    text_surf = font.render(text, True, color)
    if center:
        rect = text_surf.get_rect(center=(x, y))
        shadow_rect = shadow_surf.get_rect(center=(x + 3, y + 3))
    else:
        rect = text_surf.get_rect(topleft=(x, y))
        shadow_rect = shadow_surf.get_rect(topleft=(x + 3, y + 3))
    surface.blit(shadow_surf, shadow_rect)
    surface.blit(text_surf, rect)

def draw_key(surface, key_text, action_text, x, y):
    key_surf = small_font.render(key_text, True, BG_COLOR)
    key_rect = key_surf.get_rect()
    padding_x = 12
    padding_y = 6
    key_rect.width += padding_x * 2
    key_rect.height += padding_y * 2
    key_rect.topleft = (x, y)
    
    pygame.draw.rect(surface, (10, 10, 15), (x+2, y+2, key_rect.width, key_rect.height), border_radius=5)
    pygame.draw.rect(surface, (150, 160, 180), key_rect, border_radius=5)
    pygame.draw.rect(surface, (100, 110, 130), key_rect, width=2, border_radius=5)
    
    key_surf_rect = key_surf.get_rect(center=key_rect.center)
    surface.blit(key_surf, key_surf_rect)
    
    action_surf = small_font.render(action_text, True, (180, 190, 200))
    surface.blit(action_surf, (key_rect.right + 15, y + 8))

def draw_menu(selected_option):
    screen.fill(BG_COLOR)
    
    time = pygame.time.get_ticks() / 1000.0
    for i in range(40):
        sx = (i * 137 + time * 15) % SCREEN_W
        sy = (i * 73 + time * 10) % SCREEN_H
        brightness = int(40 + 40 * math.sin(time + i))
        pygame.draw.circle(screen, (brightness, brightness, brightness), (int(sx), int(sy)), 2)
    
    draw_text_with_shadow(screen, "СЛИЗАРИО ОТДЫХАЕТ", title_font, SNAKE_COLOR, SCREEN_W//2, 100, center=True)
    
    options = [
        f"Скорость: {'Медленно' if settings['speed'] == 5 else ('Средне' if settings['speed'] == 8 else 'Быстро')}",
        f"Стены: {'Вкл (врезаемся)' if settings['walls'] else 'Выкл (проходим)'}",
        "ИГРАТЬ"
    ]
    
    start_y = 220
    spacing = 70
    
    for i, text in enumerate(options):
        y = start_y + i * spacing
        color = HIGHLIGHT if selected_option == i else TEXT_COLOR
        
        if selected_option == i:
            text_width = menu_font.size(text)[0]
            rect = pygame.Rect(SCREEN_W//2 - text_width//2 - 25, y - 20, text_width + 50, 45)
            pygame.draw.rect(screen, (45, 55, 75), rect, border_radius=10)
            pygame.draw.rect(screen, HIGHLIGHT, rect, width=2, border_radius=10)
            
        draw_text_with_shadow(screen, text, menu_font, color, SCREEN_W//2, y, center=True)

    # Панель
    panel_width = 700
    panel_height = 160
    panel_x = SCREEN_W//2 - panel_width//2
    panel_y = SCREEN_H - panel_height - 40
    
    panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
    pygame.draw.rect(panel_surf, (*PANEL_BG, 230), (0, 0, panel_width, panel_height), border_radius=15)
    pygame.draw.rect(panel_surf, (80, 90, 110), (0, 0, panel_width, panel_height), width=2, border_radius=15)
    screen.blit(panel_surf, (panel_x, panel_y))

    pygame.draw.line(screen, (80, 90, 110), (panel_x + 350, panel_y + 15), (panel_x + 350, panel_y + panel_height - 15), 2)

    draw_text_with_shadow(screen, "УПРАВЛЕНИЕ В МЕНЮ", small_font, HIGHLIGHT, panel_x + 25, panel_y + 15)
    draw_text_with_shadow(screen, "УПРАВЛЕНИЕ В ИГРЕ", small_font, HIGHLIGHT, panel_x + 375, panel_y + 15)

    col1_x = panel_x + 25
    col1_y = panel_y + 50
    draw_key(screen, "UP / DOWN", "Выбор пункта", col1_x, col1_y)
    draw_key(screen, "ENTER / SPACE", "Изменить / Начать", col1_x, col1_y + 35)
    draw_key(screen, "ESC", "Выход из игры", col1_x, col1_y + 70)

    col2_x = panel_x + 375
    col2_y = panel_y + 50
    draw_key(screen, "W A S D", "Движение змейки", col2_x, col2_y)
    draw_key(screen, "M", "Вернуться в меню", col2_x, col2_y + 35)
    draw_key(screen, "R", "Начать заново", col2_x, col2_y + 70)
    draw_key(screen, "P", "Пауза / Продолжить", col2_x, col2_y + 105)

    pygame.display.flip()

def show_menu():
    selected = 0
    in_menu = True
    while in_menu:
        draw_menu(selected)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % 3
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % 3
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if selected == 0:
                        settings["speed"] = 5 if settings["speed"] == 12 else (8 if settings["speed"] == 5 else 12)
                    elif selected == 1:
                        settings["walls"] = not settings["walls"]
                    elif selected == 2:
                        in_menu = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

def draw_snake(surface, snake, direction):
    for i in range(len(snake) - 1, -1, -1):
        x, y = snake[i]
        px, py = x * CELL, y * CELL
        
        if i == 0:
            pygame.draw.rect(surface, HEAD_COLOR, (px + 1, py + 1, CELL - 2, CELL - 2), border_radius=8)
            dx, dy = direction
            eye_offset_x = 3 if dx == 1 else (-3 if dx == -1 else 0)
            eye_offset_y = 3 if dy == 1 else (-3 if dy == -1 else 0)
            pygame.draw.circle(surface, (0, 0, 0), (px + 8 + eye_offset_x, py + 8 + eye_offset_y), 3)
            pygame.draw.circle(surface, (0, 0, 0), (px + CELL - 8 + eye_offset_x, py + 8 + eye_offset_y), 3)
        else:
            pygame.draw.rect(surface, SNAKE_COLOR, (px + 1, py + 1, CELL - 2, CELL - 2), border_radius=6)
            pygame.draw.rect(surface, (200, 255, 200), (px + 3, py + 3, CELL - 10, CELL - 10), border_radius=3)

def draw_food(surface, food):
    fx, fy = food
    px, py = fx * CELL, fy * CELL
    center = (px + CELL//2, py + CELL//2)
    
    glow = pygame.Surface((CELL*2, CELL*2), pygame.SRCALPHA)
    pygame.draw.circle(glow, (*FOOD_COLOR, 60), (CELL, CELL), CELL)
    surface.blit(glow, (px - CELL//2, py - CELL//2))
    pygame.draw.circle(surface, FOOD_COLOR, center, CELL//2 - 2)
    pygame.draw.circle(surface, (255, 200, 200), (center[0] - 3, center[1] - 3), 3)

def main():
    while True:
        show_menu()
        
        cx, cy = COLS // 2, ROWS // 2
        snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        direction = (1, 0)
        direction_queue = deque()
        speed = settings["speed"]
        walls = settings["walls"]
        
        food = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        while food in snake:
            food = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))

        score = 0
        game_over = False
        paused = False
        return_to_menu = False

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    # Возврат в меню (M)
                    if event.key == pygame.K_m:
                        return_to_menu = True
                        break
                        
                    # Пауза (P)
                    if event.key == pygame.K_p:
                        if not game_over:
                            paused = not paused
                    
                    # Выход (ESC)
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    
                    # Рестарт (R)
                    if event.key == pygame.K_r:
                        snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
                        direction = (1, 0)
                        direction_queue.clear()
                        score = 0
                        speed = settings["speed"]
                        paused = False
                        game_over = False
                        food = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
                        while food in snake:
                            food = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
                    
                    # Управление (WASD и Стрелки)
                    if not paused and not game_over:
                        new_dir = None
                        if event.key in (pygame.K_UP, pygame.K_w):
                            new_dir = (0, -1)
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            new_dir = (0, 1)
                        elif event.key in (pygame.K_LEFT, pygame.K_a):
                            new_dir = (-1, 0)
                        elif event.key in (pygame.K_RIGHT, pygame.K_d):
                            new_dir = (1, 0)
                        
                        if new_dir and new_dir != (-direction[0], -direction[1]):
                            last_dir = direction_queue[-1] if direction_queue else direction
                            if new_dir != (-last_dir[0], -last_dir[1]):
                                if len(direction_queue) < 2:
                                    direction_queue.append(new_dir)

            if return_to_menu:
                break # Выходим из игрового цикла и идем в меню

            if not game_over and not paused:
                if direction_queue:
                    direction = direction_queue.popleft()
                
                head_x, head_y = snake[0]
                dx, dy = direction
                new_head = (head_x + dx, head_y + dy)

                if walls:
                    if (new_head[0] < 0 or new_head[0] >= COLS or
                            new_head[1] < 0 or new_head[1] >= ROWS):
                        game_over = True
                else:
                    new_head = (new_head[0] % COLS, new_head[1] % ROWS)

                if not game_over and new_head in snake[:-1]:
                    game_over = True
                
                if not game_over:
                    snake.insert(0, new_head)
                    if new_head == food:
                        score += 10
                        while food in snake:
                            food = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
                        if speed < 18:
                            speed += 1
                    else:
                        snake.pop()

            # Отрисовка
            game_surface.fill(BG_COLOR)
            for x in range(0, WIDTH, CELL):
                pygame.draw.line(game_surface, GRID_COLOR, (x, 0), (x, HEIGHT))
            for y in range(0, HEIGHT, CELL):
                pygame.draw.line(game_surface, GRID_COLOR, (0, y), (WIDTH, y))

            draw_food(game_surface, food)
            draw_snake(game_surface, snake, direction)

            draw_text_with_shadow(game_surface, f"Счёт: {score}", font, TEXT_COLOR, 15, 15)
            
            # Подсказка в игре (только английские буквы)
            draw_text_with_shadow(game_surface, "M - Menu | R - Restart | P - Pause | ESC - Exit", font, (100, 100, 120), WIDTH - 15, HEIGHT - 25)

            if paused:
                draw_text_with_shadow(game_surface, "ПАУЗА", big_font, YELLOW, WIDTH//2, HEIGHT//2, center=True)
                draw_text_with_shadow(game_surface, "Press P to continue", font, TEXT_COLOR, WIDTH//2, HEIGHT//2 + 50, center=True)

            if game_over:
                overlay = pygame.Surface((WIDTH, HEIGHT))
                overlay.set_alpha(200)
                overlay.fill((0, 0, 0))
                game_surface.blit(overlay, (0, 0))
                draw_text_with_shadow(game_surface, "GAME OVER", big_font, FOOD_COLOR, WIDTH//2, HEIGHT//2 - 60, center=True)
                draw_text_with_shadow(game_surface, f"Ваш счёт: {score}", font, TEXT_COLOR, WIDTH//2, HEIGHT//2, center=True)
                draw_text_with_shadow(game_surface, "Press M for Menu", font, YELLOW, WIDTH//2, HEIGHT//2 + 60, center=True)

            scale = min(SCREEN_W / WIDTH, SCREEN_H / HEIGHT)
            new_w = int(WIDTH * scale)
            new_h = int(HEIGHT * scale)
            scaled_surface = pygame.transform.scale(game_surface, (new_w, new_h))
            screen.fill((0, 0, 0))
            x_offset = (SCREEN_W - new_w) // 2
            y_offset = (SCREEN_H - new_h) // 2
            screen.blit(scaled_surface, (x_offset, y_offset))
            pygame.display.flip()

            # На экране Game Over кнопка M тоже возвращает в меню
            if game_over:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_m]:
                    break
            
            clock.tick(speed)

if __name__ == "__main__":
    main()
