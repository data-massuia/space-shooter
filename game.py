"""
Space Shooter — A classic top-down space shooter built with Python + Pygame.

New concepts:
- Python syntax (indentation-based, no curly braces)
- Classes & OOP (Player, Enemy, Bullet are objects)
- Pygame sprites & sprite groups (automatic drawing + collision)
- Game loop: handle events → update → draw → tick
"""

import pygame
import random
import math
import sys

# ---- INITIALIZE PYGAME ----
# pygame.init() starts up all Pygame systems (display, sound, fonts, etc.)
pygame.init()

# ---- CONSTANTS ----
# In Python, constants are just UPPERCASE variables (no "const" keyword)
WIDTH = 600
HEIGHT = 800
FPS = 60

# Colors are (Red, Green, Blue) tuples — each value 0-255
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 80, 80)
GREEN = (80, 255, 120)
CYAN = (80, 220, 255)
DARK_BLUE = (10, 10, 30)

# ---- CREATE THE WINDOW ----
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter")
clock = pygame.time.Clock()

# ---- FONTS ----
font_big = pygame.font.Font(None, 64)
font_med = pygame.font.Font(None, 36)
font_small = pygame.font.Font(None, 24)


# ============================================================
# CLASSES — Python's way of organizing code into objects
# A class is a BLUEPRINT. An instance is a THING built from it.
# ============================================================

class Star:
    """A background star for the scrolling starfield effect."""

    def __init__(self):
        # __init__ is the CONSTRUCTOR — runs when you create a Star()
        # "self" is like "this" in JavaScript — refers to THIS object
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(0.5, 3)
        self.brightness = random.randint(100, 255)
        self.size = 1 if self.speed < 1.5 else 2

    def update(self):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = 0
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        color = (self.brightness, self.brightness, self.brightness)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), self.size)


class Player(pygame.sprite.Sprite):
    """
    The player's spaceship.

    Inherits from pygame.sprite.Sprite — this gives us:
    - self.image (what to draw)
    - self.rect (position & size — used for collision too)
    - Automatic drawing when added to a sprite group
    """

    def __init__(self):
        # super().__init__() calls the PARENT class constructor
        # This is like calling pygame.sprite.Sprite.__init__()
        super().__init__()

        # Draw the ship as a polygon (triangle shape)
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        # A polygon is defined by a list of (x, y) points
        pygame.draw.polygon(self.image, CYAN, [(20, 0), (0, 40), (40, 40)])
        pygame.draw.polygon(self.image, WHITE, [(20, 5), (5, 35), (35, 35)], 2)

        # rect = the rectangle around the sprite (position + size)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2  # // is integer division in Python
        self.rect.bottom = HEIGHT - 20

        self.speed = 6
        self.shoot_delay = 200  # milliseconds between shots
        self.last_shot = pygame.time.get_ticks()
        self.lives = 3
        self.score = 0
        self.power = 1  # 1 = single shot, 2 = double, 3 = triple

    def update(self):
        # pygame.key.get_pressed() returns a dict of ALL keys (True/False)
        # This is like the "keys" object we used in Pong (Project 3)
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += self.speed

        # Keep player on screen (clamp)
        self.rect.left = max(0, self.rect.left)
        self.rect.right = min(WIDTH, self.rect.right)
        self.rect.top = max(0, self.rect.top)
        self.rect.bottom = min(HEIGHT, self.rect.bottom)

        # Auto-shoot if holding space
        if keys[pygame.K_SPACE]:
            self.shoot()

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            if self.power >= 3:
                # Triple shot — spread pattern
                Bullet(self.rect.centerx, self.rect.top, -2)
                Bullet(self.rect.centerx, self.rect.top, 0)
                Bullet(self.rect.centerx, self.rect.top, 2)
            elif self.power >= 2:
                # Double shot
                Bullet(self.rect.centerx - 10, self.rect.top, 0)
                Bullet(self.rect.centerx + 10, self.rect.top, 0)
            else:
                # Single shot
                Bullet(self.rect.centerx, self.rect.top, 0)


class Bullet(pygame.sprite.Sprite):
    """A bullet fired by the player. Moves upward."""

    def __init__(self, x, y, dx):
        super().__init__()
        self.image = pygame.Surface((4, 12), pygame.SRCALPHA)
        pygame.draw.rect(self.image, YELLOW, (0, 0, 4, 12))
        self.rect = self.image.get_rect(center=(x, y))
        self.speed_y = -10
        self.speed_x = dx

        # Add to the global bullets group (so it gets drawn + checked)
        bullets_group.add(self)
        all_sprites.add(self)

    def update(self):
        self.rect.y += self.speed_y
        self.rect.x += self.speed_x
        # Remove if off screen
        if self.rect.bottom < 0 or self.rect.left > WIDTH or self.rect.right < 0:
            self.kill()  # Removes from ALL groups


class Enemy(pygame.sprite.Sprite):
    """An enemy ship. Moves downward and weaves side to side."""

    def __init__(self, enemy_type="basic"):
        super().__init__()
        self.enemy_type = enemy_type

        if enemy_type == "basic":
            self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
            pygame.draw.polygon(self.image, RED, [(15, 30), (0, 0), (30, 0)])
            self.hp = 1
            self.speed = random.uniform(1.5, 3)
            self.points = 100
        elif enemy_type == "tough":
            self.image = pygame.Surface((36, 36), pygame.SRCALPHA)
            pygame.draw.polygon(self.image, (255, 165, 0), [(18, 36), (0, 0), (36, 0)])
            pygame.draw.polygon(self.image, YELLOW, [(18, 30), (6, 6), (30, 6)], 2)
            self.hp = 3
            self.speed = random.uniform(1, 2)
            self.points = 250
        elif enemy_type == "boss":
            self.image = pygame.Surface((60, 50), pygame.SRCALPHA)
            pygame.draw.polygon(self.image, (200, 0, 200), [(30, 50), (0, 0), (60, 0)])
            pygame.draw.polygon(self.image, (255, 100, 255), [(30, 42), (8, 6), (52, 6)], 2)
            self.hp = 15
            self.speed = 0.8
            self.points = 1000

        self.rect = self.image.get_rect()
        self.rect.x = random.randint(10, WIDTH - 50)
        self.rect.y = random.randint(-100, -40)

        # Weaving motion
        self.base_x = float(self.rect.x)
        self.wave_offset = random.uniform(0, math.pi * 2)
        self.wave_amount = random.uniform(20, 50)

    def update(self):
        self.rect.y += self.speed
        # Sine wave side-to-side movement
        self.rect.x = int(self.base_x + math.sin(pygame.time.get_ticks() / 500 + self.wave_offset) * self.wave_amount)

        # Remove if off screen
        if self.rect.top > HEIGHT + 20:
            self.kill()

    def hit(self):
        """Called when hit by a bullet. Returns True if enemy is destroyed."""
        self.hp -= 1
        if self.hp <= 0:
            # Spawn an explosion
            Explosion(self.rect.center)
            return True
        return False


class Explosion(pygame.sprite.Sprite):
    """A visual explosion effect — expands then fades."""

    def __init__(self, center):
        super().__init__()
        self.radius = 5
        self.max_radius = 30
        self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=center)
        self.alpha = 255

        all_sprites.add(self)

    def update(self):
        self.radius += 2
        self.alpha -= 15

        if self.alpha <= 0:
            self.kill()
            return

        self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
        color = (255, 200, 50, max(0, self.alpha))
        pygame.draw.circle(self.image, color, (30, 30), int(self.radius))


class PowerUp(pygame.sprite.Sprite):
    """A power-up that drops from destroyed enemies."""

    def __init__(self, x, y, kind):
        super().__init__()
        self.kind = kind  # "power", "life", "speed"

        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        if kind == "power":
            pygame.draw.circle(self.image, YELLOW, (10, 10), 10)
            pygame.draw.circle(self.image, WHITE, (10, 10), 10, 2)
        elif kind == "life":
            pygame.draw.circle(self.image, GREEN, (10, 10), 10)
            pygame.draw.circle(self.image, WHITE, (10, 10), 10, 2)

        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2

        powerups_group.add(self)
        all_sprites.add(self)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.kill()


# ============================================================
# SPRITE GROUPS — Pygame's way of managing collections of objects
# Instead of arrays + for loops, groups handle drawing + updating
# ============================================================

all_sprites = pygame.sprite.Group()
enemies_group = pygame.sprite.Group()
bullets_group = pygame.sprite.Group()
powerups_group = pygame.sprite.Group()


# ============================================================
# GAME FUNCTIONS
# ============================================================

def spawn_wave(wave_num):
    """Spawn a wave of enemies based on wave number."""
    # More enemies and tougher types on higher waves
    basic_count = 3 + wave_num
    tough_count = max(0, wave_num - 2)

    for i in range(basic_count):
        e = Enemy("basic")
        e.rect.y = random.randint(-300, -40)
        enemies_group.add(e)
        all_sprites.add(e)

    for i in range(tough_count):
        e = Enemy("tough")
        e.rect.y = random.randint(-400, -100)
        enemies_group.add(e)
        all_sprites.add(e)

    # Boss every 5 waves
    if wave_num % 5 == 0 and wave_num > 0:
        boss = Enemy("boss")
        boss.rect.centerx = WIDTH // 2
        boss.rect.y = -60
        enemies_group.add(boss)
        all_sprites.add(boss)


def draw_hud(surface, player, wave):
    """Draw the heads-up display (score, lives, wave number)."""
    # Score
    score_text = font_med.render(f"Score: {player.score}", True, WHITE)
    surface.blit(score_text, (10, 10))

    # Wave
    wave_text = font_small.render(f"Wave {wave}", True, CYAN)
    surface.blit(wave_text, (WIDTH // 2 - wave_text.get_width() // 2, 10))

    # Lives (draw hearts)
    for i in range(player.lives):
        x = WIDTH - 30 - i * 25
        pygame.draw.polygon(surface, RED, [
            (x, 18), (x - 7, 10), (x - 10, 14),
            (x - 7, 22), (x, 28),
            (x + 7, 22), (x + 10, 14), (x + 7, 10)
        ])

    # Power level
    power_text = font_small.render(f"Power: {'★' * player.power}", True, YELLOW)
    surface.blit(power_text, (10, 40))

    # HP bar (thin line at bottom)
    bar_width = WIDTH - 20
    pygame.draw.rect(surface, (40, 40, 40), (10, HEIGHT - 15, bar_width, 8))
    hp_pct = player.lives / 3
    color = GREEN if hp_pct > 0.6 else YELLOW if hp_pct > 0.3 else RED
    pygame.draw.rect(surface, color, (10, HEIGHT - 15, int(bar_width * hp_pct), 8))


def draw_title_screen(surface, stars):
    """Draw the title/start screen."""
    surface.fill(DARK_BLUE)
    for star in stars:
        star.update()
        star.draw(surface)

    title = font_big.render("SPACE SHOOTER", True, CYAN)
    surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))

    subtitle = font_med.render("Arrow keys / WASD to move", True, WHITE)
    surface.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 300))

    shoot_text = font_med.render("SPACE to shoot", True, WHITE)
    surface.blit(shoot_text, (WIDTH // 2 - shoot_text.get_width() // 2, 340))

    start_text = font_med.render("Press ENTER to start", True, YELLOW)
    # Blinking effect
    if pygame.time.get_ticks() % 1000 < 700:
        surface.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, 450))


def draw_game_over(surface, stars, score):
    """Draw the game over screen."""
    surface.fill(DARK_BLUE)
    for star in stars:
        star.update()
        star.draw(surface)

    over_text = font_big.render("GAME OVER", True, RED)
    surface.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, 250))

    score_text = font_med.render(f"Final Score: {score}", True, WHITE)
    surface.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 340))

    restart_text = font_med.render("Press ENTER to play again", True, YELLOW)
    if pygame.time.get_ticks() % 1000 < 700:
        surface.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, 420))


# ============================================================
# MAIN GAME LOOP
# ============================================================

def main():
    """
    The main function — Python convention for the entry point.

    The game loop is the SAME pattern as Pong (Project 3):
    1. Handle events (input)
    2. Update game state
    3. Draw everything
    4. Tick (cap framerate)
    """
    # We use "global" to modify module-level groups inside this function
    global all_sprites, enemies_group, bullets_group, powerups_group

    # Create starfield background
    stars = [Star() for _ in range(100)]  # List comprehension — Python shorthand!

    state = "title"  # title, playing, game_over
    wave = 0
    wave_timer = 0
    final_score = 0

    player = None

    # ---- THE GAME LOOP ----
    running = True
    while running:
        # 1. HANDLE EVENTS
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_RETURN:
                    if state == "title":
                        # Start new game
                        state = "playing"
                        wave = 0
                        wave_timer = 0

                        # Reset all sprite groups
                        all_sprites = pygame.sprite.Group()
                        enemies_group = pygame.sprite.Group()
                        bullets_group = pygame.sprite.Group()
                        powerups_group = pygame.sprite.Group()

                        player = Player()
                        all_sprites.add(player)

                    elif state == "game_over":
                        state = "title"

        # 2. UPDATE + 3. DRAW based on state
        if state == "title":
            draw_title_screen(screen, stars)

        elif state == "playing" and player:
            # Spawn waves when all enemies are gone
            if len(enemies_group) == 0:
                wave += 1
                wave_timer = pygame.time.get_ticks()
                spawn_wave(wave)

            # Update all sprites
            all_sprites.update()

            # Update stars
            for star in stars:
                star.update()

            # ---- COLLISION DETECTION ----
            # pygame.sprite.groupcollide(groupA, groupB, killA, killB)
            # Returns a dict of collisions. True = auto-remove on collision.
            hits = pygame.sprite.groupcollide(bullets_group, enemies_group, True, False)
            for bullet, enemy_list in hits.items():
                for enemy in enemy_list:
                    if enemy.hit():
                        player.score += enemy.points
                        enemy.kill()
                        # Chance to drop a power-up
                        if random.random() < 0.15:
                            kind = random.choice(["power", "life"])
                            PowerUp(enemy.rect.centerx, enemy.rect.centery, kind)

            # Check player-enemy collision
            enemy_hits = pygame.sprite.spritecollide(player, enemies_group, True)
            for enemy in enemy_hits:
                Explosion(enemy.rect.center)
                player.lives -= 1
                if player.lives <= 0:
                    state = "game_over"
                    final_score = player.score
                    Explosion(player.rect.center)

            # Check player-powerup collision
            powerup_hits = pygame.sprite.spritecollide(player, powerups_group, True)
            for pu in powerup_hits:
                if pu.kind == "power":
                    player.power = min(3, player.power + 1)
                elif pu.kind == "life":
                    player.lives = min(5, player.lives + 1)

            # ---- DRAW ----
            screen.fill(DARK_BLUE)
            for star in stars:
                star.draw(screen)
            all_sprites.draw(screen)  # Draws ALL sprites in the group!
            draw_hud(screen, player, wave)

        elif state == "game_over":
            draw_game_over(screen, stars, final_score)

        # 4. TICK — cap at 60 FPS
        pygame.display.flip()  # Like "swapping the buffer" — shows what we drew
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


# ---- PYTHON ENTRY POINT ----
# This runs only when you execute "python game.py" directly
# It does NOT run if someone imports this file as a module
if __name__ == "__main__":
    main()
