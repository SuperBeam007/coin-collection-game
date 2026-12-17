
import math
import random
import pgzrun
import pygame

WIDTH = 500
HEIGHT = 300

WINDOW_WIDTH = 900
WINDOW_HEIGHT = 540

# สีของเกม
WHITE = (255, 255, 255)
CREAM = (255, 248, 233)
YELLOW = (245, 213, 71)
BROWN = (96, 68, 43)
RED = (239, 83, 80)

# โหลดรูปภาพ
dog_image = images.dog
dog_open_image = images.dog_open
dog_closed_image = images.dog_closed

food_image = images.food
bonus_image = images.bonus_food
chocolate_image = images.poison_chocolate
cake_image = images.pison_cake
beer_image = images.pison_beer

background_image = pygame.image.load(
    "images/background.png"
).convert()

# รูปภาพไอเทมทั้งหมด
item_images = {
    "normal": food_image,
    "bonus": bonus_image,
    "chocolate": chocolate_image,
    "cake": cake_image,
    "beer": beer_image
}

# ตัวแปรเกม
score = 0
lives = 5
game_over = False
heart_animation = 0
pending_game_over = False
fullscreen = False
paused = False

# ขนาดตัวละคร
BASE_SCALE = 0.68

dog_width = int(dog_image.get_width() * BASE_SCALE)
dog_height = int(dog_image.get_height() * BASE_SCALE)

# ขนาดไอเทมแต่ละชนิด
item_sizes = {}

for item_type, image in item_images.items():
    item_sizes[item_type] = (
        int(image.get_width() * BASE_SCALE),
        int(image.get_height() * BASE_SCALE)
    )

# ตำแหน่งตัวละคร
player_x = WIDTH // 2
player_y = HEIGHT - dog_height // 2 - 10

# รายการไอเทมที่กำลังตก
items = []

# เวลาสุ่มสร้างไอเทมใหม่
spawn_timer = 0
SPAWN_INTERVAL = 18

# ตัวแปรแอนิเมชัน
animation_time = 0
celebrate_time = 0


# ฟอนต์ข้อความ
def get_font(size, bold=False):
    return pygame.font.SysFont("Comic Sans MS", size, bold=bold)


# ฟอนต์หัวใจ
def get_heart_font(size):
    return pygame.font.SysFont("Segoe UI Symbol", size)


# สีตัวเลขคะแนน
def get_score_color(score):
    if score <= 10:
        return (232, 195, 165)
    elif score <= 24:
        return (245, 213, 71)
    else:
        return (239, 83, 80)


# สร้างไอเทมใหม่
def spawn_item(item_type=None):
    if item_type is None:
        # สุ่มชนิดไอเทม
        chance = random.random()

        if chance < 0.25:
         item_type = "normal"

        elif chance < 0.35:
         item_type = "bonus"

        elif chance < 0.80:
         item_type = "chocolate"

        elif chance < 0.90:
         item_type = "cake"

        else:
         item_type = "beer"

    item_width, item_height = item_sizes[item_type]

    item = {
        "type": item_type,
        "x": random.randint(
            item_width // 2,
            WIDTH - item_width // 2
        ),
        "y": -item_height // 2,
        "speed": random.uniform(2.4, 3.4)
    }

    items.append(item)


# เริ่มเกมใหม่
def restart_game():
    global score, lives, game_over
    global heart_animation, pending_game_over
    global paused, player_x, player_y
    global animation_time, celebrate_time
    global spawn_timer, items

    score = 0
    lives = 5

    game_over = False
    heart_animation = 0
    pending_game_over = False
    paused = False

    player_x = WIDTH // 2
    player_y = HEIGHT - dog_height // 2 - 10

    animation_time = 0
    celebrate_time = 0

    items = []
    spawn_timer = 0

    spawn_item("normal")


# วาดข้อความตรงกลาง
def draw_center_text(surface, text, font, color, x, y):
    text_image = font.render(text, True, color)
    surface.blit(
        text_image,
        (x - text_image.get_width() // 2, y)
    )


# วาดหน้าจอเกม
def draw():
    surface = screen.surface
    screen_width, screen_height = surface.get_size()

    # วาดภาพพื้นหลัง
    background_display = pygame.transform.smoothscale(
        background_image,
        (screen_width, screen_height)
    )
    surface.blit(background_display, (0, 0))

    scale = min(
        screen_width / WIDTH,
        screen_height / HEIGHT
    )

    object_scale = 1.3 if not fullscreen else 1.0

    offset_x = (
        screen_width - int(WIDTH * scale)
    ) // 2

    offset_y = (
        screen_height - int(HEIGHT * scale)
    ) // 2

    # ขนาดรูปหมา
    dog_display_width = max(
        1, int(dog_width * scale * object_scale)
    )

    dog_display_height = max(
        1, int(dog_height * scale * object_scale)
    )

    # แอนิเมชันหมา
    bounce = math.sin(animation_time) * 2

    if celebrate_time > 0:
        bounce += math.sin(celebrate_time * 0.5)

    if celebrate_time > 0:
        if celebrate_time % 18 < 9:
            current_dog_image = dog_open_image
        else:
            current_dog_image = dog_closed_image
    else:
        current_dog_image = dog_image

    dog_display = pygame.transform.smoothscale(
        current_dog_image,
        (dog_display_width, dog_display_height)
    )

    if not game_over:

        # วาดหมา
        dog_screen_x = (
            offset_x
            + int(player_x * scale)
            - dog_display_width // 2
        )

        dog_screen_y = (
            offset_y
            + int(player_y * scale)
            - dog_display_height // 2
            + int(bounce * scale)
        )

        surface.blit(
            dog_display,
            (dog_screen_x, dog_screen_y)
        )

        # วาดไอเทมทุกชิ้น
        for item in items:
            item_type = item["type"]
            current_image = item_images[item_type]

            item_width, item_height = item_sizes[item_type]

            display_width = max(
                1,
                int(item_width * scale * object_scale)
            )

            display_height = max(
                1,
                int(item_height * scale * object_scale)
            )

            item_display = pygame.transform.smoothscale(
                current_image,
                (display_width, display_height)
            )

            item_screen_x = (
                offset_x
                + int(item["x"] * scale)
                - display_width // 2
            )

            item_screen_y = (
                offset_y
                + int(item["y"] * scale)
                - display_height // 2
            )

            surface.blit(
                item_display,
                (item_screen_x, item_screen_y)
            )

        # แสดงคะแนน
        font_size = max(12, int(22 * scale))
        font = get_font(font_size, True)

        score_label = font.render(
            "SCORE:", True, WHITE
        )

        score_number = font.render(
            str(score),
            True,
            get_score_color(score)
        )

        score_x = offset_x + int(10 * scale)
        score_y = offset_y + int(10 * scale)

        number_x = (
            score_x
            + score_label.get_width()
            + int(8 * scale)
        )

        surface.blit(score_label, (score_x, score_y))
        surface.blit(score_number, (number_x, score_y))

        # แสดงหัวใจ
        heart_font = get_heart_font(
            max(12, int(24 * scale))
        )

        hearts = "♥ " * lives

        heart_text = heart_font.render(
            hearts, True, (230, 75, 95)
        )

        heart_x = offset_x + int(350 * scale)
        heart_y = offset_y + int(5 * scale)

        surface.blit(
            heart_text,
            (heart_x, heart_y)
        )

        # แอนิเมชันหัวใจก่อนหาย
        if heart_animation > 0:
            elapsed = 30 - heart_animation

            if (elapsed // 5) % 2 == 0:
                lost_heart = heart_font.render(
                    "♥", True, (230, 75, 95)
                )

                original_height = lost_heart.get_height()

                pulse_scale = (
                    1.0
                    + 0.25 * abs(math.sin(elapsed * 0.45))
                )

                pulse_width = max(
                    1,
                    int(lost_heart.get_width() * pulse_scale)
                )

                pulse_height = max(
                    1,
                    int(lost_heart.get_height() * pulse_scale)
                )

                lost_heart = pygame.transform.smoothscale(
                    lost_heart,
                    (pulse_width, pulse_height)
                )

                lost_heart_x = (
                    heart_x + heart_text.get_width()
                )

                lost_heart_y = (
                    heart_y
                    - (pulse_height - original_height) // 2
                )

                surface.blit(
                    lost_heart,
                    (lost_heart_x, lost_heart_y)
                )

        # หน้าจอหยุดเกม
        if paused:
            pause_font = get_font(
                max(30, int(48 * scale)), True
            )

            hint_font = get_font(
                max(14, int(20 * scale)), True
            )

            space_font = get_font(
                max(14, int(20 * scale)), True
            )

            draw_center_text(
                surface,
                "PAUSED",
                pause_font,
                WHITE,
                screen_width // 2,
                screen_height // 2 - int(70 * scale)
            )

            space_text = space_font.render(
                "SPACE", True, BROWN
            )

            continue_text = hint_font.render(
                "to continue", True, CREAM
            )

            button_padding_x = int(16 * scale)
            button_padding_y = int(9 * scale)
            text_gap = int(12 * scale)

            button_width = (
                space_text.get_width()
                + button_padding_x * 2
            )

            button_height = (
                space_text.get_height()
                + button_padding_y * 2
            )

            total_width = (
                button_width
                + text_gap
                + continue_text.get_width()
            )

            group_x = (
                screen_width // 2 - total_width // 2
            )

            row_center_y = (
                screen_height // 2 + int(45 * scale)
            )

            button_x = group_x
            button_y = row_center_y - button_height // 2

            button_rect = pygame.Rect(
                button_x,
                button_y,
                button_width,
                button_height
            )

            shadow_rect = button_rect.move(
                0, max(2, int(3 * scale))
            )

            pygame.draw.rect(
                surface,
                (130, 100, 45),
                shadow_rect,
                border_radius=max(4, int(7 * scale))
            )

            pygame.draw.rect(
                surface,
                YELLOW,
                button_rect,
                border_radius=max(4, int(7 * scale))
            )

            surface.blit(
                space_text,
                (
                    button_x + button_padding_x,
                    button_y + button_padding_y
                )
            )

            continue_x = (
                button_x + button_width + text_gap
            )

            continue_y = (
                row_center_y
                - continue_text.get_height() // 2
            )

            surface.blit(
                continue_text,
                (continue_x, continue_y)
            )

    else:
        # หน้าจอ GAME OVER
        title_font = get_font(
            max(30, int(50 * scale)), True
        )

        score_font = get_font(
            max(18, int(25 * scale)), True
        )

        title = title_font.render(
            "GAME OVER", True, RED
        )

        score_label = score_font.render(
            "SCORE:", True, WHITE
        )

        score_number = score_font.render(
            str(score), True, get_score_color(score)
        )

        score_gap = int(10 * scale)

        total_score_width = (
            score_label.get_width()
            + score_gap
            + score_number.get_width()
        )

        title_gap = int(18 * scale)

        total_height = (
            title.get_height()
            + title_gap
            + score_label.get_height()
        )

        start_y = (
            screen_height // 2 - total_height // 2
        )

        title_x = (
            screen_width // 2 - title.get_width() // 2
        )

        surface.blit(title, (title_x, start_y))

        score_x = (
            screen_width // 2 - total_score_width // 2
        )

        score_y = (
            start_y + title.get_height() + title_gap
        )

        surface.blit(score_label, (score_x, score_y))

        surface.blit(
            score_number,
            (
                score_x + score_label.get_width() + score_gap,
                score_y
            )
        )

        # ปุ่ม PLAY AGAIN
        button_font = get_font(
            max(16, int(22 * scale)), True
        )

        button_text = button_font.render(
            "PLAY AGAIN", True, WHITE
        )

        button_width = (
            button_text.get_width()
            + int(40 * scale)
        )

        button_height = (
            button_text.get_height()
            + int(20 * scale)
        )

        button_x = (
            screen_width // 2 - button_width // 2
        )

        button_y = (
            score_y
            + score_label.get_height()
            + int(25 * scale)
        )

        button_rect = pygame.Rect(
            button_x,
            button_y,
            button_width,
            button_height
        )

        pygame.draw.rect(
            surface,
            (168, 221, 187),
            button_rect,
            border_radius=max(5, int(10 * scale))
        )

        surface.blit(
            button_text,
            (
                button_x
                + (button_width - button_text.get_width()) // 2,
                button_y
                + (button_height - button_text.get_height()) // 2
            )
        )


# อัปเดตเกม
def update():
    global player_x
    global score, lives, game_over
    global animation_time, celebrate_time
    global heart_animation, pending_game_over
    global spawn_timer

    if game_over or paused:
        return

    # แอนิเมชันหัวใจ
    if heart_animation > 0:
        heart_animation -= 1

        if heart_animation == 0 and pending_game_over:
            pending_game_over = False
            game_over = True
            sounds.gameover.play()
            return

    # เวลาแอนิเมชัน
    animation_time += 0.08

    if celebrate_time > 0:
        celebrate_time -= 1

    # ควบคุมหมาด้วยลูกศร
    if keyboard.left:
        player_x -= 5

    if keyboard.right:
        player_x += 5

    # จำกัดไม่ให้หมาออกนอกจอ
    player_x = max(
        dog_width // 2,
        min(WIDTH - dog_width // 2, player_x)
    )

    # สุ่มสร้างไอเทมใหม่เป็นระยะ
    spawn_timer += 1

    if spawn_timer >= SPAWN_INTERVAL:
        spawn_timer = 0
        spawn_item()

    # กรอบชนของหมา
    player_rect = pygame.Rect(
        player_x - dog_width // 2,
        player_y - dog_height // 2,
        dog_width,
        dog_height
    )

    # อัปเดตไอเทมทุกชิ้น
    for item in items[:]:
        item_type = item["type"]
        item_width, item_height = item_sizes[item_type]

        # ทำให้ไอเทมตกลงมา
        item["y"] += item["speed"]

        item_rect = pygame.Rect(
            item["x"] - item_width // 2,
            item["y"] - item_height // 2,
            item_width,
            item_height
        )

        # ตรวจสอบการชนกับหมา
        if player_rect.colliderect(item_rect):

            if item_type == "normal":
                score += 1
                celebrate_time = 45
                sounds.getcoin.play()

            elif item_type == "bonus":
                score += 3
                celebrate_time = 45
                sounds.getcoin.play()

            elif item_type == "chocolate":
                # ช็อกโกแลตทำให้เสียหัวใจ 1 ดวง
                # ระหว่างแอนิเมชันจะไม่เสียซ้ำ
                if heart_animation == 0 and lives > 0:
                    lives -= 1
                    heart_animation = 30
                    sounds.misscoin.play()

                    if lives <= 0:
                        pending_game_over = True

            elif item_type in ("cake", "beer"):
                # เค้กและเบียร์พิษลดคะแนน 3 คะแนน
                score = max(0, score - 3)
                sounds.misscoin.play()

            items.remove(item)
            continue

        # ถ้าไอเทมตกถึงพื้น
        # ไอเทมทุกชนิดตกพื้นแล้วไม่เสียหัวใจ
        if item["y"] - item_height // 2 > HEIGHT:
            items.remove(item)

    # ถ้าหัวใจหมด ให้รอแอนิเมชันก่อน
    if lives <= 0 and heart_animation == 0:
        pending_game_over = False
        game_over = True
        sounds.gameover.play()


# ควบคุมปุ่ม
def on_key_down(key):
    global fullscreen, player_x, player_y, paused
    global items, spawn_timer

    # Space สำหรับหยุดและเล่นต่อ
    if key == keys.SPACE:
        if not game_over:
            paused = not paused
        return

    # F11 สำหรับเต็มจอ
    if key == keys.F11:
        fullscreen = not fullscreen

        if fullscreen:
            screen.surface = pygame.display.set_mode(
                (0, 0),
                pygame.FULLSCREEN
            )
        else:
            screen.surface = pygame.display.set_mode(
                (WINDOW_WIDTH, WINDOW_HEIGHT)
            )

        player_x = WIDTH // 2
        player_y = HEIGHT - dog_height // 2 - 10

        items = []
        spawn_timer = 0
        spawn_item("normal")


# ตรวจจับการคลิกเมาส์
def on_mouse_down(pos):
    if game_over:
        surface = screen.surface

        screen_width, screen_height = surface.get_size()

        scale = min(
            screen_width / WIDTH,
            screen_height / HEIGHT
        )

        title_font = get_font(
            max(30, int(50 * scale)), True
        )

        score_font = get_font(
            max(18, int(25 * scale)), True
        )

        title = title_font.render(
            "GAME OVER", True, RED
        )

        score_label = score_font.render(
            "SCORE:", True, WHITE
        )

        title_gap = int(18 * scale)

        total_height = (
            title.get_height()
            + title_gap
            + score_label.get_height()
        )

        start_y = (
            screen_height // 2 - total_height // 2
        )

        score_y = (
            start_y + title.get_height() + title_gap
        )

        button_font = get_font(
            max(16, int(22 * scale)), True
        )

        button_text = button_font.render(
            "PLAY AGAIN", True, WHITE
        )

        button_width = (
            button_text.get_width()
            + int(40 * scale)
        )

        button_height = (
            button_text.get_height()
            + int(20 * scale)
        )

        button_x = (
            screen_width // 2 - button_width // 2
        )

        button_y = (
            score_y
            + score_label.get_height()
            + int(25 * scale)
        )

        button_rect = pygame.Rect(
            button_x,
            button_y,
            button_width,
            button_height
        )

        if button_rect.collidepoint(pos):
            restart_game()


# เริ่มเกมด้วยอาหารปกติหนึ่งชิ้น
spawn_item("normal")

pgzrun.go()
