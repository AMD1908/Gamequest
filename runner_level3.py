import pygame
import random
from ui import MessageBox

SHIP_IMG = "ship2.png"
PLAYER_IMG = "ship2.png"
OBSTACLE_IMG = "asteroidbw.png"
RUNNER_MUSIC = "Dark-Zone.wav"

INTRO_END_MS = 14_000
OBSTACLES_START_MS = 20_000
DENSE_MS = 49_000
PEAK_MS = 79_000
CALM_MS = 162_000
CUTSCENE_START_MS = 228_000  # 3:48

FADE_TO_WHITE_MS = 500
WHITE_HOLD_MS = 1000
FADE_TO_BLACK_MS = 1000

FPS = 60
PLAY_W_RATIO = 0.45
PLAYER_Y_OFFSET = 0.82
DASH_SPEED_PX_PER_S = 2200
OBSTACLE_SPEED_PX_PER_S_BASE = 1100

# --- звёзды ---
STAR_SPAWN_PER_SEC = 85
STAR_SPEED_MIN = 1200
STAR_SPEED_MAX = 1500
STAR_STREAK_GROW = 1000

# --- звездно-фоновая "цветная фаза" ---
COLOR_RAMP_START_MS = 79_000   # 1:19 старт перелива

BG_SLOWDOWN_MS = 192_000       # 3:12 замедляем перелив
BG_STOP_MS     = 221_000       # 3:41 начинаем уход в чёрный

FADE_IN_MS  = 3500             # вход из чёрного (есть)
FADE_OUT_MS = 3500             # выход в чёрный (после 3:41)

# цвета перелива (замени/добавь если нужно)
BG_COLORS_HEX = ["#1A0000", "#001700", "#00001A"]

# скорость перелива (секунд на полный круг по всем цветам)
BG_CYCLE_SECONDS_FAST = 14.0   # до 3:12
BG_CYCLE_SECONDS_SLOW = 28.0   # после 3:12 (медленнее, подгони)

COLOR_RAMP_END_MS = 135_000

# насколько ускорять звёзды в период (1.0 = как было)
STARS_SPEED_MULT_START = 1.0
STARS_SPEED_MULT_END   = 2.2   # сделай больше/меньше по вкусу

# скорость перелива (секунд на полный круг по всем цветам)
BG_CYCLE_SECONDS = 14.0

def load_img(path: str) -> pygame.Surface:
    return pygame.image.load(path).convert_alpha()


def clamp(v, a, b):
    return a if v < a else b if v > b else v


def ease_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 1 - (1 - t) ** 3

def hex_to_rgb(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def lerp_rgb(a, b, t: float):
    t = clamp(t, 0.0, 1.0)
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )

def smoothstep(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)

def bg_color_at_time(elapsed_ms: int):
    # до эффекта — чёрный
    if elapsed_ms < COLOR_RAMP_START_MS:
        return (0, 0, 0)

    # после конца — чёрный
    if elapsed_ms >= BG_STOP_MS + FADE_OUT_MS:
        return (0, 0, 0)

    colors = [hex_to_rgb(x) for x in BG_COLORS_HEX]
    if len(colors) < 2:
        base = colors[0] if colors else (0, 0, 0)
    else:
        # выбираем скорость цикла: быстрая -> медленная после 3:12
        cycle_seconds = BG_CYCLE_SECONDS_FAST if elapsed_ms < BG_SLOWDOWN_MS else BG_CYCLE_SECONDS_SLOW

        t_sec = (elapsed_ms - COLOR_RAMP_START_MS) / 1000.0
        cycle_pos = (t_sec / cycle_seconds) % 1.0

        seg_len = 1.0 / len(colors)
        seg_i = int(cycle_pos / seg_len)
        seg_t = (cycle_pos - seg_i * seg_len) / seg_len

        c0 = colors[seg_i % len(colors)]
        c1 = colors[(seg_i + 1) % len(colors)]
        base = lerp_rgb(c0, c1, smoothstep(seg_t))

    # fade-in из чёрного в начале
    fade_in_t = smoothstep(clamp((elapsed_ms - COLOR_RAMP_START_MS) / max(1, FADE_IN_MS), 0.0, 1.0))
    col = lerp_rgb((0, 0, 0), base, fade_in_t)

    # fade-out в чёрный начиная с 3:41
    if elapsed_ms >= BG_STOP_MS:
        fade_out_t = smoothstep(clamp((elapsed_ms - BG_STOP_MS) / max(1, FADE_OUT_MS), 0.0, 1.0))
        col = lerp_rgb(col, (0, 0, 0), fade_out_t)

    return col
def stars_speed_mult(elapsed_ms: int):
    # до начала цветной фазы
    if elapsed_ms < COLOR_RAMP_START_MS:
        return 1.0

    # фаза ускорения
    ramp_up_ms = 6000
    if COLOR_RAMP_START_MS <= elapsed_ms < COLOR_RAMP_START_MS + ramp_up_ms:
        t = (elapsed_ms - COLOR_RAMP_START_MS) / ramp_up_ms
        t = smoothstep(clamp(t, 0.0, 1.0))
        return STARS_SPEED_MULT_START + (STARS_SPEED_MULT_END - STARS_SPEED_MULT_START) * t

    # фаза максимальной скорости
    if elapsed_ms < COLOR_RAMP_END_MS:
        return STARS_SPEED_MULT_END

    # плавное замедление после цветной фазы
    ramp_down_ms = 6000  # сколько секунд замедляемся (можно менять)
    if elapsed_ms < COLOR_RAMP_END_MS + ramp_down_ms:
        t = (elapsed_ms - COLOR_RAMP_END_MS) / ramp_down_ms
        t = smoothstep(clamp(t, 0.0, 1.0))
        return STARS_SPEED_MULT_END + (1.0 - STARS_SPEED_MULT_END) * t

    # дальше обычная скорость
    return 1.0

def build_script(seed: int = 7):
    rng = random.Random(seed)
    events = []

    def phase_params(t_ms):
        if t_ms < DENSE_MS:
            return 950, 0.10
        if t_ms < PEAK_MS:
            return 650, 0.18
        if t_ms < CALM_MS:
            return 430, 0.30
        return 800, 0.12

    t = OBSTACLES_START_MS
    last_pattern = None

    while t < CUTSCENE_START_MS:
        interval, double_chance = phase_params(t)

        jitter = rng.randint(-120, 120)
        t_next = max(t + 250, t + interval + jitter)

        if rng.random() < double_chance:
            lanes = rng.sample([0, 1, 2], 2)
            lanes.sort()
            pattern = tuple(lanes)
        else:
            pattern = (rng.choice([0, 1, 2]),)

        if pattern == last_pattern:
            if len(pattern) == 1:
                pattern = (rng.choice([x for x in [0, 1, 2] if x != pattern[0]]),)
            else:
                a, b = pattern
                cand = [x for x in [0, 1, 2] if x != a and x != b]
                if cand:
                    pattern = tuple(sorted((a, rng.choice(cand))))

        last_pattern = pattern
        events.append((t_next, pattern))
        t = t_next

    return events


def run_level3(window):
    clock = pygame.time.Clock()
    W, H = window.get_size()

    ship_img = load_img(SHIP_IMG)
    player_img = load_img(PLAYER_IMG)
    obstacle_img = load_img(OBSTACLE_IMG)

    if RUNNER_MUSIC:
        pygame.mixer.music.stop()
        pygame.mixer.music.load(RUNNER_MUSIC)
        pygame.mixer.music.set_volume(0.1)
        pygame.mixer.music.play(-1)

    play_w = int(W * PLAY_W_RATIO)
    play_left = W // 2 - play_w // 2
    play_right = play_left + play_w

    lane_x = [
        play_left + play_w * (1 / 6),
        play_left + play_w * (3 / 6),
        play_left + play_w * (5 / 6),
    ]

    ground_y = int(H * PLAYER_Y_OFFSET)
    target_lane = 1
    player_x = float(lane_x[target_lane])
    p_rect = player_img.get_rect()
    p_rect.midbottom = (int(player_x), ground_y)

    def player_hitbox():
        r = p_rect.copy()
        return r.inflate(int(-r.w * 0.35), int(-r.h * 0.20))

    def obstacle_core_rect(ob_rect: pygame.Rect) -> pygame.Rect:
        # "сердцевина" препятствия: оставляем ~30% ширины/высоты в центре
        r = ob_rect.copy()
        return r.inflate(int(-r.w * 0.70), int(-r.h * 0.70))  # чем больше %, тем легче

    obstacles = []
    script = build_script(seed=7)
    script_i = 0

    def speed_mul(t_ms):
        if t_ms < DENSE_MS:
            return 1.00
        if t_ms < PEAK_MS:
            return 1.10
        if t_ms < CALM_MS:
            return 1.25
        return 1.05

    def spawn_obstacle(t_ms, lane):
        speed = OBSTACLE_SPEED_PX_PER_S_BASE * speed_mul(t_ms)
        r = obstacle_img.get_rect()
        y = float(-r.h - 10)
        r.midtop = (int(lane_x[lane]), int(y))
        obstacles.append({"lane": lane, "y": y, "rect": r, "speed": speed})

    # --- звёзды: только по бокам ---
    stars = []
    star_spawn_acc = 0.0

    def spawn_star():
        side = random.choice(["L", "R"])
        if side == "L":
            x = random.uniform(0, max(1, play_left - 2))
        else:
            x = random.uniform(min(play_right + 2, W - 1), W - 1)
        y = random.uniform(-80, -10)
        v = random.uniform(STAR_SPEED_MIN, STAR_SPEED_MAX)
        streak = random.uniform(0, 12)
        stars.append({"x": x, "y": y, "v": v, "streak": streak})

    phase = "intro"  # intro, play, dead, cut_fade_white, cut_white_hold, cut_fade_black, results
    level_start = pygame.time.get_ticks()
    cut_start = None

    box = MessageBox(
        font=pygame.font.SysFont(None, 44),
        margin_bottom=110,
        box_w_ratio=0.88,
        box_h=140,
        anim_ms=220
    )
    result_messages = ["Сообщение 1...", "Сообщение 2...", "Сообщение 3..."]
    result_colors = [
        (0, 255, 0),  # зелёный
        (0, 0, 255),  # синий
        (255, 0, 0),  # красный
    ]
    msg_i = 0

    font = pygame.font.SysFont(None, 36)
    big = pygame.font.SysFont(None, 72)
    death_box_text = "Enter - заново | Esc - выход"

    def start_cutscene(now):
        nonlocal phase, cut_start
        phase = "cut_fade_white"
        cut_start = now
        obstacles.clear()
    def update_phase(elapsed_ms, now):
        nonlocal phase
        if phase == "dead":
            return

        if phase == "intro" and elapsed_ms >= INTRO_END_MS:
            phase = "play"

        if phase == "play" and elapsed_ms >= CUTSCENE_START_MS:
            start_cutscene(now)

        if phase == "cut_fade_white":
            if now - cut_start >= FADE_TO_WHITE_MS:
                phase = "cut_white_hold"
        elif phase == "cut_white_hold":
            if now - cut_start >= FADE_TO_WHITE_MS + WHITE_HOLD_MS:
                phase = "cut_fade_black"
        elif phase == "cut_fade_black":
            if now - cut_start >= FADE_TO_WHITE_MS + WHITE_HOLD_MS + FADE_TO_BLACK_MS:
                phase = "results"

    def fade_overlay_alpha(now):
        if phase == "cut_fade_white":
            t = (now - cut_start) / FADE_TO_WHITE_MS
            return "white", int(255 * clamp(t, 0.0, 1.0))
        if phase == "cut_white_hold":
            return "white", 255
        if phase == "cut_fade_black":
            t = (now - cut_start - FADE_TO_WHITE_MS - WHITE_HOLD_MS) / FADE_TO_BLACK_MS
            return "black_over_white", int(255 * clamp(t, 0.0, 1.0))
        return None, 0

    running = True
    while running:
        dt = clock.tick(FPS)
        now = pygame.time.get_ticks()
        elapsed = now - level_start

        update_phase(elapsed, now)
        box.update(dt)

        # events
        for event in pygame.event.get():
            if box.blocks_input():
                box.handle_event(event)
                continue

            if event.type == pygame.QUIT:
                return "exit"

            if event.type == pygame.KEYDOWN:
                if phase == "dead":
                    if event.key == pygame.K_RETURN:
                        if RUNNER_MUSIC:
                            pygame.mixer.music.stop()
                        return run_level3(window)
                    if event.key == pygame.K_ESCAPE:
                        if RUNNER_MUSIC:
                            pygame.mixer.music.stop()
                        return "hub"
                    continue

                if event.key == pygame.K_ESCAPE:
                    if phase in ("results", "play", "intro"):
                        if RUNNER_MUSIC:
                            pygame.mixer.music.stop()
                        return "hub"

                if phase == "play" and elapsed >= INTRO_END_MS:
                    if event.key in (pygame.K_a, pygame.K_LEFT):
                        target_lane = max(0, target_lane - 1)
                    elif event.key in (pygame.K_d, pygame.K_RIGHT):
                        target_lane = min(2, target_lane + 1)

        # --- update stars ---
        if phase != "dead":
            star_spawn_acc += (STAR_SPAWN_PER_SEC * dt) / 1000.0
            while star_spawn_acc >= 1.0:
                spawn_star()
                star_spawn_acc -= 1.0

            mul = stars_speed_mult(elapsed)
            for s in stars:
                s["y"] += (s["v"] * mul) * (dt / 1000.0)
                s["streak"] += (STAR_STREAK_GROW * mul) * (dt / 1000.0)
                s["streak"] = min(s["streak"], 60)

            stars = [s for s in stars if s["y"] < H + 80]

        # player
        if phase == "intro":
            t = ease_out_cubic(clamp(elapsed / INTRO_END_MS, 0.0, 1.0))
            start_y = H + ship_img.get_height() + 30
            cur_y = int(start_y + (ground_y - start_y) * t)

            player_x = float(lane_x[1])
            p_rect = ship_img.get_rect()
            p_rect.midbottom = (int(player_x), cur_y)

        elif phase == "play":
            tx = float(lane_x[target_lane])
            dx = tx - player_x
            step = DASH_SPEED_PX_PER_S * (dt / 1000.0)

            if abs(dx) <= step:
                player_x = tx
            else:
                player_x += step if dx > 0 else -step

            p_rect = player_img.get_rect()
            p_rect.midbottom = (int(player_x), ground_y)

        # obstacles
        if phase == "play" and elapsed >= OBSTACLES_START_MS:
            ph = player_hitbox()

            while script_i < len(script) and elapsed >= script[script_i][0]:
                t_ms, lanes = script[script_i]
                for ln in lanes:
                    spawn_obstacle(elapsed, ln)
                script_i += 1

            for ob in obstacles:
                ob["y"] += ob["speed"] * (dt / 1000.0)
                ob["rect"].midtop = (int(lane_x[ob["lane"]]), int(ob["y"]))

            obstacles = [ob for ob in obstacles if ob["rect"].top < H + 80]

            for ob in obstacles:
                core = obstacle_core_rect(ob["rect"])
                if ph.colliderect(core):
                    phase = "dead"
                    phase_before_death = "play"
                    if RUNNER_MUSIC:
                        pygame.mixer.music.stop()
                    break

        # draw
        window.fill(bg_color_at_time(elapsed))

        # --- звёзды рисуем ПОСЛЕ дорожки, чтобы их точно было видно ---
        for s in stars:
            x = int(s["x"])
            y = int(s["y"])
            streak = int(s["streak"])
            if streak < 10:
                pygame.draw.circle(window, (255, 255, 255), (x, y), 1)
            else:
                pygame.draw.line(window, (255, 255, 255), (x, y - streak), (x, y), 1)

        # obstacles (и в play, и в dead — как "замороженный кадр")
        if phase in ("play", "dead"):
            for ob in obstacles:
                window.blit(obstacle_img, ob["rect"])

        # player/ship
        if phase == "intro":
            window.blit(ship_img, p_rect)
        else:
            window.blit(player_img, p_rect)

        # death overlay
        if phase == "dead":
            overlay = pygame.Surface((W, H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            window.blit(overlay, (0, 0))

            txt = big.render("YOU DIED", True, (230, 230, 230))
            window.blit(txt, (W // 2 - txt.get_width() // 2, H // 2 - 140))

            hint = font.render(death_box_text, True, (200, 200, 200))
            window.blit(hint, (W // 2 - hint.get_width() // 2, H // 2 - 90))

        # cutscene overlay
        mode, a = fade_overlay_alpha(now)
        if mode == "white":
            overlay = pygame.Surface((W, H))
            overlay.fill((255, 255, 255))
            overlay.set_alpha(a)
            window.blit(overlay, (0, 0))
        elif mode == "black_over_white":
            window.fill((255, 255, 255))
            overlay = pygame.Surface((W, H))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(a)
            window.blit(overlay, (0, 0))

        # results
        if phase == "results":
            window.fill((0, 0, 0))
            pygame.mixer.music.stop()

            if (not box.is_visible()) and msg_i < len(result_messages):
                col = result_colors[msg_i] if msg_i < len(result_colors) else (255, 255, 255)
                box.show(result_messages[msg_i], color=col)
                msg_i += 1

            if msg_i >= len(result_messages) and (not box.is_visible()):
                if RUNNER_MUSIC:
                    pygame.mixer.music.stop()
                return "win"

        box.draw(window)
        pygame.display.update()

    return "hub"
