
import pygame
import sys
import math
import random
import os

# --- Initialize Pygame ---
pygame.init()

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

PLAYER_SPEED = 5
ENEMY_BASE_SPEED = 2
PROJECTILE_SPEED = 8

PLAYER_LIVES_START = 5
ENEMY_LIVES_START = 3

# --- Set up the display ---
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Military Tank Battle")

# --- Load background image ---
background = pygame.image.load("battle.jpg").convert()
background = pygame.transform.scale(
    background, (SCREEN_WIDTH, SCREEN_HEIGHT)
)

# --- Load tank images ---
player_tank_image = pygame.image.load(
    "player_tank.png"
).convert_alpha()

enemy_tank_image = pygame.image.load(
    "enemy_tank.png"
).convert_alpha()

# Resize tank images
TANK_SIZE = (55, 55)

player_tank_image = pygame.transform.smoothscale(
    player_tank_image, TANK_SIZE
)

enemy_tank_image = pygame.transform.smoothscale(
    enemy_tank_image, TANK_SIZE
)

# --- Clock ---
clock = pygame.time.Clock()

# --- Fonts ---
font_small = pygame.font.Font(None, 36)
font_large = pygame.font.Font(None, 72)
font_health = pygame.font.Font(None, 24)


# ==================================================
# TANK CLASS
# ==================================================

class Tank(pygame.sprite.Sprite):

    def __init__(self, x, y, is_player=False):

        super().__init__()

        self.is_player = is_player

        # Use the appropriate tank image
        if self.is_player:
            self.original_image = player_tank_image
        else:
            self.original_image = enemy_tank_image

        self.image = self.original_image.copy()

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.speed = PLAYER_SPEED if is_player else ENEMY_BASE_SPEED

        self.angle = 0

        self.health = (
            PLAYER_LIVES_START if is_player
            else ENEMY_LIVES_START
        )

        self.max_health = self.health

    def update(self):

        # Player tank aims towards the mouse
        if self.is_player:

            mouse_x, mouse_y = pygame.mouse.get_pos()

            self.angle = math.degrees(
                math.atan2(
                    mouse_y - self.rect.centery,
                    mouse_x - self.rect.centerx
                )
            )

        else:

            # Enemy tank targets the player
            player_pos = player_group.sprites()[0].rect.center

            self.angle = math.degrees(
                math.atan2(
                    player_pos[1] - self.rect.centery,
                    player_pos[0] - self.rect.centerx
                )
            )

            # Move towards the player slowly
            dx = player_pos[0] - self.rect.centerx
            dy = player_pos[1] - self.rect.centery

            dist = math.hypot(dx, dy)

            if dist > 300:

                self.rect.x += self.speed * dx / dist
                self.rect.y += self.speed * dy / dist

        # Rotate tank image
        # Original image is assumed to face upwards
        rotated_image = pygame.transform.rotate(
            self.original_image,
            -(self.angle + 90)
        )

        # Preserve the tank's center while rotating
        old_center = self.rect.center

        self.image = rotated_image
        self.rect = self.image.get_rect(center=old_center)

    def draw_health_bar(self, surface):

        if self.health < self.max_health:

            bar_width = self.rect.width
            bar_height = 5

            fill = (self.health / self.max_health) * bar_width

            outline_rect = pygame.Rect(
                self.rect.x,
                self.rect.y - 10,
                bar_width,
                bar_height
            )

            fill_rect = pygame.Rect(
                self.rect.x,
                self.rect.y - 10,
                fill,
                bar_height
            )

            pygame.draw.rect(surface, RED, outline_rect)
            pygame.draw.rect(surface, GREEN, fill_rect)

            health_text = font_health.render(
                str(self.health), True, BLACK
            )

            surface.blit(
                health_text,
                (
                    self.rect.centerx - health_text.get_width() // 2,
                    self.rect.y - 30
                )
            )

    def shoot(self):

        rad_angle = math.radians(self.angle)

        vel_x = math.cos(rad_angle) * PROJECTILE_SPEED
        vel_y = math.sin(rad_angle) * PROJECTILE_SPEED

        return Projectile(
            self.rect.centerx,
            self.rect.centery,
            vel_x,
            vel_y,
            self.is_player
        )


# ==================================================
# PROJECTILE CLASS
# ==================================================

class Projectile(pygame.sprite.Sprite):

    def __init__(self, x, y, vel_x, vel_y, is_player_shot):

        super().__init__()

        self.image = pygame.Surface(
            [10, 10], pygame.SRCALPHA
        )

        color = BLUE if is_player_shot else RED

        pygame.draw.circle(
            self.image, color, (5, 5), 5
        )

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.vel_x = vel_x
        self.vel_y = vel_y

        self.is_player_shot = is_player_shot

    def update(self):

        self.rect.x += self.vel_x
        self.rect.y += self.vel_y

        # Remove projectile if it goes off screen
        if (
            self.rect.right < 0
            or self.rect.left > SCREEN_WIDTH
            or self.rect.bottom < 0
            or self.rect.top > SCREEN_HEIGHT
        ):

            self.kill()


# ==================================================
# SPRITE GROUPS
# ==================================================

all_sprites = pygame.sprite.Group()

player_group = pygame.sprite.Group()
enemy_group = pygame.sprite.Group()

player_projectiles = pygame.sprite.Group()
enemy_projectiles = pygame.sprite.Group()


# ==================================================
# GAME FUNCTIONS
# ==================================================

def spawn_enemy(speed_multiplier):

    side = random.choice(
        ['top', 'bottom', 'left', 'right']
    )

    if side == 'top':

        x, y = random.randint(0, SCREEN_WIDTH), -50

    elif side == 'bottom':

        x, y = random.randint(0, SCREEN_WIDTH), SCREEN_HEIGHT + 50

    elif side == 'left':

        x, y = -50, random.randint(0, SCREEN_HEIGHT)

    else:

        x, y = SCREEN_WIDTH + 50, random.randint(0, SCREEN_HEIGHT)

    enemy = Tank(x, y, is_player=False)

    enemy.speed *= speed_multiplier

    enemy_group.add(enemy)
    all_sprites.add(enemy)


# ==================================================
# MAIN GAME LOOP
# ==================================================

def main_game_loop():

    running = True
    game_over = False

    score = 0

    enemy_spawn_rate = 120
    frame_count = 0

    # Spawn player tank
    player = Tank(
        SCREEN_WIDTH // 2,
        SCREEN_HEIGHT // 2,
        is_player=True
    )

    all_sprites.add(player)
    player_group.add(player)

    # Player shooting timer
    player_shoot_delay = 300
    last_player_shot = pygame.time.get_ticks()

    enemy_shoot_delay_base = 1500
    last_enemy_shots = {}

    while running:

        # ------------------------------------------
        # 1. EVENT HANDLING
        # ------------------------------------------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                running = False

            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and not game_over
            ):

                now = pygame.time.get_ticks()

                if now - last_player_shot > player_shoot_delay:

                    last_player_shot = now

                    projectile = player.shoot()

                    all_sprites.add(projectile)
                    player_projectiles.add(projectile)

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_r and game_over:

                    print("Restarting game...")

                    pygame.quit()

                    os.execv(
                        sys.executable,
                        [sys.executable] + sys.argv
                    )

        if not game_over:

            # --------------------------------------
            # 2. PLAYER MOVEMENT
            # --------------------------------------

            keys = pygame.key.get_pressed()

            if keys[pygame.K_UP] or keys[pygame.K_w]:
                player.rect.y -= player.speed

            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                player.rect.y += player.speed

            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player.rect.x -= player.speed

            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player.rect.x += player.speed

            # Keep player inside screen
            player.rect.clamp_ip(screen.get_rect())

            # --------------------------------------
            # 3. UPDATE GAME OBJECTS
            # --------------------------------------

            all_sprites.update()

            # --------------------------------------
            # 4. ENEMY SPAWNING
            # --------------------------------------

            frame_count += 1

            if frame_count % enemy_spawn_rate == 0:

                speed_mult = 1 + (score // 50) * 0.1

                spawn_enemy(speed_mult)

                if enemy_spawn_rate > 30:
                    enemy_spawn_rate -= 1

            # --------------------------------------
            # 5. ENEMY SHOOTING
            # --------------------------------------

            now = pygame.time.get_ticks()

            for enemy in enemy_group:

                if enemy.rect.colliderect(screen.get_rect()):

                    if enemy.rect.center not in last_enemy_shots:

                        last_enemy_shots[enemy.rect.center] = now

                    if (
                        now - last_enemy_shots[enemy.rect.center]
                        > random.randint(
                            enemy_shoot_delay_base - 500,
                            enemy_shoot_delay_base + 500
                        )
                    ):

                        last_enemy_shots[enemy.rect.center] = now

                        projectile = enemy.shoot()

                        all_sprites.add(projectile)
                        enemy_projectiles.add(projectile)

            # --------------------------------------
            # 6. COLLISION DETECTION
            # --------------------------------------

            # Player bullets hit enemy tanks
            hits = pygame.sprite.groupcollide(
                enemy_group,
                player_projectiles,
                False,
                True
            )

            for tank, projectiles_hit in hits.items():

                tank.health -= len(projectiles_hit)

                if tank.health <= 0:

                    score += 10
                    tank.kill()

            # Enemy bullets hit player tank
            hits = pygame.sprite.spritecollide(
                player,
                enemy_projectiles,
                True
            )

            for hit in hits:

                player.health -= 1

                if player.health <= 0:

                    game_over = True
                    player.kill()

        # ------------------------------------------
        # 7. DRAWING
        # ------------------------------------------

        screen.blit(background, (0, 0))

        all_sprites.draw(screen)

        # Draw enemy health bars
        for enemy in enemy_group:

            enemy.draw_health_bar(screen)

        # ------------------------------------------
        # 8. UI OVERLAY
        # ------------------------------------------

        score_text = font_small.render(
            f"Score: {score}", True, BLACK
        )

        screen.blit(score_text, (10, 10))

        lives_text = font_small.render(
            f"Player Lives: {player.health if player in player_group else 0}",
            True,
            BLACK
        )

        screen.blit(
            lives_text,
            (
                SCREEN_WIDTH - lives_text.get_width() - 10,
                10
            )
        )

        # ------------------------------------------
        # 9. GAME OVER SCREEN
        # ------------------------------------------

        if game_over:

            overlay = pygame.Surface(
                (SCREEN_WIDTH, SCREEN_HEIGHT),
                pygame.SRCALPHA
            )

            overlay.fill((0, 0, 0, 180))

            screen.blit(overlay, (0, 0))

            game_over_text = font_large.render(
                "GAME OVER", True, RED
            )

            score_final_text = font_small.render(
                f"Final Score: {score}", True, WHITE
            )

            restart_text = font_small.render(
                "Press R to Restart", True, WHITE
            )

            screen.blit(
                game_over_text,
                (
                    SCREEN_WIDTH // 2 - game_over_text.get_width() // 2,
                    SCREEN_HEIGHT // 3
                )
            )

            screen.blit(
                score_final_text,
                (
                    SCREEN_WIDTH // 2 - score_final_text.get_width() // 2,
                    SCREEN_HEIGHT // 2
                )
            )

            screen.blit(
                restart_text,
                (
                    SCREEN_WIDTH // 2 - restart_text.get_width() // 2,
                    SCREEN_HEIGHT // 2 + 50
                )
            )

        # ------------------------------------------
        # 10. UPDATE DISPLAY
        # ------------------------------------------

        pygame.display.flip()

        clock.tick(FPS)

    # Quit Pygame
    pygame.quit()
    sys.exit()


# ==================================================
# RUN THE GAME
# ==================================================

if __name__ == "__main__":

    main_game_loop()
