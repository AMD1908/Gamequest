import pygame
import random
from ui import MessageBox, fade_from_black


# -----------------------
# Файлы игрока (твои)
# -----------------------
PLAYER_IDLE = "shi.png"

PLAYER_ATTACK_LEFT = [
    "shi_l_att_1.png",
    "shi_l_att_2.png",
    "shi_l_att_3.png",
    "shi_l_att_4.png",
]

PLAYER_ATTACK_RIGHT = [
    "shi_r_att_1.png",
    "shi_r_att_2.png",
    "shi_r_att_3.png",
    "shi_r_att_4.png",
]

PLAYER_ATTACK_UP = "shi_up_att.png"

# Интро-падение
PLAYER_DOWN = "shi_down.png"
INTRO_MS = 5000
INTRO_LAND_PAUSE_MS = 2000  # пауза после приземления

# Музыка/треки
BONUS_MUSIC = "bonus_mus.mp3"
DEATH_TRACK = "Wabi.mp3"
WIN_TRACK = "Storm Wind.mp3"

# Звуки (SFX)
SFX_HIT_ENEMY = "удар.WAV"   # ✅ теперь играет ТОЛЬКО на последнем враге
SFX_ENEMY_HIT = "взмах.WAV"  # враг убивает Ши

# Анимация смерти Ши
SHI_DEATH_LEFT = ["shi_l_dea_1.png", "shi_l_dea_2.png", "shi_l_dea_3.png"]
SHI_DEATH_RIGHT = ["shi_r_dea_1.png", "shi_r_dea_2.png", "shi_r_dea_3.png"]
SHI_DEATH_FRAME_MS = 220

# -----------------------
# FX: туман спавна/смерти
# -----------------------
FOG_FRAMES = ["spa_fog_1.png", "spa_fog_2.png", "spa_fog_3.png"]
FOG_FRAME_MS = 120

# -----------------------
# Верхний враг
# -----------------------
UP_ATTACK_FRAMES = ["ene_up_2.png", "ene_up_3.png", "ene_up_4.png", "ene_up_3.png", "ene_up_w.png"]
UP_HIT_IMG = "ene_l_d_4.png"
UP_FALL_TOTAL_MS = 600

# -----------------------
# Смерть последнего врага
# -----------------------
LAST_DEATH_TOTAL_MS = 3500  # вся анимация смерти финального врага

LAST_DEATH_LEFT = ["ene_r_hit.png", "ene_r_d_2.png", "ene_r_d_3.png", "ene_r_d_4.png", "ene_r_d_5.png", "ene_r_d_6.png"]
LAST_DEATH_RIGHT = ["ene_l_hit.png", "ene_l_d_2.png", "ene_l_d_3.png", "ene_l_d_4.png", "ene_l_d_5.png", "ene_l_d_6.png"]

UP_LAST_FALL_IMG = "ene_l_d_4.png"
UP_LAST_LAND_SEQ = ["ene_l_d_5.png", "ene_l_d_6.png"]

# -----------------------
# Файлы врагов (твои)
# -----------------------
ENEMY_TYPES = [
    {
        "name": "ene",
        "left_idle": "ene_l_1.png",
        "left_attack": ["ene_l_1.png", "ene_l_2.png", "ene_l_3.png", "ene_l_4.png"],
        "left_hit": "ene_r_hit.png",

        "right_idle": "ene_r_1.png",
        "right_attack": ["ene_r_1.png", "ene_r_2.png", "ene_r_3.png", "ene_r_4.png"],
        "right_hit": "ene_l_hit.png",

        "up_idle": "ene_up_1.png",
        "up_attack": ["ene_up_1.png", "ene_up_2.png"],
        "up_hit": "ene_l_hit.png",
    },
    {
        "name": "ene2",
        "left_idle": "ene2_l_1.png",
        "left_attack": ["ene2_l_1.png", "ene2_l_2.png", "ene2_l_3.png", "ene2_l_4.png"],
        "left_hit": "ene_r_hit.png",

        "right_idle": "ene2_r_1.png",
        "right_attack": ["ene2_r_1.png", "ene2_r_2.png", "ene2_r_3.png", "ene2_r_4.png"],
        "right_hit": "ene_l_hit.png",

        "up_idle": None,
        "up_attack": None,
        "up_hit": None,
    }
]


# -----------------------
# Утилиты
# -----------------------
def load_img(path):
    return pygame.image.load(path).convert_alpha()

def load_imgs(paths):
    return [load_img(p) for p in paths]

def pad_to_4(frames):
    if len(frames) >= 4:
        return frames[:4]
    out = frames[:]
    while len(out) < 4:
        out.append(out[-1])
    return out

def blit_midbottom(surface, img, pos):
    r = img.get_rect()
    r.midbottom = pos
    surface.blit(img, r)
    return r

def blit_center(surface, img, pos):
    r = img.get_rect()
    r.center = pos
    surface.blit(img, r)
    return r

def lerp(a, b, t):
    return a + (b - a) * t

class Anim:
    def __init__(self, frames, frame_ms, loop=False):
        self.frames = frames
        self.frame_ms = frame_ms
        self.loop = loop
        self.t = 0
        self.done = False

    def total_ms(self):
        return self.frame_ms * len(self.frames)

    def update(self, dt):
        if self.done:
            return
        self.t += dt
        total = self.total_ms()
        if self.loop:
            self.t %= total
        else:
            if self.t >= total:
                self.t = total - 1
                self.done = True

    def frame_index(self):
        idx = int(self.t // self.frame_ms)
        return max(0, min(idx, len(self.frames) - 1))

    def frame(self):
        return self.frames[self.frame_index()]


# -----------------------
# Бонус-уровень
# -----------------------
def run_bonus(window):
    window.fill((0, 0, 0))
    pygame.display.flip()
    pygame.event.pump()

    clock = pygame.time.Clock()
    W, H = window.get_size()

    # --- тайминги ---
    ENEMY_WAIT_MS = 650
    ENEMY_ATTACK_FRAME_MS = 90
    HIT_FLASH_MS = 260

    spawn_cooldown_until = 0

    PLAYER_ATTACK_HOLD_MS = 500
    JUMP_TOTAL_MS = 290
    JUMP_HEIGHT = 200

    WIN_SCORE = 85

    # --- позиции ---
    GROUND_Y = H // 2 + 320
    player_anchor = (W // 2, GROUND_Y)

    enemy_anchor_pos = {
        "left":  (W // 2 - 260, GROUND_Y),
        "right": (W // 2 + 260, GROUND_Y),
        "up":    (W // 2,       H // 2 - 40),
    }

    # --- звуки (SFX) ---
    sfx_hit_enemy = pygame.mixer.Sound(SFX_HIT_ENEMY)    # только на последнем
    sfx_enemy_hit = pygame.mixer.Sound(SFX_ENEMY_HIT)
    sfx_hit_enemy.set_volume(0.3)
    sfx_enemy_hit.set_volume(0.3)

    # --- загрузка FX ---
    fog_imgs = load_imgs(FOG_FRAMES)

    # --- загрузка игрока ---
    player_idle = load_img(PLAYER_IDLE)
    player_left = load_imgs(PLAYER_ATTACK_LEFT)
    player_right = load_imgs(PLAYER_ATTACK_RIGHT)
    player_up = load_img(PLAYER_ATTACK_UP)
    player_down = load_img(PLAYER_DOWN)

    shi_death_left = load_imgs(SHI_DEATH_LEFT)
    shi_death_right = load_imgs(SHI_DEATH_RIGHT)

    # -------------------------
    # Fade-in при входе в бонус
    # -------------------------
    def draw_under(surf):
        surf.fill((64, 224, 208))
        px, py = player_anchor
        start_y = -player_down.get_height()
        blit_midbottom(surf, player_down, (px, start_y))

    r = fade_from_black(window, duration_ms=500, fps=60, draw_under=draw_under)
    if r == "exit":
        return "exit"

    clock.tick(60)
    pygame.event.clear()
    pygame.event.pump()

    # старт интро
    phase = "intro"  # intro | play | dead_anim | dead_sound | dead | final_death | win_sound | win
    intro_start = pygame.time.get_ticks()
    post_intro_spawn_at = 0

    # музыка бонуса
    pygame.mixer.music.stop()
    pygame.mixer.music.load(BONUS_MUSIC)
    pygame.mixer.music.set_volume(0.6)
    pygame.mixer.music.play(-1)

    # --- загрузка “верхнего” врага спец кадров ---
    up_attack_imgs = load_imgs(UP_ATTACK_FRAMES)
    up_hit_img = load_img(UP_HIT_IMG)

    up_fall_img = up_attack_imgs[0]     # ene_up_2.png
    up_land_img = up_attack_imgs[-1]    # ene_up_w.png

    # --- загрузка анимаций смерти последнего врага ---
    last_death_left_imgs = load_imgs(LAST_DEATH_LEFT)
    last_death_right_imgs = load_imgs(LAST_DEATH_RIGHT)
    up_last_fall_img = load_img(UP_LAST_FALL_IMG)
    up_last_land_imgs = load_imgs(UP_LAST_LAND_SEQ)

    # --- загрузка врагов ---
    enemy_assets = []
    for et in ENEMY_TYPES:
        assets = {}

        assets["left_idle"] = load_img(et["left_idle"])
        assets["left_attack"] = load_imgs(et["left_attack"])
        assets["left_hit"] = load_img(et["left_hit"])

        assets["right_idle"] = load_img(et["right_idle"])
        assets["right_attack"] = load_imgs(et["right_attack"])
        assets["right_hit"] = load_img(et["right_hit"])

        if et["up_idle"] is not None:
            assets["up_idle"] = load_img(et["up_idle"])
            assets["up_attack"] = load_imgs(et["up_attack"]) if et["up_attack"] else None
            assets["up_hit"] = load_img(et["up_hit"]) if et["up_hit"] else None
        else:
            assets["up_idle"] = None
            assets["up_attack"] = None
            assets["up_hit"] = None

        enemy_assets.append(assets)

    # --- состояние игрока ---
    player_mode = "idle"  # idle | attack | jump
    jump_t = 0

    player_attack_img = None
    player_attack_until = 0
    last_left_idx = -1
    last_right_idx = -1

    # --- freeze pose during final enemy death ---
    freeze_pose = False
    freeze_img = None

    # --- анимация смерти Ши ---
    shi_death_anim = None
    shi_death_last_frame = None

    # FX туман смерти
    death_fog = None  # {"pos":(x,y), "anim":Anim(...)}

    # анимация смерти ПОСЛЕДНЕГО врага
    last_enemy_death = None
    last_enemy_side = None

    # -----------------
    # Enemy spawn with fog
    # -----------------
    def make_spawn_fog():
        return Anim(fog_imgs, FOG_FRAME_MS, loop=False)

    def spawn_enemy_with_fog():
        nonlocal last_enemy_side

        sides = ["left", "right", "up"]
        if last_enemy_side in sides and len(sides) > 1:
            sides.remove(last_enemy_side)

        side = random.choice(sides)
        last_enemy_side = side

        if side == "up":
            type_i = 0
        else:
            type_i = random.randrange(len(enemy_assets))

        fog_anim = make_spawn_fog()

        px, py = player_anchor
        if side == "up":
            pos = (px, enemy_anchor_pos["up"][1])
        else:
            pos = enemy_anchor_pos[side]

        return {
            "side": side,
            "type_i": type_i,
            "state": "spawning",      # spawning | idle | attack | hit
            "born": None,
            "spawn_anim": fog_anim,
            "spawn_pos": pos,

            # attack
            "attack_anim": None,

            # hit
            "hit_until": 0,
            "kill_pos": None,
            "killed_final": False,

            # up fall
            "up_fall_t": 0,
            "up_fall_ms": UP_FALL_TOTAL_MS,
            "fall_y": None,
            "fall_y0": None,
            "fall_y1": None,
        }

    enemy = spawn_enemy_with_fog()

    score = 0
    dead = False

    font = pygame.font.SysFont(None, 36)
    big = pygame.font.SysFont(None, 72)

    box = MessageBox(
        font=pygame.font.SysFont(None, 44),
        margin_bottom=110,
        box_w_ratio=0.88,
        box_h=130,
        anim_ms=220
    )

    win_messages = [
        "Искусство шиноби способно явить сокрытое...",
        "Вы открыли дешифровщик анаграмм!",
    ]
    win_stage = 0  # 0=пока только YOU WIN, 1=показан бокс1, 2=показан бокс2

    # --- помощь по врагу ---
    def enemy_idle_img(e):
        a = enemy_assets[e["type_i"]]
        if e["side"] == "up":
            return a["up_idle"]
        return a[f"{e['side']}_idle"]

    def enemy_hit_img(e):
        if e["side"] == "up":
            return up_hit_img
        a = enemy_assets[e["type_i"]]
        return a.get(f"{e['side']}_hit") or a["left_hit"]

    def enemy_attack_frames(e):
        if e["side"] == "up":
            return None
        a = enemy_assets[e["type_i"]]
        frames = a.get(f"{e['side']}_attack")
        return pad_to_4(frames)

    # --- атаки игрока ---
    def start_player_attack(direction):
        nonlocal player_mode, player_attack_img, player_attack_until, last_left_idx, last_right_idx
        if dead or player_mode != "idle":
            return False

        player_mode = "attack"
        player_attack_until = pygame.time.get_ticks() + PLAYER_ATTACK_HOLD_MS

        if direction == "left":
            choices = list(range(len(player_left)))
            if last_left_idx in choices and len(choices) > 1:
                choices.remove(last_left_idx)
            idx = random.choice(choices)
            last_left_idx = idx
            player_attack_img = player_left[idx]
        else:
            choices = list(range(len(player_right)))
            if last_right_idx in choices and len(choices) > 1:
                choices.remove(last_right_idx)
            idx = random.choice(choices)
            last_right_idx = idx
            player_attack_img = player_right[idx]

        return True

    def start_player_jump():
        nonlocal player_mode, jump_t
        if dead or player_mode != "idle":
            return False
        player_mode = "jump"
        jump_t = 0
        return True

    def get_spawn_delay_ms():
        if score >= 20:
            return 100
        if score >= 10:
            return 500
        return 1000

    # --- смерть Ши ---
    def start_death_sequence(killer_side):
        nonlocal phase, dead, shi_death_anim, shi_death_last_frame
        if dead:
            return
        dead = True

        if killer_side == "left":
            frames = [player_idle] + shi_death_left
        elif killer_side == "right":
            frames = [player_idle] + shi_death_right
        else:
            frames = [player_idle] + (shi_death_left if random.choice([True, False]) else shi_death_right)

        shi_death_last_frame = frames[-1]
        shi_death_anim = Anim(frames, SHI_DEATH_FRAME_MS, loop=False)
        phase = "dead_anim"

    def start_death_sound():
        nonlocal phase
        phase = "dead_sound"
        pygame.mixer.music.stop()
        pygame.mixer.music.load(DEATH_TRACK)
        pygame.mixer.music.set_volume(0.2)
        pygame.mixer.music.play()

    def start_win_sequence():
        nonlocal phase
        phase = "win_sound"
        pygame.mixer.music.stop()
        pygame.mixer.music.load(WIN_TRACK)
        pygame.mixer.music.set_volume(0.2)
        pygame.mixer.music.play()

    def start_death_fog_at(pos):
        nonlocal death_fog
        death_fog = {"pos": pos, "anim": Anim(fog_imgs, FOG_FRAME_MS, loop=False)}

    def _frame_ms_for_total(total_ms, n_frames):
        return max(1, int(total_ms / max(1, n_frames)))

    def start_last_enemy_death(side, pos):
        nonlocal last_enemy_death
        px, py = player_anchor

        if side == "left":
            ms = _frame_ms_for_total(LAST_DEATH_TOTAL_MS, len(last_death_left_imgs))
            last_enemy_death = {"mode": "seq", "anim": Anim(last_death_left_imgs, ms, loop=False), "pos": pos, "behind_player": False}
        elif side == "right":
            ms = _frame_ms_for_total(LAST_DEATH_TOTAL_MS, len(last_death_right_imgs))
            last_enemy_death = {"mode": "seq", "anim": Anim(last_death_right_imgs, ms, loop=False), "pos": pos, "behind_player": False}
        else:
            fall_ms = 1200
            land_ms = 400
            y0 = float(pos[1])
            y1 = float(GROUND_Y)
            last_enemy_death = {
                "mode": "up_fall",
                "x": px,
                "y": float(y0),
                "y0": float(y0),
                "y1": float(y1),
                "t": 0,
                "fall_ms": fall_ms,
                "fall_img": up_last_fall_img,
                "land_anim": Anim(up_last_land_imgs, land_ms, loop=False),
                "behind_player": True
            }

    def last_death_done(ld):
        if ld is None:
            return True
        if ld["mode"] == "seq":
            return ld["anim"].done
        return (ld["t"] >= ld["fall_ms"]) and ld["land_anim"].done

    # --- попадание по врагу ---
    def try_hit(side_key):
        nonlocal enemy, score, spawn_cooldown_until

        if phase != "play":
            return
        if dead or enemy is None:
            return

        if enemy["state"] == "attack":
            return

        if enemy["state"] == "spawning":
            idx = enemy["spawn_anim"].frame_index()
            if idx < 1:
                return

        if enemy["side"] == side_key:
            score += 1

            killed_final = (score >= WIN_SCORE)
            if killed_final:
                sfx_hit_enemy.play()  #  звук удара ТОЛЬКО на последнем враге

            kill_pos = enemy.get("spawn_pos") or enemy_anchor_pos[enemy["side"]]

            enemy["state"] = "hit"
            enemy["hit_until"] = now + HIT_FLASH_MS
            enemy["kill_pos"] = kill_pos
            enemy["killed_final"] = killed_final

            if not killed_final:
                spawn_cooldown_until = now + get_spawn_delay_ms()

    running = True
    while running:
        dt = clock.tick(60)
        box.update(dt)
        now = pygame.time.get_ticks()

        # ---- events ----
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"

            # если открыт бокс — Enter закрывает, и мы переключаем стадии
            if box.blocks_input():
                closed = box.handle_event(event)
                if closed and phase == "win":
                    if win_stage == 1:
                        box.show(win_messages[1])
                        win_stage = 2
                    elif win_stage == 2:
                        pygame.mixer.music.stop()
                        return "post_bonus"
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if phase not in ("dead_sound", "win_sound"):
                        pygame.mixer.music.stop()
                        return "hub"

                # WIN: Enter открывает первый бокс (после YOU WIN)
                if phase == "win":
                    if event.key == pygame.K_RETURN:
                        if win_stage == 0 and (not box.is_visible()):
                            box.show(win_messages[0])
                            win_stage = 1
                    continue

                # DEAD screen
                if phase == "dead":
                    if event.key == pygame.K_RETURN:
                        return run_bonus(window)
                    if event.key == pygame.K_ESCAPE:
                        pygame.mixer.music.stop()
                        return "hub"
                    continue

                if phase in ("intro", "dead_anim", "dead_sound", "final_death", "win_sound"):
                    continue

                if not dead:
                    if event.key in (pygame.K_a, pygame.K_LEFT):
                        if start_player_attack("left"):
                            try_hit("left")

                    elif event.key in (pygame.K_d, pygame.K_RIGHT):
                        if start_player_attack("right"):
                            try_hit("right")

                    elif event.key in (pygame.K_w, pygame.K_UP):
                        if start_player_jump():
                            try_hit("up")

        # ---- PHASE LOGIC ----
        if phase == "intro":
            t = (now - intro_start) / INTRO_MS
            if t >= 1.0:
                phase = "play"
                player_mode = "idle"
                enemy = None
                post_intro_spawn_at = now + INTRO_LAND_PAUSE_MS
                spawn_cooldown_until = post_intro_spawn_at

        if phase == "play" and enemy is None and now >= post_intro_spawn_at:
            enemy = spawn_enemy_with_fog()
            post_intro_spawn_at = 10**9

        if phase == "play" and enemy is None and now >= spawn_cooldown_until:
            enemy = spawn_enemy_with_fog()

        if phase == "dead_anim":
            if shi_death_anim is not None:
                shi_death_anim.update(dt)
                if shi_death_anim.done:
                    start_death_sound()

        if phase == "dead_sound":
            if not pygame.mixer.music.get_busy():
                phase = "dead"

        #  финал: ждём пока доиграет смерть врага -> Shi в стойку -> win_sound
        if phase == "final_death":
            if last_death_done(last_enemy_death):
                freeze_pose = False
                freeze_img = None
                player_mode = "idle"
                player_attack_img = None
                start_win_sequence()

        if phase == "win_sound":
            if not pygame.mixer.music.get_busy():
                phase = "win"

        # ---- update FX ----
        if death_fog is not None:
            death_fog["anim"].update(dt)
            if death_fog["anim"].done:
                death_fog = None

        if last_enemy_death is not None:
            if last_enemy_death["mode"] == "seq":
                if not last_enemy_death["anim"].done:
                    last_enemy_death["anim"].update(dt)
            else:
                last_enemy_death["t"] += dt
                tt = min(1.0, last_enemy_death["t"] / last_enemy_death["fall_ms"])
                last_enemy_death["y"] = lerp(last_enemy_death["y0"], last_enemy_death["y1"], tt)
                if tt >= 1.0:
                    if not last_enemy_death["land_anim"].done:
                        last_enemy_death["land_anim"].update(dt)

        # ---- update player (play only; during final_death freeze) ----
        jump_offset = 0
        if phase == "play" and (not freeze_pose):
            if player_mode == "attack":
                if now >= player_attack_until:
                    player_mode = "idle"
                    player_attack_img = None

            elif player_mode == "jump":
                jump_t += dt
                tt = min(1.0, jump_t / JUMP_TOTAL_MS)
                jump_offset = int(-4 * JUMP_HEIGHT * (tt - 0.5) * (tt - 0.5) + JUMP_HEIGHT)
                if tt >= 1.0:
                    player_mode = "idle"

        # ---- update enemy (play) ----
        if phase == "play" and (not dead) and enemy is not None:
            if enemy["state"] == "spawning":
                enemy["spawn_anim"].update(dt)
                idx = enemy["spawn_anim"].frame_index()

                if idx >= 1 and enemy["born"] is None:
                    enemy["born"] = now

                if enemy["spawn_anim"].done:
                    enemy["state"] = "idle"
                    if enemy["born"] is None:
                        enemy["born"] = now

            elif enemy["state"] == "idle":
                if enemy["born"] is None:
                    enemy["born"] = now

                if now - enemy["born"] >= ENEMY_WAIT_MS:
                    enemy["state"] = "attack"

                    if enemy["side"] == "up":
                        px, py = player_anchor
                        spawn_y = float(enemy.get("spawn_pos", (px, enemy_anchor_pos["up"][1]))[1])
                        enemy["fall_y0"] = spawn_y
                        enemy["fall_y1"] = float(player_anchor[1])
                        enemy["fall_y"] = enemy["fall_y0"]
                        enemy["up_fall_t"] = 0
                        enemy["up_fall_ms"] = UP_FALL_TOTAL_MS
                    else:
                        frames = enemy_attack_frames(enemy)
                        enemy["attack_anim"] = Anim(frames, ENEMY_ATTACK_FRAME_MS, loop=False)

            elif enemy["state"] == "attack":
                if enemy["side"] == "up":
                    enemy["up_fall_t"] += dt
                    tt = min(1.0, enemy["up_fall_t"] / max(1, enemy["up_fall_ms"]))
                    enemy["fall_y"] = lerp(enemy["fall_y0"], enemy["fall_y1"], tt)

                    if tt >= 1.0:
                        sfx_enemy_hit.play()
                        start_death_sequence(enemy["side"])
                else:
                    enemy["attack_anim"].update(dt)
                    if enemy["attack_anim"].done:
                        sfx_enemy_hit.play()
                        start_death_sequence(enemy["side"])

            elif enemy["state"] == "hit":
                if now >= enemy["hit_until"]:
                    kill_pos = enemy.get("kill_pos") or (enemy.get("spawn_pos") or enemy_anchor_pos[enemy["side"]])
                    was_final = enemy.get("killed_final", False)
                    side = enemy["side"]

                    # враг исчез
                    enemy = None

                    # туман после исчезновения
                    start_death_fog_at(kill_pos)

                    if was_final:
                        # ✅ стоп бонус-музыки, freeze Shi, запускаем финальную смерть
                        pygame.mixer.music.stop()

                        freeze_pose = True
                        if player_mode == "attack" and player_attack_img is not None:
                            freeze_img = player_attack_img
                        elif player_mode == "jump":
                            freeze_img = player_up
                        else:
                            freeze_img = player_idle

                        start_last_enemy_death(side, kill_pos)
                        phase = "final_death"

        # ---- draw ----
        window.fill((64, 224, 208))

        px, py = player_anchor

        # финальная смерть (если behind_player)
        if last_enemy_death is not None and last_enemy_death.get("behind_player"):
            if last_enemy_death["mode"] == "up_fall":
                if last_enemy_death["t"] < last_enemy_death["fall_ms"]:
                    blit_midbottom(window, last_enemy_death["fall_img"], (int(last_enemy_death["x"]), int(last_enemy_death["y"])))
                else:
                    img = last_enemy_death["land_anim"].frame()
                    blit_midbottom(window, img, (int(last_enemy_death["x"]), int(last_enemy_death["y1"])))

        def fog_pos_from_midbottom(img: pygame.Surface, midbottom_pos, y_shift=0):
            x, y = midbottom_pos
            return (int(x), int(y - img.get_height() * 0.55) + y_shift)

        def draw_enemy_at(pos, e, overlay_fog_img=None):
            if e["state"] == "spawning":
                idx = e["spawn_anim"].frame_index()
                if idx >= 1:
                    img = enemy_idle_img(e)
                    blit_midbottom(window, img, pos)

            elif e["state"] == "idle":
                img = enemy_idle_img(e)
                blit_midbottom(window, img, pos)

            elif e["state"] == "attack":
                if e["side"] == "up":
                    y = int(e.get("fall_y", e.get("spawn_pos", pos)[1]))
                    img = up_fall_img if y < int(player_anchor[1]) else up_land_img
                    blit_midbottom(window, img, (px, y))
                else:
                    img = e["attack_anim"].frame()
                    blit_midbottom(window, img, pos)

            elif e["state"] == "hit":
                img = enemy_hit_img(e)
                blit_midbottom(window, img, pos)

            if overlay_fog_img is not None:
                base_img = enemy_idle_img(e) if e["state"] in ("spawning", "idle") else (
                    enemy_hit_img(e) if e["state"] == "hit" else (
                        up_fall_img if e["side"] == "up" else e["attack_anim"].frame()
                    )
                )
                fp = fog_pos_from_midbottom(base_img, pos)
                blit_center(window, overlay_fog_img, fp)

        # обычный враг рисуется во всех этих фазах
        if enemy is not None and phase in ("play", "dead_anim", "dead_sound", "dead", "win", "win_sound", "final_death"):
            if enemy["side"] == "up":
                pos = enemy.get("spawn_pos") or (px, enemy_anchor_pos["up"][1])
            else:
                pos = enemy.get("spawn_pos") or enemy_anchor_pos[enemy["side"]]

            if enemy["state"] == "spawning":
                fog_img = enemy["spawn_anim"].frame()
                draw_enemy_at(pos, enemy, overlay_fog_img=fog_img)
            else:
                draw_enemy_at(pos, enemy)

        # игрок
        if phase == "intro":
            start_y = -player_down.get_height()
            end_y = py
            tt = max(0.0, min(1.0, (now - intro_start) / INTRO_MS))
            cur_y = int(start_y + (end_y - start_y) * tt)
            blit_midbottom(window, player_down, (px, cur_y))

        elif phase in ("dead_anim", "dead_sound", "dead"):
            if phase == "dead_anim" and shi_death_anim is not None:
                pimg = shi_death_anim.frame()
            else:
                pimg = shi_death_last_frame if shi_death_last_frame is not None else player_idle
            blit_midbottom(window, pimg, (px, py))

        else:
            if freeze_pose and (freeze_img is not None):
                blit_midbottom(window, freeze_img, (px, py))
            else:
                if player_mode == "idle":
                    pimg = player_idle
                elif player_mode == "attack":
                    pimg = player_attack_img if player_attack_img else player_idle
                elif player_mode == "jump":
                    pimg = player_up
                else:
                    pimg = player_idle
                blit_midbottom(window, pimg, (px, py - jump_offset))

        # финальная смерть (если НЕ behind_player)
        if last_enemy_death is not None and (not last_enemy_death.get("behind_player", False)):
            if last_enemy_death["mode"] == "seq":
                img = last_enemy_death["anim"].frame()
                blit_midbottom(window, img, last_enemy_death["pos"])

        # туман смерти
        if death_fog is not None:
            fog_img = death_fog["anim"].frame()
            fp = (death_fog["pos"][0], int(death_fog["pos"][1] - 120))
            blit_center(window, fog_img, fp)

        if phase == "dead":
            txt = big.render("YOU DIED", True, (230, 230, 230))
            window.blit(txt, (W // 2 - txt.get_width() // 2, H // 2 - 140))

            hint = font.render("Enter - заново | Esc - выход", True, (230, 230, 230))
            window.blit(hint, (W // 2 - hint.get_width() // 2, H // 2 - 90))

        if phase == "win":
            txt = big.render("YOU WIN!", True, (230, 230, 230))
            window.blit(txt, (W // 2 - txt.get_width() // 2, H // 2 - 140))

        box.draw(window)
        pygame.display.update()

    return "hub"