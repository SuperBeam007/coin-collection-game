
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

# รูปน้องหมาสำหรับหน้า How to Play (แยกจากรูปหมาในเกม)
dog_howto_image = pygame.image.load("images/dog_howto.png").convert_alpha()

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
screen_state = "menu"  # menu, how_to_play, playing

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
    global spawn_timer, items, screen_state

    score = 0
    lives = 5

    game_over = False
    heart_animation = 0
    pending_game_over = False
    paused = False
    screen_state = "playing"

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


# สร้างปุ่มสำหรับหน้าเมนู
def get_menu_button_rect(text, center_x, center_y, scale):
    font = get_font(max(14, int(16 * scale)), True)
    text_image = font.render(text, True, WHITE)

    button_width = max(
        int(155 * scale),
        text_image.get_width() + int(42 * scale)
    )
    button_height = max(
        int(30 * scale),
        text_image.get_height() + int(6 * scale)
    )

    return pygame.Rect(
        int(center_x - button_width / 2),
        int(center_y - button_height / 2),
        button_width,
        button_height
    )


def draw_menu_button(surface, text, center_x, center_y, scale, color):
    button_rect = get_menu_button_rect(
        text, center_x, center_y, scale
    )
    font = get_font(max(14, int(16 * scale)), True)
    text_image = font.render(text, True, WHITE)

    shadow_rect = button_rect.move(0, max(3, int(4 * scale)))
    pygame.draw.rect(
        surface, (45, 55, 65), shadow_rect,
        border_radius=max(8, int(12 * scale))
    )
    pygame.draw.rect(
        surface, color, button_rect,
        border_radius=max(8, int(12 * scale))
    )
    pygame.draw.rect(
        surface, WHITE, button_rect, max(1, int(2 * scale)),
        border_radius=max(8, int(12 * scale))
    )

    surface.blit(
        text_image,
        (
            button_rect.centerx - text_image.get_width() // 2,
            button_rect.centery - text_image.get_height() // 2
        )
    )
    return button_rect


def draw_readable_text(surface, text, font, color, center_x, top_y,
                       outline_color=(35, 45, 55), outline_width=2):
    text_image = font.render(text, True, color)
    x = center_x - text_image.get_width() // 2
    y = top_y
    # ใช้เงาทึบด้านหลังเพื่อให้ตัวอักษรอ่านง่ายบนภาพ
    shadow = font.render(text, True, outline_color)
    surface.blit(shadow, (x + max(2, outline_width), y + max(2, outline_width)))
    surface.blit(text_image, (x, y))


def draw_start_menu(surface, screen_width, screen_height, scale):
    # แผงโปร่งเข้มช่วยแยกข้อความออกจากภาพพื้นหลัง
    panel = pygame.Surface((int(screen_width * 0.92),
                            int(screen_height * 0.88)), pygame.SRCALPHA)
    pygame.draw.rect(panel, (25, 40, 48, 105), panel.get_rect(),
                     border_radius=max(15, int(22 * scale)))
    surface.blit(panel, (int(screen_width * 0.04), int(screen_height * 0.06)))

    draw_readable_text(
        surface, "PUPPY FOOD CATCHER",
        get_font(max(25, int(38 * scale)), True),
        WHITE, screen_width // 2, int(screen_height * 0.13),
        outline_width=max(2, int(2 * scale))
    )
    draw_readable_text(
        surface, "Catch food and avoid poison!",
        get_font(max(14, int(18 * scale)), True),
        WHITE, screen_width // 2, int(screen_height * 0.30),
        outline_width=max(2, int(1.5 * scale))
    )

    # ใช้ scale (ไม่ใช่ smoothscale) เพื่อให้ภาพพิกเซลคมชัด
    dog_size = max(1, int(66 * scale))
    menu_dog = pygame.transform.scale(
        dog_howto_image, (dog_size, dog_size)
    )
    surface.blit(
        menu_dog,
        (screen_width // 2 - dog_size // 2,
         int(screen_height * 0.39))
    )

    draw_menu_button(
        surface, "HOW TO PLAY", screen_width // 2,
        int(screen_height * 0.73), scale, (225, 164, 82)
    )
    draw_menu_button(
        surface, "START GAME", screen_width // 2,
        int(screen_height * 0.87), scale, (70, 170, 120)
    )


def draw_how_to_play(surface, screen_width, screen_height, scale):
    # แผงพื้นหลังเข้ม ช่วยให้ข้อความอ่านชัดโดยไม่กลืนกับวอลเปเปอร์
    panel_rect = pygame.Rect(
        int(screen_width * 0.06), int(screen_height * 0.035),
        int(screen_width * 0.88), int(screen_height * 0.93)
    )
    panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
    pygame.draw.rect(
        panel, (25, 39, 49, 215), panel.get_rect(),
        border_radius=max(14, int(20 * scale))
    )
    surface.blit(panel, panel_rect.topleft)

    # หัวข้อหลักใหญ่ที่สุด ส่วนชื่ออาหารและคำอธิบายใช้ขนาดกลาง
    draw_readable_text(
        surface, "HOW TO PLAY",
        get_font(max(24, int(29 * scale)), True),
        WHITE, int(screen_width * 0.47), int(screen_height * 0.065),
        outline_width=max(2, int(2 * scale))
    )

    # ใช้รูปน้องหมาที่ผู้ใช้ส่งมา และขยายแบบ nearest-neighbor
    dog_size = max(32, int(42 * scale))
    howto_dog = pygame.transform.scale(
        dog_howto_image, (dog_size, dog_size)
    )
    surface.blit(
        howto_dog,
        (int(screen_width * 0.82) - dog_size // 2,
         int(screen_height * 0.055))
    )

    instructions = [
        (food_image, "NORMAL FOOD", "+1 POINT", (115, 245, 165)),
        (bonus_image, "BONUS FOOD", "+3 POINTS", (115, 245, 165)),
        (chocolate_image, "POISON CHOCOLATE", "-1 HEART", (255, 125, 135)),
        (cake_image, "POISON CAKE", "-3 POINTS", (255, 125, 135)),
        (beer_image, "POISON BEER", "-3 POINTS", (255, 125, 135))
    ]

    row_positions = [0.215, 0.305, 0.395, 0.485, 0.575]
    icon_size = max(20, int(24 * scale))
    label_font = get_font(max(11, int(12 * scale)), True)
    result_font = get_font(max(11, int(13 * scale)), True)
    label_x = int(screen_width * 0.235)
    result_x = int(screen_width * 0.735)

    for (item_image, label, result, result_color), row_position in zip(
        instructions, row_positions
    ):
        center_y = int(screen_height * row_position)
        icon = pygame.transform.scale(item_image, (icon_size, icon_size))
        surface.blit(
            icon,
            (int(screen_width * 0.15), center_y - icon_size // 2)
        )

        label_image = label_font.render(label, True, WHITE)
        result_image = result_font.render(result, True, result_color)

        # เงาเข้มบาง ๆ ช่วยให้ตัวอักษรขาวเด่นชัด
        surface.blit(
            label_font.render(label, True, (10, 18, 25)),
            (label_x + 2, center_y - label_image.get_height() // 2 + 2)
        )
        surface.blit(
            label_image,
            (label_x, center_y - label_image.get_height() // 2)
        )
        surface.blit(
            result_font.render(result, True, (10, 18, 25)),
            (result_x + 2, center_y - result_image.get_height() // 2 + 2)
        )
        surface.blit(
            result_image,
            (result_x, center_y - result_image.get_height() // 2)
        )

    # แยกวิธีควบคุมออกจากรายการอาหาร และเว้นพื้นที่ก่อนถึงปุ่ม
    draw_readable_text(
        surface, "MOVE: LEFT / RIGHT ARROW KEYS",
        get_font(max(11, int(13 * scale)), True),
        WHITE, screen_width // 2, int(screen_height * 0.635),
        outline_width=max(1, int(scale))
    )
    draw_readable_text(
        surface, "SPACE: PAUSE / RESUME     F11: FULLSCREEN",
        get_font(max(10, int(12 * scale)), True),
        WHITE, screen_width // 2, int(screen_height * 0.695),
        outline_width=max(1, int(scale))
    )
    text_font = get_font(max(11, int(13 * scale)), True)
    heart_font = get_heart_font(max(11, int(13 * scale)))
    label = "START WITH 5 HEARTS  "
    hearts = "♥ ♥ ♥ ♥ ♥"
    label_width = text_font.size(label)[0]
    hearts_width = heart_font.size(hearts)[0]
    left = screen_width // 2 - (label_width + hearts_width) // 2
    top = int(screen_height * 0.755)
    pink = (255, 135, 155)

    draw_readable_text(
        surface, label, text_font, pink,
        left + label_width // 2, top,
        outline_width=max(1, int(scale))
    )
    draw_readable_text(
        surface, hearts, heart_font, pink,
        left + label_width + hearts_width // 2, top,
        outline_width=max(1, int(scale))
    )
    draw_readable_text(
        surface, "Missed items do not cost hearts. Score cannot go below 0.",
        get_font(max(9, int(10 * scale)), True),
        WHITE, screen_width // 2, int(screen_height * 0.805),
        outline_width=1
    )

    # ปุ่มอยู่ในกรอบ มีช่องว่างระหว่างกันและไม่ชิดขอบล่าง
    draw_menu_button(
        surface, "BACK", int(screen_width * 0.34),
        int(screen_height * 0.90), scale, (225, 164, 82)
    )
    draw_menu_button(
        surface, "START GAME", int(screen_width * 0.66),
        int(screen_height * 0.90), scale, (70, 170, 120)
    )


# วาดหน้าจอเกม
def draw():
    surface = screen.surface
    screen_width, screen_height = surface.get_size()

    # คำนวณขนาดและตำแหน่งของเกมให้พอดีกับหน้าจอ
    scale = min(
        screen_width / WIDTH,
        screen_height / HEIGHT
    )

    object_scale = 1.0

    offset_x = int((screen_width - WIDTH * scale) // 2)
    offset_y = int((screen_height - HEIGHT * scale) // 2)

    # วาดภาพพื้นหลัง
    background_display = pygame.transform.smoothscale(
        background_image,
        (screen_width, screen_height)
    )

    # เพิ่มความสว่างของวอลเปเปอร์
    background_display.fill(
        (20, 20, 20),
        special_flags=pygame.BLEND_RGB_ADD
    )

    surface.blit(background_display, (0, 0))

    # แสดงหน้าเมนูหรือหน้าวิธีเล่นก่อนเริ่มเกม
    if screen_state == "menu":
        draw_start_menu(surface, screen_width, screen_height, scale)
        return

    if screen_state == "how_to_play":
        draw_how_to_play(surface, screen_width, screen_height, scale)
        return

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

    if screen_state != "playing" or game_over or paused:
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

    # Space สำหรับหยุดและเล่นต่อ เฉพาะตอนเล่นเกม
    if key == keys.SPACE:
        if screen_state == "playing" and not game_over:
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
    global screen_state

    surface = screen.surface
    screen_width, screen_height = surface.get_size()

    scale = min(
        screen_width / WIDTH,
        screen_height / HEIGHT
    )

    # หน้าแรก: เลือกวิธีเล่นหรือเริ่มเกม
    if screen_state == "menu":
        how_to_rect = get_menu_button_rect(
            "HOW TO PLAY", screen_width // 2,
            int(screen_height * 0.73), scale
        )
        start_rect = get_menu_button_rect(
            "START GAME", screen_width // 2,
            int(screen_height * 0.87), scale
        )

        if how_to_rect.collidepoint(pos):
            screen_state = "how_to_play"
        elif start_rect.collidepoint(pos):
            restart_game()
        return

    # หน้าวิธีเล่น: กลับหน้าแรกหรือเริ่มเกม
    if screen_state == "how_to_play":
        back_rect = get_menu_button_rect(
            "BACK", int(screen_width * 0.34),
            int(screen_height * 0.90), scale
        )
        start_rect = get_menu_button_rect(
            "START GAME", int(screen_width * 0.66),
            int(screen_height * 0.90), scale
        )

        if back_rect.collidepoint(pos):
            screen_state = "menu"
        elif start_rect.collidepoint(pos):
            restart_game()
        return

    # หน้า GAME OVER: ปุ่ม PLAY AGAIN
    if game_over:
        title_font = get_font(max(30, int(50 * scale)), True)
        score_font = get_font(max(18, int(25 * scale)), True)

        title = title_font.render("GAME OVER", True, RED)
        score_label = score_font.render("SCORE:", True, WHITE)
        title_gap = int(18 * scale)

        total_height = (
            title.get_height()
            + title_gap
            + score_label.get_height()
        )
        start_y = screen_height // 2 - total_height // 2
        score_y = start_y + title.get_height() + title_gap

        button_font = get_font(max(16, int(22 * scale)), True)
        button_text = button_font.render("PLAY AGAIN", True, WHITE)

        button_width = button_text.get_width() + int(40 * scale)
        button_height = button_text.get_height() + int(20 * scale)
        button_x = screen_width // 2 - button_width // 2
        button_y = (
            score_y
            + score_label.get_height()
            + int(25 * scale)
        )

        button_rect = pygame.Rect(
            button_x, button_y, button_width, button_height
        )

        if button_rect.collidepoint(pos):
            restart_game()


# เริ่มต้นที่หน้าเมนู ยังไม่สร้างไอเทมจนกว่าจะกด START GAME
pgzrun.go()
