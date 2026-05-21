import pygame
import os
import random
import math
import random
import json

def save_settings():
    data = {
        "sound_on": sound_on,
        "volume": volume
    }
    with open("settings.json", "w") as f:
        json.dump(data, f)

def load_settings():
    global sound_on, volume
    try:
        with open("settings.json", "r") as f:
            data = json.load(f)
            sound_on = data.get("sound_on", True)
            volume = data.get("volume", 0.5)
    except:
        sound_on = True
        volume = 0.5

pygame.init()

pygame.mixer.init()

load_settings()
pygame.mixer.music.set_volume(volume)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

click_sound = pygame.mixer.Sound("Assets\Audio\click.wav")  # tu sonido
click_sound.set_volume(0.5)

hover_sound = pygame.mixer.Sound(
    os.path.join(BASE_DIR, "Assets", "Audio", "hover.wav")
)

hover_sound.set_volume(0.3)  # 🔊 importante que sea bajo

jump_sound = pygame.mixer.Sound("Assets/Audio/jump.wav")
jump_sound.set_volume(0.5)

gameover_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "Assets", "Audio", "GameOver.wav"))

def load_sound_safe(path):
    full_path = os.path.join(BASE_DIR, path)
    try:
        return pygame.mixer.Sound(full_path)
    except:
        print("⚠️ No se pudo cargar sonido:", path)
        return None

LOADING_SOUND = load_sound_safe("Assets/Audio/loading.wav")

TIPS = [
    "Tip: salta sobre los cactus",
    "Tip: agáchate con los pájaros",
    "Tip: calcula bien tus aterrizajes",
    "Tip: disfruta el juego por favor",
    "Tip: usa el doble salto con cuidado"
]

death_sound = pygame.mixer.Sound("Assets/Audio/death.wav")
duck_sound = pygame.mixer.Sound("Assets/Audio/duck.wav")
fall_sound = pygame.mixer.Sound("Assets/Audio/fall.wav")
step_sound = pygame.mixer.Sound("Assets/Audio/step.wav")
land_sound = pygame.mixer.Sound("Assets/Audio/land.wav")

# Volumen (opcional pero recomendado)
death_sound.set_volume(1.0)
duck_sound.set_volume(0.7)
fall_sound.set_volume(0.2)
step_sound.set_volume(0.4)
land_sound.set_volume(0.8)

sound_on = True

MENU_MUSIC_PATH = os.path.join(BASE_DIR, "Assets/Audio/menu_music.wav")

def play_menu_music():
    if sound_on:
        pygame.mixer.music.load(MENU_MUSIC_PATH)
        pygame.mixer.music.play(-1)

def stop_menu_music():
    pygame.mixer.music.stop()

# ------------------ SISTEMA SEGURO ------------------
def load_image_safe(path, size=(50, 50)):
    full_path = os.path.join(BASE_DIR, path)
    try:
        return pygame.image.load(full_path)
    except:
        surface = pygame.Surface(size)
        surface.fill((255, 0, 0))
        return surface

# ------------------ CONSTANTES ------------------
SCREEN_HEIGHT = 600
SCREEN_WIDTH = 1100
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dino Game PRO")

# ------------------ CARGA ------------------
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

# ------------------ PANTALLA DE CARGA ------------------
def loading_screen():
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 50)
    small_font = pygame.font.Font(None, 28)

    start_time = pygame.time.get_ticks()

    # ⏳ DURACIÓN TOTAL
    LOADING_DURATION = 13000  # 13 segundos

    # 🔥 TEXTO ANIMADO
    loading_texts = ["Cargando", "Cargando.", "Cargando..", "Cargando..."]
    text_index = 0
    last_text_change = pygame.time.get_ticks()

    # 🧠 TIPS
    tip_index = 0
    last_tip_change = pygame.time.get_ticks()
    tip_delay = 4000  # 2 segundos

    # ✨ FADE TEXTO
    alpha = 0
    fade_direction = 1

    # 🔵 SPINNER
    angle = 0

    # 🔊 SONIDO
    if LOADING_SOUND:
        LOADING_SOUND.play(-1)

    loading = True
    while loading:
        SCREEN.fill((0, 0, 0))
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2

        # -------- 🔵 SPINNER --------
        for i in range(8):
            offset = angle + i * (math.pi / 4)
            x = center_x + math.cos(offset) * 40
            y = center_y + math.sin(offset) * 40
            pygame.draw.circle(SCREEN, (255, 255, 255), (int(x), int(y)), 5)

        angle += 0.08

        # -------- TEXTO ANIMADO --------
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

        text_surface = font.render(loading_texts[text_index], True, (255, 255, 255))
        text_surface.set_alpha(alpha)
        SCREEN.blit(text_surface, (center_x - 100, center_y + 70))

        # -------- 🧠 TIPS --------
        if current_time - last_tip_change > tip_delay:
            tip_index = (tip_index + 1) % len(TIPS)
            last_tip_change = current_time

        tip_surface = small_font.render(TIPS[tip_index], True, (180, 180, 180))
        SCREEN.blit(tip_surface, (center_x - 200, center_y + 200))

        # -------- 📊 BARRA SINCRONIZADA --------
        elapsed = current_time - start_time
        progress = min(elapsed / LOADING_DURATION, 1.0)

        # curva realista
        fake_progress = progress ** 0.6
        percent = int(fake_progress * 100)

        bar_width = 400
        bar_x = center_x - bar_width // 2
        bar_y = center_y + 130

        pygame.draw.rect(SCREEN, (100, 100, 100), (bar_x, bar_y, bar_width, 20))
        pygame.draw.rect(
            SCREEN,
            (255, 255, 255),
            (bar_x, bar_y, int(bar_width * fake_progress), 20)
        )

        percent_text = small_font.render(f"{percent}%", True, (255, 255, 255))
        SCREEN.blit(percent_text, (center_x - 20, bar_y + 30))

        pygame.display.update()
        clock.tick(60)

        # ⏳ FIN REAL
        if elapsed > LOADING_DURATION:
            loading = False

    # 🔊 DETENER SONIDO
    if LOADING_SOUND:
        LOADING_SOUND.stop()

    # 🎬 TRANSICIÓN FINAL
    transition_zoom()

def transition_zoom():
    snapshot = SCREEN.copy()

    for i in range(30):
        scale = 1 + i * 0.03  # zoom

        new_width = int(SCREEN_WIDTH * scale)
        new_height = int(SCREEN_HEIGHT * scale)

        scaled = pygame.transform.scale(snapshot, (new_width, new_height))

        # centrado
        x = (new_width - SCREEN_WIDTH) // 2
        y = (new_height - SCREEN_HEIGHT) // 2

        SCREEN.blit(scaled, (-x, -y))

        # blur fake (oscurecer un poco)
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(30)
        overlay.fill((0, 0, 0))
        SCREEN.blit(overlay, (0, 0))

        pygame.display.update()
        pygame.time.delay(15)

# ------------------ DINOSAUR (igual que antes) ------------------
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
        self.step_timer = 0
        self.fall_sound_played = False

        self.dust_effect = []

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

            jump_sound.play()  # 🔥 AQUÍ VA

        elif down:
            if self.dino_jump:
                self.jump_vel -= 2.5

                if not self.fall_sound_played:
                    fall_sound.play()
                    self.fall_sound_played = True

            else:
                if not self.dino_duck:  # 👈 ESTA LÍNEA ES CLAVE
                    duck_sound.play()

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

        # 👇 sincronizado con animación
        if self.step_index % 10 == 0:
            step_sound.play(maxtime=200)  # 👈 solo 200 ms

    def duck(self):
        self.image = self.duck_img[self.step_index // 5]
        self.rect.y = self.Y_POS_DUCK
        self.step_index += 1

    def jump(self):
        self.image = self.jump_img
        self.rect.y -= self.jump_vel * 4
        self.jump_vel -= 0.8
        self.was_in_air = True
 
        # 💨 efecto durante salto (ligero, no spam)
        if hasattr(self, "dust_effect") and random.randint(0, 3) == 0:
            self.dust_effect.append([
                self.rect.centerx,
                self.rect.bottom,
                random.randint(-1, 1),   # vx
                random.randint(-2, 0),   # vy (hacia arriba suave)
                random.randint(4, 7),    # size
                20                       # vida
            ])

        if self.rect.y >= self.Y_POS:
            self.rect.y = self.Y_POS
            self.dino_jump = False
            self.jump_vel = self.JUMP_VEL
            self.on_ground = True

            if self.was_in_air:
                land_sound.play()

                for _ in range(8):  # más impacto visual
                    self.dust_effect.append([
                        self.rect.centerx,
                        self.rect.bottom,
                        random.randint(-2, 2),   # dispersión más fuerte
                        random.randint(-3, 0),   # rebote hacia arriba
                        random.randint(5, 9),    # más grande = impacto
                        25                       # dura un poco más
                    ])

            self.was_in_air = False
            self.fall_sound_played = False

    def draw(self, screen):
        screen.blit(self.image, self.rect)

        # 🌑 sombra dinámica (UNA sola, limpia)
        if self.on_ground:
            scale = 1
        else:
            scale = max(0.4, 1 - (self.rect.y / self.Y_POS))

        w = int(40 * scale)
        h = int(10 * scale)

        shadow = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 80), shadow.get_rect())

        screen.blit(shadow, (self.rect.centerx - w // 2, self.Y_POS + 55))

        # 💨 dibujar partículas
        for d in self.dust_effect[:]:
            x, y, vx, vy, size, life = d

            pygame.draw.circle(screen, (220, 220, 220), (int(x), int(y)), int(size))

            d[0] += vx
            d[1] += vy

            d[2] *= 0.95  # se encoge suave
            d[3] += 0.2   # gravedad ligera

            d[5] -= 1

            if d[5] <= 0 or d[2] < 0.5:
                self.dust_effect.remove(d)

# ------------------ RESTO DEL JUEGO (igual) ------------------
class Obstacle:
    def __init__(self, image):
        self.image = image
        self.type = random.randint(0, len(image)-1)
        self.rect = self.image[self.type].get_rect()
        self.rect.x = SCREEN_WIDTH

    def update(self):
        self.rect.x -= game_speed
        if self.rect.x < -self.rect.width:
            obstacles.pop()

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

    def draw(self, screen):
        self.index += 1
        if self.index >= 10:
            self.index = 0
        screen.blit(self.image[self.index // 5], self.rect)

class Cloud:
    def __init__(self):
        self.x = SCREEN_WIDTH + random.randint(500, 1000)
        self.y = random.randint(50, 150)
        self.image = CLOUD

    def update(self):
        self.x -= game_speed
        if self.x < -100:
            self.x = SCREEN_WIDTH + random.randint(1000, 1500)

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

def main():
    global game_speed, x_pos_bg, y_pos_bg, points, obstacles
    run = True
    clock = pygame.time.Clock()
    player = Dinosaur()
    cloud = Cloud()
    game_speed = 20
    x_pos_bg = 0
    y_pos_bg = 380
    points = 0
    font = pygame.font.Font('freesansbold.ttf', 20)
    obstacles = []
    death_count = 0

    def score():
        global points, game_speed
        points += 1
        if points % 100 == 0:
            game_speed += 1

        text = font.render("Points: " + str(points), True, (0, 0, 0))
        textRect = text.get_rect()
        textRect.center = (1000, 40)
        SCREEN.blit(text, textRect)

    def background():
        global x_pos_bg, y_pos_bg
        image_width = BG.get_width()
        SCREEN.blit(BG, (x_pos_bg, y_pos_bg))
        SCREEN.blit(BG, (image_width + x_pos_bg, y_pos_bg))
        if x_pos_bg <= -image_width:
            SCREEN.blit(BG, (image_width + x_pos_bg, y_pos_bg))
            x_pos_bg = 0
        x_pos_bg -= game_speed

    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        SCREEN.fill((255, 255, 255))
        userInput = pygame.key.get_pressed()

        player.draw(SCREEN)
        player.update(userInput)

        if len(obstacles) == 0:
            if random.randint(0, 2) == 0:
                obstacles.append(SmallCactus(SMALL_CACTUS))
            elif random.randint(0, 2) == 1:
                obstacles.append(LargeCactus(LARGE_CACTUS))
            elif random.randint(0, 2) == 2:
                obstacles.append(Bird(BIRD))

        for obstacle in obstacles:
            obstacle.draw(SCREEN)
            obstacle.update()

            if player.rect.colliderect(obstacle.rect):

                death_sound.play()

                # 🔴 ANIMACIÓN DE MUERTE
                for i in range(10):
                    SCREEN.fill((255, 0, 0))
                    pygame.display.update()
                    pygame.time.delay(30)

                    SCREEN.fill((0, 0, 0))
                    pygame.display.update()
                    pygame.time.delay(30)

                death_count += 1
                game_over_screen(death_count)

        background()

        cloud.draw(SCREEN)
        cloud.update()

        score()

        clock.tick(30)
        pygame.display.update()

# ------------------ MAIN ------------------
def menu(death_count=0):
    global points

    clock = pygame.time.Clock()
    run = True

    play_menu_music()  # 🎵 música

    # 🔊 sonido click
    click_sound = pygame.mixer.Sound("Assets/Audio/click.wav")

    # 🦖 Dino
    player = Dinosaur()
    player.step_index = 0

    # 🌫️ Partículas
    particles = []
    for _ in range(25):
        particles.append([
            random.randint(0, SCREEN_WIDTH),
            random.randint(0, SCREEN_HEIGHT),
            random.randint(1, 3)
        ])

    # 🔤 Fuente
    font_small = pygame.font.Font('freesansbold.ttf', 25)

    # 🎮 BOTONES
    buttons = [
        {"rect": pygame.Rect(SCREEN_WIDTH//2 - 100, 200, 200, 60), "text": "Jugar", "scale": 1, "hovered": False},
        {"rect": pygame.Rect(SCREEN_WIDTH//2 - 100, 300, 200, 60), "text": "Opciones", "scale": 1, "hovered": False},
        {"rect": pygame.Rect(SCREEN_WIDTH//2 - 100, 400, 200, 60), "text": "Salir", "scale": 1, "hovered": False},
    ]

    # 🔥 POSICIÓN DEL TRACK
    x_pos_bg = 0
    y_pos_bg = 380

    footprints = []
    dust_particles = []

    while run:
        SCREEN.fill((30, 30, 30))
        mouse_pos = pygame.mouse.get_pos()

        # -------- 🌫️ PARTÍCULAS --------
        for p in particles:
            p[0] -= p[2]
            if p[0] < 0:
                p[0] = SCREEN_WIDTH
                p[1] = random.randint(0, SCREEN_HEIGHT)
            pygame.draw.circle(SCREEN, (180, 180, 180), (p[0], p[1]), p[2])

        # -------- 🛤️ TRACK --------
        image_width = BG.get_width()

        SCREEN.blit(BG, (x_pos_bg, y_pos_bg))
        SCREEN.blit(BG, (x_pos_bg + image_width, y_pos_bg))

        x_pos_bg -= 2

        if x_pos_bg <= -image_width:
            x_pos_bg = 0

        # -------- 🦖 DINO --------
        player.step_index = (player.step_index + 1) % 10
        player.image = player.run_img[player.step_index // 5]

        player.rect = player.image.get_rect()
        player.rect.x = player.X_POS
        player.rect.y = player.Y_POS

        player.draw(SCREEN)

        # -------- 🐾 HUELLAS --------
        if player.step_index % 5 == 0:
            footprints.append({
                "x": player.rect.x,
                "y": player.rect.y + player.rect.height - 10,
                "alpha": 255
            })

        for fp in footprints[:]:
            footprint_surface = pygame.Surface((12, 6), pygame.SRCALPHA)
            footprint_surface.fill((255, 255, 255, fp["alpha"]))

            SCREEN.blit(footprint_surface, (fp["x"], fp["y"]))

            fp["x"] -= 2
            fp["alpha"] -= 5

            if fp["alpha"] <= 0:
                footprints.remove(fp)

        # -------- 🌫️ POLVO --------
        if random.randint(0, 3) == 0:
            dust_particles.append([
                player.rect.x + random.randint(0, 20),
                player.rect.y + player.rect.height,
                random.randint(2, 5),
                255
            ])

        for d in dust_particles[:]:
            dust_surface = pygame.Surface((d[2]*2, d[2]*2), pygame.SRCALPHA)
            pygame.draw.circle(dust_surface, (200, 200, 200, d[3]), (d[2], d[2]), d[2])

            SCREEN.blit(dust_surface, (d[0], d[1]))

            d[0] -= 2
            d[1] -= 1
            d[3] -= 10

            if d[3] <= 0:
                dust_particles.remove(d)

        # -------- 🔘 BOTONES --------
        for btn in buttons:
            rect = btn["rect"]

            if rect.collidepoint(mouse_pos):

                # 🔊 SONIDO HOVER (solo una vez)
                if not btn["hovered"]:
                    hover_sound.play()
                    btn["hovered"] = True

                btn["scale"] = min(btn["scale"] + 0.05, 1.1)

            else:
                btn["scale"] = max(btn["scale"] - 0.05, 1.0)
                btn["hovered"] = False

            scaled_w = int(rect.width * btn["scale"])
            scaled_h = int(rect.height * btn["scale"])

            scaled_rect = pygame.Rect(
                rect.centerx - scaled_w // 2,
                rect.centery - scaled_h // 2,
                scaled_w,
                scaled_h
            )

            color = (80, 80, 80) if rect.collidepoint(mouse_pos) else (50, 50, 50)

            pygame.draw.rect(SCREEN, color, scaled_rect, border_radius=12)

            text_surface = font_small.render(btn["text"], True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=scaled_rect.center)
            SCREEN.blit(text_surface, text_rect)

        # -------- SCORE --------
        if death_count != 0:
            score_text = font_small.render(f"Puntos: {points}", True, (255, 255, 255))
            SCREEN.blit(score_text, (SCREEN_WIDTH // 2 - 60, 150))

        # -------- EVENTOS --------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

            if event.type == pygame.MOUSEBUTTONDOWN:

                if buttons[0]["rect"].collidepoint(mouse_pos):  # JUGAR
                    click_sound.play()  # 🔊
                    stop_menu_music()
                    main()

                if buttons[1]["rect"].collidepoint(mouse_pos):  # OPCIONES
                    click_sound.play()  # 🔊
                    stop_menu_music()
                    options_menu()
                    play_menu_music()

                if buttons[2]["rect"].collidepoint(mouse_pos):  # SALIR
                    click_sound.play()  # 🔊
                    pygame.quit()
                    exit()

        pygame.display.update()
        clock.tick(60)

def game_over_screen(death_count):
    global points

    run = True
    clock = pygame.time.Clock()

    reset_img = pygame.image.load(os.path.join(BASE_DIR, "Assets", "Other", "Reset.png")).convert_alpha()
    reset_rect = reset_img.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))

    gameover_sound.play(fade_ms=500)

    alpha = 0
    y_offset = 60
    fade_speed = 5

    shake_intensity = 10
    shake_duration = 20

    fading_out = False
    fade_out_alpha = 0

    particles = []

    pulse = 0
    glitch_timer = 0

    pressing = False
    press_scale = 1
    bounce_back = False

    hovered = False
    hover_scale = 1

    while run:
        clock.tick(60)

        pulse += 0.05
        scale = 1 + (0.02 * math.sin(pulse))

        offset_x = 0
        offset_y = 0
        if shake_duration > 0:
            offset_x = random.randint(-shake_intensity, shake_intensity)
            offset_y = random.randint(-shake_intensity, shake_intensity)
            shake_duration -= 1

        color_shift = int(10 * math.sin(pulse))
        bg_color = (20 + color_shift, 20, 20)

        SCREEN.fill(bg_color)

        font = pygame.font.Font(None, 80)

        text1 = font.render("GAME", True, (255, 255, 255))
        text2 = font.render("OVER", True, (255, 255, 255))

        text1.set_alpha(alpha)
        text2.set_alpha(alpha)

        if y_offset > 0:
            y_offset -= 1

        y1 = 150 + y_offset + offset_y
        y2 = 230 + y_offset + offset_y

        text1 = pygame.transform.scale(text1, (
            int(text1.get_width() * scale),
            int(text1.get_height() * scale)
        ))
        text2 = pygame.transform.scale(text2, (
            int(text2.get_width() * scale),
            int(text2.get_height() * scale)
        ))

        SCREEN.blit(text1, (SCREEN_WIDTH // 2 - text1.get_width() // 2 + offset_x, y1))
        SCREEN.blit(text2, (SCREEN_WIDTH // 2 - text2.get_width() // 2 + offset_x, y2))

        glitch_timer += 1
        if glitch_timer > 30:
            glitch_timer = 0
            glitch_offset = random.randint(-10, 10)

            glitch_text = font.render("GAME OVER", True, (255, 0, 0))
            glitch_text.set_alpha(100)

            SCREEN.blit(glitch_text, (
                SCREEN_WIDTH // 2 - glitch_text.get_width() // 2 + glitch_offset,
                190
            ))

        # 🖱️ HOVER DETECCIÓN
        mouse_pos = pygame.mouse.get_pos()

        if reset_rect.collidepoint(mouse_pos):
            if not hovered:
                hover_sound.play()
                hovered = True
        else:
            hovered = False

        # 🔲 BOTÓN
        reset_img.set_alpha(alpha)

        final_scale = press_scale * hover_scale

        scaled_img = pygame.transform.scale(
            reset_img,
            (
                int(reset_img.get_width() * final_scale),
                int(reset_img.get_height() * final_scale)
            )
        )

        scaled_rect = scaled_img.get_rect(center=reset_rect.center)

        # ✨ GLOW
        if hovered:
            glow = pygame.Surface(
                (scaled_rect.width + 20, scaled_rect.height + 20),
                pygame.SRCALPHA
            )
            pygame.draw.rect(
                glow,
                (255, 255, 255, 40),
                glow.get_rect(),
                border_radius=15
            )

            SCREEN.blit(glow, (scaled_rect.x - 10, scaled_rect.y - 10))

        SCREEN.blit(scaled_img, scaled_rect)

        # ✨ PARTÍCULAS
        if len(particles) < 20:
            particles.append([
                random.randint(0, SCREEN_WIDTH),
                random.randint(0, SCREEN_HEIGHT),
                random.randint(2, 5)
            ])

        for p in particles:
            pygame.draw.circle(SCREEN, (255, 255, 255), (p[0], p[1]), p[2])
            p[1] += 1

            if p[1] > SCREEN_HEIGHT:
                p[1] = 0
                p[0] = random.randint(0, SCREEN_WIDTH)

        if alpha < 255 and not fading_out:
            alpha += fade_speed

        if fading_out:
            fade_out_alpha += 10

            fade_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            fade_surface.fill((0, 0, 0))
            fade_surface.set_alpha(fade_out_alpha)
            SCREEN.blit(fade_surface, (0, 0))

            if fade_out_alpha >= 255:
                gameover_sound.stop()
                pygame.mixer.music.stop()
                run = False
                menu(death_count)

        # 💥 PRESS
        if pressing:
            press_scale = max(0.9, press_scale - 0.05)

        # 🎈 BOUNCE
        elif bounce_back:
            press_scale += 0.05
            if press_scale >= 1:
                press_scale = 1
                bounce_back = False

        # ✨ HOVER SCALE
        if hovered and not pressing:
            hover_scale = min(1.08, hover_scale + 0.02)
        else:
            hover_scale = max(1, hover_scale - 0.02)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if reset_rect.collidepoint(event.pos):
                    pressing = True
                    click_sound.play()

            if event.type == pygame.MOUSEBUTTONUP:
                if pressing:
                    pressing = False
                    bounce_back = True

                    if reset_rect.collidepoint(event.pos):
                        gameover_sound.fadeout(500)
                        pygame.mixer.music.fadeout(500)
                        fading_out = True

def options_menu():
    global sound_on, volume

    import json

    # =========================
    # 💾 GUARDAR / CARGAR
    # =========================
    def save_settings():
        data = {
            "sound_on": sound_on,
            "volume": volume
        }
        with open("settings.json", "w") as f:
            json.dump(data, f)

    def load_settings():
        global sound_on, volume
        try:
            with open("settings.json", "r") as f:
                data = json.load(f)
                sound_on = data.get("sound_on", True)
                volume = data.get("volume", 0.5)
        except:
            sound_on = True
            volume = 0.5

    load_settings()
    pygame.mixer.music.set_volume(volume)

    clock = pygame.time.Clock()
    run = True
    anim_time = 0
    particles = []
    for _ in range(20):
        particles.append([
            random.randint(0, SCREEN_WIDTH),
            random.randint(0, SCREEN_HEIGHT),
            random.randint(1, 2)
    ])

    # =========================
    # 🔘 BOTONES
    # =========================
    sound_rect = pygame.Rect(100, 100, 70, 70)
    close_rect = pygame.Rect(SCREEN_WIDTH - 80, 20, 50, 50)

    # 🎚️ SLIDER
    volume_rect = pygame.Rect(100, 250, 220, 10)
    slider_rect = pygame.Rect(100 + int(volume * 220), 245, 12, 20)

    dragging = False

    # =========================
    # 🔤 FUENTES
    # =========================
    font = pygame.font.Font('freesansbold.ttf', 30)
    title_font = pygame.font.Font('freesansbold.ttf', 50)

    # =========================
    # 🖼️ ASSETS
    # =========================
    sound_icon = load_image_safe("Assets/Other/sound_icon.png", (60, 60))
    click_sound = pygame.mixer.Sound("Assets/Audio/click.wav")

    # 🎬 animación
    click_anim = 0

    while run:
        anim_time += 1
        SCREEN.fill((15, 15, 15))
        mouse_pos = pygame.mouse.get_pos()

        scale = min(1, anim_time / 20)

        panel_width = int((SCREEN_WIDTH - 120) * scale)
        panel_height = int((SCREEN_HEIGHT - 120) * scale)

        panel_rect = pygame.Rect(
            SCREEN_WIDTH//2 - panel_width//2,
            SCREEN_HEIGHT//2 - panel_height//2,
            panel_width,
            panel_height
        )

        pygame.draw.rect(SCREEN, (25, 25, 25), panel_rect, border_radius=20)
        pygame.draw.rect(SCREEN, (80, 80, 80), panel_rect, 2, border_radius=20)

        for p in particles:
            p[0] -= p[2]
            if p[0] < 0:
                p[0] = SCREEN_WIDTH
                p[1] = random.randint(0, SCREEN_HEIGHT)

            pygame.draw.circle(SCREEN, (100, 100, 100), (p[0], p[1]), p[2])
        for y in range(SCREEN_HEIGHT):
            color = 15 + int(20 * (y / SCREEN_HEIGHT))
            pygame.draw.line(SCREEN, (color, color, color), (0, y), (SCREEN_WIDTH, y))
        mouse_pos = pygame.mouse.get_pos()

        # =========================
        # 🏷️ TÍTULO
        # =========================
        title = title_font.render("OPTIONS", True, (255, 255, 255))

        glow = title_font.render("OPTIONS", True, (100, 100, 255))
        SCREEN.blit(glow, (SCREEN_WIDTH // 2 - 130 + 2, 22))

        SCREEN.blit(title, (SCREEN_WIDTH // 2 - 130, 20))

        # =========================
        # 🔊 BOTÓN SONIDO
        # =========================
        hovered = sound_rect.collidepoint(mouse_pos)

        if sound_on:
            base_color = (0, 200, 0) if hovered else (0, 150, 0)
        else:
            base_color = (200, 0, 0) if hovered else (150, 0, 0)

        # animación rebote
        scale_offset = -6 if click_anim > 0 else 0
        if click_anim > 0:
            click_anim -= 1

        draw_rect = sound_rect.inflate(scale_offset, scale_offset)

        # glow
        if hovered:
            glow_rect = draw_rect.inflate(12, 12)
            pygame.draw.rect(SCREEN, (255, 255, 255), glow_rect, border_radius=12, width=2)
            fill_rect = pygame.Rect(
                volume_rect.x,
                volume_rect.y,
                int(volume * 220),
                volume_rect.height
            )
            pygame.draw.rect(SCREEN, (150, 150, 255), fill_rect, border_radius=5)

        pygame.draw.rect(SCREEN, base_color, draw_rect, border_radius=12)

        # icono
        icon_size = int(draw_rect.width * 0.7)
        scaled_icon = pygame.transform.smoothscale(sound_icon, (icon_size, icon_size))
        icon_rect = scaled_icon.get_rect(center=draw_rect.center)
        SCREEN.blit(scaled_icon, icon_rect)

        text = font.render("Sound", True, (255, 255, 255))
        SCREEN.blit(text, (190, 115))

        # =========================
        # 🎚️ SLIDER VOLUMEN
        # =========================
        pygame.draw.rect(SCREEN, (80, 80, 80), volume_rect, border_radius=5)

        slider_rect.x = 100 + int(volume * 220)

        pygame.draw.rect(SCREEN, (255, 255, 255), slider_rect, border_radius=5)

        vol_text = font.render("Volume", True, (255, 255, 255))
        SCREEN.blit(vol_text, (100, 200))

        percent_text = font.render(f"{int(volume * 100)}%", True, (200, 200, 200))
        SCREEN.blit(percent_text, (330, 240))

        # =========================
        # ❌ BOTÓN SALIR
        # =========================
        close_hover = close_rect.collidepoint(mouse_pos)
        close_color = (150, 0, 0) if close_hover else (90, 0, 0)

        if close_hover:
            glow_rect = close_rect.inflate(10, 10)
            pygame.draw.rect(SCREEN, (255, 255, 255), glow_rect, border_radius=10, width=2)

        pygame.draw.rect(SCREEN, close_color, close_rect, border_radius=8)

        pygame.draw.line(SCREEN, (255,255,255), 
        (close_rect.left+10, close_rect.top+10),
        (close_rect.right-10, close_rect.bottom-10), 3)

        pygame.draw.line(SCREEN, (255,255,255), 
            (close_rect.right-10, close_rect.top+10),
            (close_rect.left+10, close_rect.bottom-10), 3)

        # =========================
        # 🎮 EVENTOS
        # =========================
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if sound_rect.collidepoint(mouse_pos):
                    sound_on = not sound_on
                    click_anim = 8
                    click_sound.play()

                    if sound_on:
                        play_menu_music()
                        pygame.mixer.music.set_volume(volume)
                    else:
                        pygame.mixer.music.stop()

                    save_settings()

                if slider_rect.collidepoint(mouse_pos):
                    dragging = True

                if close_rect.collidepoint(mouse_pos):
                    click_sound.play()
                    save_settings()
                    return

            if event.type == pygame.MOUSEBUTTONUP:
                dragging = False

            if event.type == pygame.MOUSEMOTION and dragging:
                new_x = max(100, min(mouse_pos[0], 320))
                volume = (new_x - 100) / 220
                pygame.mixer.music.set_volume(volume)

        if anim_time < 30:
            fade_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            fade_surface.set_alpha(255 - anim_time * 8)
            fade_surface.fill((0, 0, 0))
            SCREEN.blit(fade_surface, (0, 0))
        
        pygame.display.update()
        clock.tick(60)

# ------------------ START ------------------
try:
    loading_screen()  # 🔥 NUEVO
    menu()
except Exception as e:
    print("ERROR:", e)
    input()