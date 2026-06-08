import pgzrun


WIDTH = 1280
HEIGHT = 640
TILE_SIZE = 64

PLAYER_START_X = 64
PLAYER_START_Y = 404
COUNT_SPRITE = 0
SPRITE = 0

MENU = "menu"
GAME = "game"
GAME_OVER = "game_over"
PLAY_AGAIN = "play_again"


class Button(Actor):
    def __init__(self, image, x, y):
        super().__init__(image, (x, y))


class Block(Actor):
    def __init__(self, image, x, y, can_collide=True):
        super().__init__(image, (x, y))
        self.can_collide = can_collide


class Enemy(Actor):
    def __init__(self, image, x, y, speed, radius, x_move, y_move):
        super().__init__(image, (x, y))

        self.right_radius = x + radius
        self.left_radius = x - radius
        self.down_radius = y + radius
        self.up_radius = y - radius

        self.speed = speed

        self.x_move = x_move
        self.y_move = y_move

    def move(self):
        if self.x_move:
            self.x += self.speed
            if self.x >= self.right_radius or self.x <= self.left_radius:
                self.speed *= -1
        if self.y_move:
            self.y += self.speed
            if self.y >= self.down_radius or self.y <= self.up_radius:
                self.speed *= -1

    def sprite_animations(self, image_a, image_b, image_a_alt, image_b_alt):

        global COUNT_SPRITE
        global SPRITE

        if self.speed < 0:
            self.image = image_a if SPRITE == 0 else image_b
        else:
            self.image = image_a_alt if SPRITE == 0 else image_b_alt

class Character(Actor):
    def __init__(self, image, x, y):
        super().__init__(image, (x, y))
        self.speed = 5
        self.is_jumping = False
        self.vy = 0
        self.gravity = 0.6
        self.jump_force = -18

    def reset(self):
        self.x = PLAYER_START_X
        self.y = PLAYER_START_Y
        self.vy = 0
        self.is_jumping = False

    def move(self):
        previous_x = self.x
        previous_y = self.y

        self.move_horizontal()
        self.handle_horizontal_collision(previous_x)

        self.jump()
        self.apply_gravity()
        self.handle_vertical_collision(previous_y)
        self.sprite_animations()

    def move_horizontal(self):
        if (keyboard.left or keyboard.a) and self.left > 0:
            self.x -= self.speed

        if (keyboard.right or keyboard.d) and self.right < WIDTH + TILE_SIZE:
            self.x += self.speed

    def handle_horizontal_collision(self, previous_x):
        if collides_with_map(self):
            self.x = previous_x

    def jump(self):
        if self.is_jumping:
            return

        if keyboard.up or keyboard.w or keyboard.space:
            self.vy = self.jump_force
            self.is_jumping = True

            if sound_effect:
                sounds.jump.play()

    def apply_gravity(self):
        self.vy += self.gravity
        self.y += self.vy

    def handle_vertical_collision(self, previous_y):
        if not collides_with_map(self):
            return

        self.y = previous_y

        if self.vy >= 0:
            self.is_jumping = False

        self.vy = 0


    def sprite_animations(self):

        global COUNT_SPRITE
        global SPRITE

        COUNT_SPRITE += 1
        if COUNT_SPRITE > 20:
            COUNT_SPRITE = 0
            SPRITE = 0 if SPRITE == 1 else 1

        if self.is_jumping:
            if (keyboard.left or keyboard.a):
                self.image = "char_jump_left"
            else:
                self.image = "char_jump_right"

        elif (keyboard.left or keyboard.a):
            self.image = "char_left_a" if SPRITE == 0 else "char_left_b"

        elif (keyboard.right or keyboard.d):
            self.image = "char_right_a" if SPRITE == 0 else "char_right_b"

        else:
            self.image = "char_idle_a" if SPRITE == 0 else "char_idle_b"


def collides_with_map(actor):
    for row in tiles:
        for block in row:
            if block and block.can_collide and actor.colliderect(block):
                return True

    return False


def load_game_scene():
    global tiles

    current_map = maps[current_level]
    tiles = []

    for row_index, row in enumerate(current_map):
        tile_row = []

        for column_index, tile in enumerate(row):
            if tile == 0:
                tile_row.append(0)
                continue

            x = column_index * TILE_SIZE + TILE_SIZE // 2
            y = row_index * TILE_SIZE + TILE_SIZE // 2
            tile_row.append(Block(str(tile), x, y))

        tiles.append(tile_row)


def create_enemies():
    return [
        Enemy("1", 1000, 404, 3, 100, True, False),
        Enemy("1", 288, 404, 3, 100, False, True),
        Enemy("1", 672, 404, 3, 100, False, True)
    ]


def reset_game():
    global current_level
    global enemies

    current_level = 0
    character.reset()
    enemies = create_enemies()
    load_game_scene()


def next_level():
    global current_level
    global scene

    current_level += 1

    if current_level >= len(maps):
        scene = PLAY_AGAIN
        current_level = 0
        return

    character.reset()
    load_game_scene()


def on_key_down(key):
    global scene

    if key == keys.ESCAPE:
        scene = MENU


def on_mouse_down(pos, button):
    global scene
    global music_effect
    global sound_effect

    if scene == MENU:
        handle_menu_click(pos)

    elif scene in (GAME_OVER, PLAY_AGAIN):
        handle_secondary_menu_click(pos)


def handle_menu_click(pos):
    global scene
    global music_effect
    global sound_effect

    play_button = buttons[0]
    music_button = buttons[1]
    sfx_button = buttons[2]
    leave_button = buttons[3]

    if play_button.collidepoint(pos):
        play_click_sound()
        reset_game()
        scene = GAME

    elif music_button.collidepoint(pos):
        play_click_sound()
        music_effect = not music_effect
        music_button.image = "music_on" if music_effect else "music_off"

    elif sfx_button.collidepoint(pos):
        play_click_sound()
        sound_effect = not sound_effect
        sfx_button.image = "sfx_on" if sound_effect else "sfx_off"

    elif leave_button.collidepoint(pos):
        exit()


def handle_secondary_menu_click(pos):
    global scene

    play_again_button = secondary_buttons[0]
    main_menu_button = secondary_buttons[1]

    if play_again_button.collidepoint(pos):
        play_click_sound()
        reset_game()
        scene = GAME

    elif main_menu_button.collidepoint(pos):
        play_click_sound()
        scene = MENU


def play_click_sound():
    if sound_effect:
        sounds.click.play()


def draw_main_menu():
    start_screen.draw()
    logo.draw()

    for button in buttons:
        button.draw()


def draw_play_again():
    play_again_screen.draw()

    for button in secondary_buttons:
        button.draw()


def draw_game_over():
    game_over_screen.draw()

    for button in secondary_buttons:
        button.draw()


def draw_game():

    screen.clear()
    screen.fill("cyan")

    for row in tiles:
        for block in row:
            if block:
                block.draw()

    if current_level == 0:
        for enemy in enemies:
            enemy.draw()
    elif current_level == 1:
        for enemy in enemies:
            enemies.remove(enemy)

    character.draw()


def update_enemies():
    global scene

    for enemy in enemies:
        enemy.move()

        if character.colliderect(enemy):
            scene = GAME_OVER

        if character.top > HEIGHT:
            scene = GAME_OVER


def check_next_level():
    if character.right > WIDTH:
        next_level()


def update_music():
    global music_started

    if music_effect:
        if not music_started:
            music.play("game_music")
            music_started = True
        else:
            music.unpause()
    else:
        music.pause()


def draw():
    if scene == MENU:
        draw_main_menu()

    elif scene == GAME:
        draw_game()

    elif scene == GAME_OVER:
        draw_game_over()

    elif scene == PLAY_AGAIN:
        draw_play_again()


def update():
    update_music()

    if scene != GAME:
        return

    character.move()
    update_enemies()
    check_next_level()
    if current_level == 0 and scene == GAME:
        enemies[0].sprite_animations("bee_a_left", "bee_b_left", "bee_a_right", "bee_b_right")
        enemies[1].sprite_animations("fly_a", "fly_b", "fly_a", "fly_b")
        enemies[2].sprite_animations("fly_a", "fly_b", "fly_a", "fly_b")


maps = [
    [
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [1, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1],  # noqa
        [2, 2, 2, 0, 0, 0, 2, 2, 2, 0, 0, 0, 2, 2, 2, 2, 2, 2, 2, 2],  # noqa
        [2, 2, 2, 0, 0, 0, 3, 3, 3, 0, 0, 0, 3, 3, 3, 3, 3, 3, 3, 3],  # noqa
    ],
    [
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # noqa
        [1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1],  # noqa
        [2, 2, 2, 2, 2, 0, 0, 0, 2, 2, 2, 2, 2, 0, 0, 0, 2, 2, 2, 2],  # noqa
        [3, 3, 3, 3, 3, 0, 0, 0, 3, 3, 3, 3, 3, 0, 0, 0, 3, 3, 3, 3],  # noqa
    ],
]

current_level = 0
scene = MENU

music_effect = True
sound_effect = True
music_started = False

tiles = []

logo = Button("logo_game", 640, 128)
start_screen = Button("start_screen", 640, 320)

buttons = [
    Button("play", 448, 320),
    Button("music_on", 568, 320),
    Button("sfx_on", 688, 320),
    Button("leave", 808, 320),
]

game_over_screen = Button("game_over_screen", 640, 320)
play_again_screen = Button("play_again_screen", 640, 320)

secondary_buttons = [
    Button("play_again", 448, 320),
    Button("main_menu", 808, 320),
]

character = Character("1", PLAYER_START_X, PLAYER_START_Y)
enemies = create_enemies()

load_game_scene()

pgzrun.go()