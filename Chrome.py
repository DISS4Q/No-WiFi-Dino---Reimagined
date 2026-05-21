import pygame
import os
import math
import random
import json
import asyncio
import sys

pygame.init()

# ------------------ AUDIO SAFE INIT ------------------
try:
    pygame.mixer.init()
except:
    print("Audio no disponible en este entorno")

# ------------------ SETTINGS ------------------
def save_settings():
    data = {
        "music_on": music_on,
        "volume": volume
    }
    with open("settings.json", "w") as f:
        json.dump(data, f)

def load_settings():
    global music_on, volume

    try:
        with open("settings.json", "r") as f:
            data = json.load(f)
            music_on = data.get("music_on", True)
            volume = data.get("volume", 0.5)
    except:
        music_on = True
        volume = 0.5

load_settings()

# SOLO si mixer existe
if pygame.mixer.get_init():
    pygame.mixer.music.set_volume(volume)

# ------------------ BASE DIR ------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ------------------ SAFE SOUND LOADER ------------------
def load_sound_safe(path):
    if not pygame.mixer.get_init():
        return None

    full_path = os.path.join(BASE_DIR, path)
    try:
        return pygame.mixer.Sound(full_path)
    except:
        print("No se pudo cargar sonido:", path)
        return None

# ------------------ SOUNDS ------------------
click_sound = load_sound_safe("Assets/Audio/click.ogg")
hover_sound = load_sound_safe("Assets/Audio/hover.ogg")
jump_sound = load_sound_safe("Assets/Audio/jump.ogg")
gameover_sound = load_sound_safe("Assets/Audio/GameOver.ogg")

LOADING_SOUND = load_sound_safe("Assets/Audio/loading.ogg")

death_sound = load_sound_safe("Assets/Audio/death.ogg")
duck_sound = load_sound_safe("Assets/Audio/duck.ogg")
fall_sound = load_sound_safe("Assets/Audio/fall.ogg")
step_sound = load_sound_safe("Assets/Audio/step.ogg")
land_sound = load_sound_safe("Assets/Audio/land.ogg")

# volumen solo si existen
for s, v in [
    (death_sound, 1.0),
    (duck_sound, 0.7),
    (fall_sound, 0.2),
    (step_sound, 0.4),
    (land_sound, 0.8),
]:
    if s:
        s.set_volume(v)

# ------------------ MUSIC PATHS ------------------
MAIN_MUSIC_PATH = os.path.join(BASE_DIR, "Assets/Audio/main.ogg")
MENU_MUSIC_PATH = os.path.join(BASE_DIR, "Assets/Audio/menu_music.ogg")

# ------------------ TIPS ------------------
TIPS = [
    "Tip: salta sobre los cactus",
    "Tip: agachate con los pajaros",
    "Tip: calcula bien tus aterrizajes",
    "Tip: disfruta el juego por favor",
    "Tip: usa el doble salto con cuidado"
]

music_on = True

# ------------------ MUSIC CONTROL ------------------
def play_menu_music():
    if music_on and pygame.mixer.get_init():
        try:
            pygame.mixer.music.load(MENU_MUSIC_PATH)
            pygame.mixer.music.play(-1)
        except:
            pass

def stop_menu_music():
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()

# ------------------ IMAGE SAFE LOADER ------------------
def load_image_safe(path, size=(50, 50)):
    full_path = os.path.join(BASE_DIR, path)
    try:
        return pygame.image.load(full_path).convert_alpha()
    except:
        surface = pygame.Surface(size)
        surface.fill((255, 0, 0))
        return surface

# ------------------ SCREEN ------------------
SCREEN_HEIGHT = 600
SCREEN_WIDTH = 1100
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dino Game PRO")

# ------------------ ASSETS ------------------
RUNNING = [
    load_image_safe("Assets/Dino/DinoRun1.png"),
    load_image_safe("Assets/Dino/DinoRun2.png")
]

JUMPING = load_image_safe("Assets/Dino/DinoJump.png")

DUCKING = [
    load_image_safe("Assets/Dino/DinoDuck1.png"),
    load_image_safe("Assets/Dino/DinoDuck2.png")
]

SMALL_CACTUS = [
    load_image_safe("Assets/Cactus/SmallCactus1.png"),
    load_image_safe("Assets/Cactus/SmallCactus2.png"),
    load_image_safe("Assets/Cactus/SmallCactus3.png")
]

LARGE_CACTUS = [
    load_image_safe("Assets/Cactus/LargeCactus1.png"),
    load_image_safe("Assets/Cactus/LargeCactus2.png"),
    load_image_safe("Assets/Cactus/LargeCactus3.png")
]

BIRD = [
    load_image_safe("Assets/Bird/Bird1.png"),
    load_image_safe("Assets/Bird/Bird2.png")
]

CLOUD = load_image_safe("Assets/Other/Cloud.png")
BG = load_image_safe("Assets/Other/Track.png", (1100, 200))

def loading_screen():
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 50)
    small_font = pygame.font.Font(None, 28)

    start_time = pygame.time.get_ticks()

    LOADING_DURATION = 13000

    loading_texts = ["Cargando", "Cargando.", "Cargando..", "Cargando..."]
    text_index = 0
    last_text_change = 0

    tip_index = 0
    last_tip_change = 0
    tip_delay = 4000

    alpha = 0
    fade_direction = 1

    angle = 0

    if LOADING_SOUND:
        LOADING_SOUND.play(-1)

    loading_particles = []
    for _ in range(40):
        loading_particles.append([
            random.randint(0, SCREEN_WIDTH),
            random.randint(0, SCREEN_HEIGHT),
            random.uniform(0.5, 1.5)
        ])

    tip_alpha = 200
    tip_dir = -3

    freeze_timer = 0
    freeze_duration = 0

    running = True

    while running:
        current_time = pygame.time.get_ticks()
        elapsed = current_time - start_time

        SCREEN.fill((0, 0, 0))

        # ---------------- PARTICLES ----------------
        for p in loading_particles:
            p[0] += p[2]

            if p[0] > SCREEN_WIDTH:
                p[0] = 0
                p[1] = random.randint(0, SCREEN_HEIGHT)

            pygame.draw.circle(
                SCREEN,
                (25, 25, 25),
                (int(p[0]), int(p[1])),
                2
            )

        # ---------------- FAKE FREEZE (SAFE VERSION) ----------------
        if freeze_duration <= 0 and random.randint(0, 600) == 1:
            freeze_duration = random.randint(15, 35)

        if freeze_duration > 0:
            freeze_duration -= 1
            # NO delay (web-safe)
            if freeze_duration % 3 == 0:
                pygame.display.flip()
                clock.tick(20)

        # ---------------- SPINNER (PYBAG SAFE) ----------------
        angle += 0.08
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2

        segments = 10
        radius = 35

        for i in range(segments):
            offset = angle + (math.pi * 2 / segments) * i

            x = center_x + math.cos(offset) * radius
            y = center_y + math.sin(offset) * radius

            active = i == int(angle * 2) % segments
            color = (255, 255, 255) if active else (120, 120, 120)
            size = 6 if active else 3

            pygame.draw.circle(SCREEN, color, (int(x), int(y)), size)

        # ---------------- TEXT ANIMATION ----------------
        if current_time - last_text_change > 300:
            text_index = (text_index + 1) % len(loading_texts)
            last_text_change = current_time

        alpha += fade_direction * 5
        if alpha >= 255:
            alpha = 255
            fade_direction = -1
        elif alpha <= 100:
            alpha = 100
            fade_direction = 1

        text = loading_texts[text_index]

        glow = font.render(text, True, (80, 80, 255))
        main = font.render(text, True, (255, 255, 255))

        glow.set_alpha(int(alpha * 0.4))
        main.set_alpha(alpha)

        SCREEN.blit(glow, (center_x - 100 + 2, center_y + 72))
        SCREEN.blit(main, (center_x - 100, center_y + 70))

        # ---------------- TIPS ----------------
        if current_time - last_tip_change > tip_delay:
            tip_index = (tip_index + 1) % len(TIPS)
            last_tip_change = current_time

        tip_text = "TIP: " + TIPS[tip_index]

        shadow = small_font.render(tip_text, True, (0, 0, 0))
        text_surf = small_font.render(tip_text, True, (200, 200, 200))

        tip_alpha += tip_dir
        if tip_alpha < 120 or tip_alpha > 220:
            tip_dir *= -1

        shadow.set_alpha(tip_alpha)
        text_surf.set_alpha(tip_alpha)

        SCREEN.blit(shadow, (center_x - 198, center_y + 202))
        SCREEN.blit(text_surf, (center_x - 200, center_y + 200))

        # ---------------- BAR ----------------
        progress = min(elapsed / LOADING_DURATION, 1.0)
        fake_progress = progress ** 0.6

        bar_width = 400
        bar_x = center_x - bar_width // 2
        bar_y = center_y + 130

        pygame.draw.rect(SCREEN, (40, 40, 40), (bar_x, bar_y, bar_width, 20), border_radius=6)

        fill_width = int(bar_width * fake_progress)

        pygame.draw.rect(
            SCREEN,
            (255, 255, 255),
            (bar_x, bar_y, fill_width, 20),
            border_radius=6
        )

        percent = int(fake_progress * 100)
        percent_text = small_font.render(f"{percent}%", True, (255, 255, 255))
        SCREEN.blit(percent_text, (center_x - 20, bar_y + 30))

        pygame.display.update()
        clock.tick(60)

        # ---------------- EXIT ----------------
        if elapsed >= LOADING_DURATION:
            running = False

    if LOADING_SOUND:
        LOADING_SOUND.stop()

    transition_zoom()

def transition_zoom():
    snapshot = SCREEN.copy()
    clock = pygame.time.Clock()

    pygame.mixer.music.fadeout(500)

    duration = 30
    shake_intensity = 6

    center_x = SCREEN_WIDTH // 2
    center_y = SCREEN_HEIGHT // 2

    for i in range(duration):
        t = i / duration

        # easing tipo "impacto"
        scale = 1 + (t * t) * 0.8

        new_width = int(SCREEN_WIDTH * scale)
        new_height = int(SCREEN_HEIGHT * scale)

        scaled = pygame.transform.smoothscale(snapshot, (new_width, new_height))

        # centrado
        x = (new_width - SCREEN_WIDTH) // 2
        y = (new_height - SCREEN_HEIGHT) // 2

        # shake suave (menos agresivo para web)
        shake_x = int((random.random() - 0.5) * 2 * shake_intensity * (1 - t))
        shake_y = int((random.random() - 0.5) * 2 * shake_intensity * (1 - t))

        SCREEN.blit(scaled, (-x + shake_x, -y + shake_y))

        # flash controlado (menos pesado que circle spam)
        if i < 10:
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash.fill((255, 255, 255))
            flash.set_alpha(120 - i * 10)
            SCREEN.blit(flash, (0, 0))

        # fade oscuro progresivo
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(255 * t)))
        SCREEN.blit(overlay, (0, 0))

        pygame.display.flip()
        clock.tick(60)

class Dinosaur:
    X_POS = 80
    Y_POS = 310
    Y_POS_DUCK = 340
    JUMP_VEL = 8.5

    def __init__(self):
        self.run_img = RUNNING
        self.jump_img = JUMPING
        self.duck_img = DUCKING

        self.dino_run = True
        self.dino_jump = False
        self.dino_duck = False

        self.on_ground = True
        self.jump_key_released = True

        self.jump_vel = self.JUMP_VEL
        self.step_index = 0

        self.image = self.run_img[0]
        self.rect = self.image.get_rect()
        self.rect.x = self.X_POS
        self.rect.y = self.Y_POS

        self.was_in_air = False

        self.dust_effect = []

        # anti spam audio (IMPORTANTE EN WEB)
        self.last_step_sound = 0
        self.step_delay = 120  # ms

    def update(self, keys):
        up = keys[pygame.K_UP]
        down = keys[pygame.K_DOWN]

        if not up:
            self.jump_key_released = True

        if up and self.on_ground and self.jump_key_released:
            self.dino_jump = True
            self.dino_run = False
            self.dino_duck = False
            self.on_ground = False
            self.jump_key_released = False

            jump_sound.play()

        elif down:
            if self.dino_jump:
                self.jump_vel -= 2.5
                fall_sound.play()

            self.dino_duck = True
            self.dino_run = False

        elif self.on_ground:
            self.dino_run = True
            self.dino_duck = False
            self.dino_jump = False

        if self.dino_jump:
            self.jump()
        elif self.dino_duck:
            self.duck()
        else:
            self.run()

        if self.step_index >= 10:
            self.step_index = 0

    def run(self):
        self.image = self.run_img[self.step_index // 5]
        self.rect.y = self.Y_POS
        self.step_index += 1

        # anti spam (web safe)
        now = pygame.time.get_ticks()
        if now - self.last_step_sound > self.step_delay:
            step_sound.play(maxtime=150)
            self.last_step_sound = now

    def duck(self):
        self.image = self.duck_img[self.step_index // 5]
        self.rect.y = self.Y_POS_DUCK
        self.step_index += 1

    def jump(self):
        self.image = self.jump_img
        self.rect.y -= self.jump_vel * 4
        self.jump_vel -= 0.8

        # dust ligero
        if random.randint(0, 4) == 0:
            self.dust_effect.append([
                self.rect.centerx,
                self.rect.bottom,
                random.randint(-1, 1),
                random.randint(-2, 0),
                random.randint(4, 6),
                18
            ])

        if self.rect.y >= self.Y_POS:
            self.rect.y = self.Y_POS
            self.dino_jump = False
            self.jump_vel = self.JUMP_VEL
            self.on_ground = True

            land_sound.play()

            for _ in range(6):
                self.dust_effect.append([
                    self.rect.centerx,
                    self.rect.bottom,
                    random.randint(-2, 2),
                    random.randint(-2, 0),
                    random.randint(4, 7),
                    20
                ])

            self.was_in_air = False

    def draw(self, screen):
        screen.blit(self.image, self.rect)

        # sombra optimizada (sin surfaces extra pesadas)
        shadow_width = int(40 * (0.5 if not self.on_ground else 1))
        shadow = pygame.Rect(
            self.rect.centerx - shadow_width // 2,
            self.Y_POS + 55,
            shadow_width,
            8
        )
        pygame.draw.ellipse(screen, (0, 0, 0, 80), shadow)

        # partículas (SAFE iteration)
        new_dust = []

        for d in self.dust_effect:
            x, y, vx, vy, size, life = d

            pygame.draw.circle(screen, (220, 220, 220), (int(x), int(y)), size)

            x += vx
            y += vy

            vx *= 0.95
            vy += 0.2
            life -= 1

            if life > 0 and size > 0.5:
                new_dust.append([x, y, vx, vy, size, life])

        self.dust_effect = new_dust

# ------------------ OBSTACLES ------------------
class Obstacle:
    def __init__(self, image):
        self.image = image
        self.type = random.randint(0, len(image) - 1)

        self.rect = self.image[self.type].get_rect()
        self.rect.x = SCREEN_WIDTH

    def update(self):
        self.rect.x -= game_speed

        # FIX PYBAG: no pop dentro de clase (rompe listas en web)
        if self.rect.x < -self.rect.width:
            self.rect.x = SCREEN_WIDTH + random.randint(200, 600)
            self.type = random.randint(0, len(self.image) - 1)

    def draw(self, screen):
        screen.blit(self.image[self.type], self.rect)


class SmallCactus(Obstacle):
    def __init__(self, image):
        super().__init__(image)
        self.rect.y = 325


class LargeCactus(Obstacle):
    def __init__(self, image):
        super().__init__(image)
        self.rect.y = 300


class Bird(Obstacle):
    def __init__(self, image):
        super().__init__(image)
        self.rect.y = 250
        self.index = 0
        self.anim_speed = 6  # control de animacion

    def draw(self, screen):
        self.index += 1

        if self.index >= self.anim_speed * 2:
            self.index = 0

        frame = self.image[self.index // self.anim_speed]
        screen.blit(frame, self.rect)


# ------------------ CLOUD (PYBAG SAFE) ------------------
class Cloud:
    def __init__(self):
        self.x = SCREEN_WIDTH + random.randint(500, 1000)
        self.y = random.randint(50, 150)

        self.scale = random.uniform(0.6, 1.2)
        self.speed = random.uniform(0.2, 0.6)

        # IMPORTANT: pre-scale ONLY ONCE (web optimization)
        base_w = int(CLOUD.get_width() * self.scale)
        base_h = int(CLOUD.get_height() * self.scale)

        self.image = pygame.transform.smoothscale(CLOUD, (base_w, base_h))
        self.image.set_alpha(random.randint(120, 200))

    def update(self):
        self.x -= game_speed * self.speed

        if self.x < -self.image.get_width():
            self.x = SCREEN_WIDTH + random.randint(800, 1500)
            self.y = random.randint(50, 150)

    def draw(self, screen):
        screen.blit(self.image, (int(self.x), self.y))

def main():
    global game_speed, x_pos_bg, y_pos_bg, points, obstacles

    run = True
    clock = pygame.time.Clock()

    if music_on:
        pygame.mixer.music.stop()
        pygame.mixer.music.load(MAIN_MUSIC_PATH)
        pygame.mixer.music.play(-1, fade_ms=500)
        pygame.mixer.music.set_volume(volume)

    player = Dinosaur()
    clouds = [Cloud() for _ in range(3)]

    game_speed = 20
    x_pos_bg = 0
    y_pos_bg = 380

    speed_effect = 0
    points = 0
    font = pygame.font.Font("freesansbold.ttf", 20)

    obstacles = []
    death_count = 0

    score_freeze = 0
    freeze_value = 0
    blink_timer = 0
    show_score = True

    last_checkpoint = 0

    day_mode = True
    last_day_switch = 0
    bg_transition = 0

    speed_lines = [
        [random.randint(0, SCREEN_WIDTH), random.randint(250, SCREEN_HEIGHT - 30), random.randint(40, 120)]
        for _ in range(8)
    ]

    particles = [
        [random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT), random.uniform(0.5, 2)]
        for _ in range(25)
    ]

    # ---------------- SCORE ----------------
    def score():
        nonlocal speed_effect, score_freeze, freeze_value, blink_timer, show_score
        nonlocal last_checkpoint, day_mode, last_day_switch, bg_transition
        global points, game_speed

        if score_freeze > 0:
            score_freeze -= 1
            blink_timer += 1
            show_score = (blink_timer // 5) % 2 == 0
            display_points = freeze_value

        else:
            show_score = True
            points += 1
            display_points = points

            if points % 100 == 0:
                game_speed += 1

            if points % 200 == 0 and points != last_checkpoint:
                last_checkpoint = points
                score_freeze = 30
                freeze_value = points
                blink_timer = 0

            if points % 500 == 0:
                pygame.mixer.Sound("Assets/Audio/speedup.ogg").play()

            if points > 500:
                speed_effect = min(50, speed_effect + 1)

            # ciclo dia noche
            if points >= 1000 and points % 1000 == 0 and points != last_day_switch:
                last_day_switch = points
                day_mode = not day_mode
                bg_transition = 60

        if not show_score:
            return

        text = font.render(f"Points: {display_points}", True, (0, 0, 0))
        rect = text.get_rect(center=(1000, 40))

        SCREEN.blit(text, rect)

    # ---------------- BACKGROUND ----------------
    def background():
        global x_pos_bg

        w = BG.get_width()

        if not day_mode:
            shade = pygame.Surface((SCREEN_WIDTH, 60), pygame.SRCALPHA)
            pygame.draw.rect(shade, (0, 0, 0, 120), shade.get_rect())
            SCREEN.blit(shade, (0, y_pos_bg + 40))

        SCREEN.blit(BG, (x_pos_bg, y_pos_bg))
        SCREEN.blit(BG, (x_pos_bg + w, y_pos_bg))

        x_pos_bg -= game_speed

        if x_pos_bg <= -w:
            x_pos_bg = 0

    # ---------------- LOOP ----------------
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        bg = (255, 255, 255) if day_mode else (5, 5, 5)
        SCREEN.fill(bg)

        # fade transición noche/dia
        if bg_transition > 0:
            bg_transition -= 1
            fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            fade.fill((0, 0, 0))
            fade.set_alpha(8 * bg_transition)
            SCREEN.blit(fade, (0, 0))

        # partículas
        for p in particles:
            p[0] -= p[2] * (game_speed / 10)

            if p[0] < 0:
                p[0] = SCREEN_WIDTH
                p[1] = random.randint(0, SCREEN_HEIGHT)

            pygame.draw.circle(SCREEN, (200, 200, 200), (int(p[0]), int(p[1])), 2)

        # speed lines
        for line in speed_lines:
            line[0] -= game_speed * 1.2

            if line[0] < -line[2]:
                line[0] = SCREEN_WIDTH + random.randint(50, 200)
                line[1] = random.randint(220, SCREEN_HEIGHT - 40)
                line[2] = random.randint(40, 120)

            surf = pygame.Surface((line[2], 3), pygame.SRCALPHA)
            pygame.draw.rect(surf, (200, 200, 200, 140), (0, 0, line[2], 3))
            SCREEN.blit(surf, (line[0], line[1]))

        # speed overlay
        if speed_effect > 0:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill((255, 255, 255))
            overlay.set_alpha(min(80, speed_effect))
            SCREEN.blit(overlay, (0, 0))

        keys = pygame.key.get_pressed()

        player.draw(SCREEN)
        player.update(keys)

        if len(obstacles) == 0:
            r = random.randint(0, 2)
            if r == 0:
                obstacles.append(SmallCactus(SMALL_CACTUS))
            elif r == 1:
                obstacles.append(LargeCactus(LARGE_CACTUS))
            else:
                obstacles.append(Bird(BIRD))

        # obstacles
        for o in obstacles:
            if not day_mode:
                glow = pygame.Surface((o.rect.width + 8, o.rect.height + 8), pygame.SRCALPHA)
                pygame.draw.rect(glow, (0, 0, 0, 120), glow.get_rect(), border_radius=5)
                SCREEN.blit(glow, (o.rect.x - 4, o.rect.y - 4))

            o.draw(SCREEN)
            o.update()

            if player.rect.colliderect(o.rect):
                death_sound.play()

                for i in range(10):
                    SCREEN.fill((255, 0, 0))
                    pygame.display.update()
                    pygame.time.delay(30)

                death_count += 1
                result = game_over_screen(death_count)

                if result == "menu":
                    return  # o break
                elif result == "exit":
                    pygame.quit()
                    exit()

        background()

        for c in clouds:
            c.draw(SCREEN)
            c.update()

        score()

        clock.tick(30)
        pygame.display.update()

def menu(death_count=0):
    global points

    clock = pygame.time.Clock()
    run = True

    pygame.mixer.music.stop()
    pygame.mixer.music.unload()  # importante
    play_menu_music()

    click = pygame.mixer.Sound("Assets/Audio/click.ogg")

    player = Dinosaur()
    player.step_index = 0

    particles = [
        [random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT), random.randint(1, 3)]
        for _ in range(25)
    ]

    font_small = pygame.font.Font("freesansbold.ttf", 25)

    buttons = [
        {"rect": pygame.Rect(SCREEN_WIDTH//2 - 100, 200, 200, 60), "text": "Jugar", "scale": 1, "hovered": False},
        {"rect": pygame.Rect(SCREEN_WIDTH//2 - 100, 300, 200, 60), "text": "Opciones", "scale": 1, "hovered": False},
        {"rect": pygame.Rect(SCREEN_WIDTH//2 - 100, 400, 200, 60), "text": "Salir", "scale": 1, "hovered": False},
    ]

    x_bg = 0
    y_bg = 380

    footprints = []
    dust = []

    while run:
        SCREEN.fill((30, 30, 30))
        mouse = pygame.mouse.get_pos()

        # -------- PARTICLES --------
        for p in particles:
            p[0] -= p[2]
            if p[0] < 0:
                p[0] = SCREEN_WIDTH
                p[1] = random.randint(0, SCREEN_HEIGHT)

            pygame.draw.circle(SCREEN, (180, 180, 180), (int(p[0]), int(p[1])), p[2])

        # -------- TRACK --------
        w = BG.get_width()

        SCREEN.blit(BG, (x_bg, y_bg))
        SCREEN.blit(BG, (x_bg + w, y_bg))

        x_bg -= 2
        if x_bg <= -w:
            x_bg = 0

        # -------- DINO --------
        player.step_index = (player.step_index + 1) % 10
        player.image = player.run_img[player.step_index // 5]

        player.rect = player.image.get_rect()
        player.rect.x = player.X_POS
        player.rect.y = player.Y_POS

        player.draw(SCREEN)

        # -------- FOOTPRINTS (limitados) --------
        if player.step_index % 5 == 0 and len(footprints) < 40:
            footprints.append([player.rect.x, player.rect.y + player.rect.height - 10, 255])

        for fp in footprints[:]:
            surf = pygame.Surface((12, 6), pygame.SRCALPHA)
            surf.fill((255, 255, 255, fp[2]))

            SCREEN.blit(surf, (fp[0], fp[1]))

            fp[0] -= 2
            fp[2] -= 5

            if fp[2] <= 0:
                footprints.remove(fp)

        # -------- DUST (limitado) --------
        if random.randint(0, 3) == 0 and len(dust) < 50:
            dust.append([
                player.rect.x + random.randint(0, 20),
                player.rect.y + player.rect.height,
                random.randint(2, 5),
                255
            ])

        for d in dust[:]:
            surf = pygame.Surface((d[2]*2, d[2]*2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (200, 200, 200, d[3]), (d[2], d[2]), d[2])

            SCREEN.blit(surf, (d[0], d[1]))

            d[0] -= 2
            d[1] -= 1
            d[3] -= 10

            if d[3] <= 0:
                dust.remove(d)

        # -------- BUTTONS --------
        for b in buttons:
            r = b["rect"]

            if r.collidepoint(mouse):
                if not b["hovered"]:
                    hover_sound.play()
                    b["hovered"] = True

                b["scale"] = min(b["scale"] + 0.05, 1.1)
            else:
                b["scale"] = max(b["scale"] - 0.05, 1.0)
                b["hovered"] = False

            w = int(r.width * b["scale"])
            h = int(r.height * b["scale"])

            scaled = pygame.Rect(
                r.centerx - w // 2,
                r.centery - h // 2,
                w,
                h
            )

            color = (80, 80, 80) if r.collidepoint(mouse) else (50, 50, 50)

            pygame.draw.rect(SCREEN, color, scaled, border_radius=12)

            txt = font_small.render(b["text"], True, (255, 255, 255))
            SCREEN.blit(txt, txt.get_rect(center=scaled.center))

        # -------- SCORE --------
        if death_count:
            txt = font_small.render(f"Puntos: {points}", True, (255, 255, 255))
            SCREEN.blit(txt, (SCREEN_WIDTH // 2 - 60, 150))

        # -------- EVENTS --------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

            if event.type == pygame.MOUSEBUTTONDOWN:
                if buttons[0]["rect"].collidepoint(mouse):
                    click.play()
                    stop_menu_music()
                    main()

                elif buttons[1]["rect"].collidepoint(mouse):
                    click.play()
                    stop_menu_music()
                    options_menu()
                    play_menu_music()

                elif buttons[2]["rect"].collidepoint(mouse):
                    click.play()
                    pygame.quit()
                    exit()

        pygame.display.update()
        clock.tick(60)

def game_over_screen(death_count):
    global points

    run = True
    clock = pygame.time.Clock()

    reset_img = pygame.image.load(
        os.path.join(BASE_DIR, "Assets", "Other", "Reset.png")
    ).convert_alpha()

    reset_rect = reset_img.get_rect(
        center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80)
    )

    # música game over
    if music_on:
        pygame.mixer.music.load("Assets/Audio/gameover.ogg")
        pygame.mixer.music.play(0, fade_ms=500)
        pygame.mixer.music.set_volume(volume)

    alpha = 0
    fade_speed = 5
    pulse = 0

    hover_sound_played = False
    hover = False

    particles = []

    while run:
        clock.tick(60)

        # =========================
        # BACKGROUND
        # =========================
        pulse += 0.05
        bg_color = (20, 20, 20)
        SCREEN.fill(bg_color)

        # =========================
        # GAME OVER TEXT
        # =========================
        font = pygame.font.Font(None, 80)

        scale = 1 + (0.02 * math.sin(pulse))

        text1 = font.render("GAME", True, (255, 255, 255))
        text2 = font.render("OVER", True, (255, 255, 255))

        text1.set_alpha(alpha)
        text2.set_alpha(alpha)

        text1 = pygame.transform.scale(
            text1,
            (int(text1.get_width() * scale), int(text1.get_height() * scale))
        )
        text2 = pygame.transform.scale(
            text2,
            (int(text2.get_width() * scale), int(text2.get_height() * scale))
        )

        SCREEN.blit(
            text1,
            (SCREEN_WIDTH // 2 - text1.get_width() // 2, 150)
        )
        SCREEN.blit(
            text2,
            (SCREEN_WIDTH // 2 - text2.get_width() // 2, 230)
        )

        # =========================
        # INPUT MOUSE
        # =========================
        mouse_pos = pygame.mouse.get_pos()
        hover = reset_rect.collidepoint(mouse_pos)

        if hover and not hover_sound_played:
            hover_sound.play()
            hover_sound_played = True
        elif not hover:
            hover_sound_played = False

        # click / hover scale simple
        final_scale = 1.08 if hover else 1.0

        scaled_img = pygame.transform.scale(
            reset_img,
            (
                int(reset_img.get_width() * final_scale),
                int(reset_img.get_height() * final_scale)
            )
        )

        scaled_rect = scaled_img.get_rect(center=reset_rect.center)
        SCREEN.blit(scaled_img, scaled_rect)

        # =========================
        # PARTICLES SIMPLE
        # =========================
        if len(particles) < 20:
            particles.append([
                random.randint(0, SCREEN_WIDTH),
                0,
                random.randint(2, 5)
            ])

        for p in particles:
            pygame.draw.circle(SCREEN, (255, 255, 255), (p[0], p[1]), p[2])
            p[1] += 2

            if p[1] > SCREEN_HEIGHT:
                p[1] = 0
                p[0] = random.randint(0, SCREEN_WIDTH)

        # =========================
        # FADE IN
        # =========================
        if alpha < 255:
            alpha += fade_speed

        # =========================
        # EVENTS (CLAVE FIX)
        # =========================
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return "exit"

            if event.type == pygame.MOUSEBUTTONDOWN:
                if reset_rect.collidepoint(event.pos):
                    click_sound.play()

            if event.type == pygame.MOUSEBUTTONUP:
                if reset_rect.collidepoint(event.pos):
                    run = False
                    pygame.mixer.music.fadeout(500)
                    return "menu"

        pygame.display.update()

    # fallback seguro
    return "menu"

def options_menu():
    global music_on, volume

    import json

    clock = pygame.time.Clock()
    run = True

    if music_on:
        pygame.mixer.music.load("Assets/Audio/option.ogg")
        pygame.mixer.music.play(-1, fade_ms=500)

    glitch_time = 0
    anim_time = 0

    sound_scale = 1
    close_scale = 1

    sound_hover_last = False
    close_hover_last = False

    dragging = False

    particles = []
    for _ in range(20):
        particles.append([
            random.randint(0, SCREEN_WIDTH),
            random.randint(0, SCREEN_HEIGHT),
            random.randint(1, 2)
        ])

    sound_rect = pygame.Rect(100, 100, 70, 70)
    close_rect = pygame.Rect(SCREEN_WIDTH - 80, 20, 50, 50)

    volume_rect = pygame.Rect(100, 250, 220, 10)
    slider_rect = pygame.Rect(100 + int(volume * 220), 245, 12, 20)

    font = pygame.font.Font(None, 30)
    title_font = pygame.font.Font(None, 50)

    sound_icon = load_image_safe("Assets/Other/sound_icon.png", (60, 60))

    click_sound = pygame.mixer.Sound("Assets/Audio/click.ogg")
    hover_sound = pygame.mixer.Sound("Assets/Audio/hover.ogg")
    hover_sound.set_volume(0.3)

    while run:
        clock.tick(60)

        glitch_time += 1
        anim_time += 1

        SCREEN.fill((15, 15, 15))
        mouse_pos = pygame.mouse.get_pos()

        # =========================
        # BACKGROUND PARTICLES
        # =========================
        for p in particles:
            p[0] -= p[2]
            if p[0] < 0:
                p[0] = SCREEN_WIDTH
                p[1] = random.randint(0, SCREEN_HEIGHT)

            pygame.draw.circle(SCREEN, (100, 100, 100), (int(p[0]), int(p[1])), p[2])

        # =========================
        # PANEL
        # =========================
        panel = pygame.Rect(60, 60, SCREEN_WIDTH - 120, SCREEN_HEIGHT - 120)
        pygame.draw.rect(SCREEN, (25, 25, 25), panel, border_radius=20)
        pygame.draw.rect(SCREEN, (80, 80, 80), panel, 2, border_radius=20)

        title = title_font.render("OPTIONS", True, (255, 255, 255))
        SCREEN.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 20))

        # =========================
        # SOUND BUTTON
        # =========================
        hover = sound_rect.collidepoint(mouse_pos)

        if hover and not sound_hover_last:
            hover_sound.play()
        sound_hover_last = hover

        target = 1.1 if hover else 1.0
        sound_scale += (target - sound_scale) * 0.2

        if music_on:
            color = (0, 180, 0)
        else:
            color = (180, 0, 0)

        scaled_rect = sound_rect.inflate(
            sound_rect.width * (sound_scale - 1),
            sound_rect.height * (sound_scale - 1)
        )

        pygame.draw.rect(SCREEN, color, scaled_rect, border_radius=12)

        icon = pygame.transform.smoothscale(
            sound_icon,
            (int(scaled_rect.width * 0.7), int(scaled_rect.height * 0.7))
        )
        icon_rect = icon.get_rect(center=scaled_rect.center)
        SCREEN.blit(icon, icon_rect)

        text = font.render("Sound", True, (255, 255, 255))
        SCREEN.blit(text, (190, 115))

        # =========================
        # VOLUME SLIDER
        # =========================
        pygame.draw.rect(SCREEN, (80, 80, 80), volume_rect)

        slider_rect.x = 100 + int(volume * 220)
        pygame.draw.rect(SCREEN, (255, 255, 255), slider_rect)

        vol_text = font.render("Volume", True, (255, 255, 255))
        SCREEN.blit(vol_text, (100, 200))

        percent = font.render(f"{int(volume * 100)}%", True, (200, 200, 200))
        SCREEN.blit(percent, (330, 240))

        # =========================
        # CLOSE BUTTON
        # =========================
        close_hover = close_rect.collidepoint(mouse_pos)

        if close_hover and not close_hover_last:
            hover_sound.play()
        close_hover_last = close_hover

        target = 1.1 if close_hover else 1.0
        close_scale += (target - close_scale) * 0.2

        scaled_close = close_rect.inflate(
            close_rect.width * (close_scale - 1),
            close_rect.height * (close_scale - 1)
        )

        pygame.draw.rect(SCREEN, (150, 0, 0) if close_hover else (90, 0, 0),
                         scaled_close, border_radius=8)

        pygame.draw.line(SCREEN, (255, 255, 255),
                         (scaled_close.left + 10, scaled_close.top + 10),
                         (scaled_close.right - 10, scaled_close.bottom - 10), 3)

        pygame.draw.line(SCREEN, (255, 255, 255),
                         (scaled_close.right - 10, scaled_close.top + 10),
                         (scaled_close.left + 10, scaled_close.bottom - 10), 3)

        # =========================
        # EVENTS
        # =========================
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

            if event.type == pygame.MOUSEBUTTONDOWN:

                if sound_rect.collidepoint(mouse_pos):
                    click_sound.play()
                    music_on = not music_on

                    if music_on:
                        pygame.mixer.music.play(-1, fade_ms=500)
                    else:
                        pygame.mixer.music.fadeout(500)

                    save_settings()

                if close_rect.collidepoint(mouse_pos):
                    click_sound.play()
                    run = False

                if slider_rect.collidepoint(mouse_pos):
                    dragging = True

            if event.type == pygame.MOUSEBUTTONUP:
                dragging = False

            if event.type == pygame.MOUSEMOTION and dragging:
                new_x = max(100, min(mouse_pos[0], 320))
                volume = (new_x - 100) / 220
                pygame.mixer.music.set_volume(volume)

        # =========================
        # GLITCH SAFE
        # =========================
        if glitch_time < 20:
            for _ in range(5):
                y = random.randint(0, SCREEN_HEIGHT - 10)
                h = random.randint(5, 15)

                if y + h <= SCREEN_HEIGHT:
                    slice_rect = pygame.Rect(0, y, SCREEN_WIDTH, h)
                    slice_surf = SCREEN.subsurface(slice_rect).copy()
                    offset = random.choice([-20, 20])
                    SCREEN.blit(slice_surf, (offset, y))

        pygame.display.update()

# ------------------ START ------------------
def start_game():
    try:
        loading_screen()
        menu()
    except Exception as e:
        print("ERROR:", e)
        pygame.quit()

start_game()