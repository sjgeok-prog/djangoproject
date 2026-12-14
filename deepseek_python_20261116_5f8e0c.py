import pygame
import sys
import math
import random

# Инициализация
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Horror Game - Учительница английского")
clock = pygame.time.Clock()

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)
DARK = (20, 20, 30)
SKIN = (255, 200, 150)
BROWN = (139, 69, 19)
PINK = (255, 182, 193)
DARK_RED = (139, 0, 0)

# Константы
PLAYER_SPEED = 3
TEACHER_SPEED = 1.5   # она не очень быстрая
KEY_COUNT = 3
VIEW_RADIUS = 150
TEACHER_VIEW_DIST = 200
TEACHER_VIEW_ANGLE = 60

# Шрифт
font = pygame.font.Font(None, 36)

# -------------------- Класс учительницы (вместо монстра) --------------------
class EnglishTeacher(pygame.sprite.Sprite):
    def __init__(self, waypoints):
        super().__init__()
        # Создаём спрайт с изображением учительницы
        self.image = self.create_teacher_surface()
        self.rect = self.image.get_rect()
        self.waypoints = waypoints
        self.current_waypoint = 0
        self.rect.center = waypoints[0]
        self.speed = TEACHER_SPEED
        self.state = "patrol"  # "patrol" или "chase"
        self.target = None

    def create_teacher_surface(self):
        """Рисуем пухлую учительницу 40 лет с очками и пучком."""
        surf = pygame.Surface((60, 80), pygame.SRCALPHA)  # прозрачный фон
        # Тело (платье) — большой овал
        body_rect = pygame.Rect(10, 30, 40, 45)
        pygame.draw.ellipse(surf, (100, 50, 150), body_rect)  # фиолетовое платье
        # Голова
        head_center = (30, 25)
        pygame.draw.circle(surf, SKIN, head_center, 16)
        # Волосы (пучок)
        pygame.draw.circle(surf, BROWN, (30, 12), 8)
        pygame.draw.circle(surf, BROWN, (25, 10), 6)
        pygame.draw.circle(surf, BROWN, (35, 10), 6)
        # Глаза с очками
        pygame.draw.circle(surf, WHITE, (24, 22), 4)
        pygame.draw.circle(surf, WHITE, (36, 22), 4)
        pygame.draw.circle(surf, BLACK, (24, 22), 2)
        pygame.draw.circle(surf, BLACK, (36, 22), 2)
        # Очки (круги и дужка)
        pygame.draw.circle(surf, (50, 50, 50), (24, 22), 6, 2)
        pygame.draw.circle(surf, (50, 50, 50), (36, 22), 6, 2)
        pygame.draw.line(surf, (50, 50, 50), (24, 22), (36, 22), 2)
        # Улыбка (зловещая)
        pygame.draw.arc(surf, BLACK, (22, 26, 16, 8), 0, math.pi, 2)
        # Очки на дужках (брови) - строгий взгляд
        pygame.draw.line(surf, BLACK, (18, 18), (28, 18), 2)
        pygame.draw.line(surf, BLACK, (32, 18), (42, 18), 2)
        # Пухлые щёки
        pygame.draw.circle(surf, (255, 180, 180), (20, 28), 4)
        pygame.draw.circle(surf, (255, 180, 180), (40, 28), 4)
        # Руки (маленькие)
        pygame.draw.ellipse(surf, SKIN, (6, 35, 10, 15))
        pygame.draw.ellipse(surf, SKIN, (44, 35, 10, 15))
        # Юбка (добавим складки)
        pygame.draw.line(surf, DARK_RED, (12, 70), (48, 70), 3)
        # Имя на лбу (шутка)
        # можно ничего не писать
        return surf

    def move_towards(self, target_pos):
        dx = target_pos[0] - self.rect.centerx
        dy = target_pos[1] - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.rect.x += (dx / dist) * self.speed
            self.rect.y += (dy / dist) * self.speed

    def update(self, player):
        if self.can_see(player):
            self.state = "chase"
            self.target = player.rect.center
        else:
            self.state = "patrol"
            self.target = None

        if self.state == "patrol":
            target_pos = self.waypoints[self.current_waypoint]
            self.move_towards(target_pos)
            if math.hypot(self.rect.centerx - target_pos[0], self.rect.centery - target_pos[1]) < 5:
                self.current_waypoint = (self.current_waypoint + 1) % len(self.waypoints)
        elif self.state == "chase":
            if self.target:
                self.move_towards(self.target)
                if not self.can_see(player):
                    self.state = "patrol"

    def can_see(self, player):
        dist = math.hypot(self.rect.centerx - player.rect.centerx,
                          self.rect.centery - player.rect.centery)
        if dist > TEACHER_VIEW_DIST:
            return False
        # Учительница видит игрока, если он в радиусе (без учёта стен для простоты)
        return True

# -------------------- Остальные классы (игрок, предметы) без изменений --------------------
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.center = (WIDTH // 2, HEIGHT // 2)
        self.flashlight_on = True
        self.keys_collected = 0

    def update(self):
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_a]:
            dx = -PLAYER_SPEED
        if keys[pygame.K_d]:
            dx = PLAYER_SPEED
        if keys[pygame.K_w]:
            dy = -PLAYER_SPEED
        if keys[pygame.K_s]:
            dy = PLAYER_SPEED
        self.rect.x += dx
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.rect.x -= dx
        self.rect.y += dy
        if self.rect.top < 0 or self.rect.bottom > HEIGHT:
            self.rect.y -= dy

    def toggle_flashlight(self):
        self.flashlight_on = not self.flashlight_on

    def draw_flashlight(self, surface):
        mask = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        mask.fill((0, 0, 0, 200))
        pygame.draw.circle(mask, (0, 0, 0, 0), self.rect.center, VIEW_RADIUS if self.flashlight_on else 40)
        surface.blit(mask, (0, 0))

class Item(pygame.sprite.Sprite):
    def __init__(self, pos, item_type="key"):
        super().__init__()
        self.type = item_type
        if item_type == "key":
            self.image = pygame.Surface((20, 20))
            self.image.fill(YELLOW)
        elif item_type == "door":
            self.image = pygame.Surface((40, 40))
            self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.center = pos

class Door(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((50, 50))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.center = pos
        self.locked = True

    def unlock(self):
        self.locked = False
        self.image.fill(BLUE)

# -------------------- Создание уровня --------------------
def create_level():
    all_sprites = pygame.sprite.Group()
    items = pygame.sprite.Group()
    doors = pygame.sprite.Group()

    player = Player()
    all_sprites.add(player)

    # Точки патрулирования учительницы
    waypoints = [(100, 100), (700, 100), (700, 500), (100, 500)]
    teacher = EnglishTeacher(waypoints)
    all_sprites.add(teacher)

    # Ключи
    key_positions = []
    for _ in range(KEY_COUNT):
        while True:
            x = random.randint(50, WIDTH-50)
            y = random.randint(50, HEIGHT-50)
            if (abs(x - teacher.rect.centerx) > 100 or abs(y - teacher.rect.centery) > 100) and \
               (abs(x - player.rect.centerx) > 80 or abs(y - player.rect.centery) > 80):
                break
        key = Item((x, y), "key")
        all_sprites.add(key)
        items.add(key)
        key_positions.append((x, y))

    # Дверь (выход)
    door = Door((WIDTH-80, HEIGHT-80))
    all_sprites.add(door)
    doors.add(door)

    return player, teacher, all_sprites, items, doors, key_positions

# -------------------- Главный цикл --------------------
def main():
    player, teacher, all_sprites, items, doors, key_positions = create_level()
    running = True
    game_over = False
    win = False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_SPACE:
                    player.toggle_flashlight()

        if not game_over and not win:
            player.update()
            teacher.update(player)

            # Сбор ключей
            collected = pygame.sprite.spritecollide(player, items, True)
            for key in collected:
                player.keys_collected += 1

            # Открытие двери
            if player.keys_collected >= KEY_COUNT:
                for door in doors:
                    door.unlock()

            # Победа
            if pygame.sprite.spritecollide(player, doors, False):
                for door in doors:
                    if not door.locked:
                        win = True
                        game_over = True

            # Поражение (столкновение с учительницей)
            if pygame.sprite.collide_rect(player, teacher):
                game_over = True

        # Рендеринг
        screen.fill(DARK)
        all_sprites.draw(screen)
        player.draw_flashlight(screen)

        # Счётчик ключей
        key_text = font.render(f"Keys: {player.keys_collected}/{KEY_COUNT}", True, WHITE)
        screen.blit(key_text, (10, 10))

        # Подпись "Учительница английского" (для атмосферы)
        if not game_over:
            teacher_label = font.render("Miss Smith (English)", True, (200, 100, 100))
            screen.blit(teacher_label, (10, 50))

        if win:
            win_text = font.render("YOU WIN! Сбежали от учительницы!", True, GREEN)
            screen.blit(win_text, (WIDTH//2 - 200, HEIGHT//2 - 20))
        elif game_over and not win:
            lose_text = font.render("GAME OVER! Учительница поймала вас!", True, RED)
            screen.blit(lose_text, (WIDTH//2 - 220, HEIGHT//2 - 20))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()