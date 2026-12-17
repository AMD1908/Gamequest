import pygame
from ui import DecoderBox, fade_from_black, fade_to_black

BG_COLOR = (64, 224, 208)

SHI_IDLE = "shi_sit.png"

ADNA_FALL_FRAMES = [
    "adna_d_2.png",
    "adna_r_2.png",
    "adna_u_2.png",
    "adna_l_2.png",
]
ADNA_LAND_FRAME = "adna_r_2.png"

GROUND_Y_OFFSET = 320
SHI_X_OFFSET = 195

FALL_SPEED_PX_PER_S = 900
FRAME_MS = 120


def load_img(path: str) -> pygame.Surface:
    return pygame.image.load(path).convert_alpha()


def blit_midbottom(surface, img, pos):
    r = img.get_rect()
    r.midbottom = pos
    surface.blit(img, r)
    return r


def run_post_bonus(window):
    clock = pygame.time.Clock()
    W, H = window.get_size()

    GROUND_Y = H // 2 + GROUND_Y_OFFSET
    center_x = W // 2

    # Shi правее центра
    shi_img = load_img(SHI_IDLE)
    shi_pos = (center_x + SHI_X_OFFSET, GROUND_Y)

    # Adna падает в центр
    adna_frames = [load_img(p) for p in ADNA_FALL_FRAMES]
    adna_land = load_img(ADNA_LAND_FRAME)
    adna_x = center_x - 45
    adna_y = float(-adna_land.get_height() - 20)

    frame_i = 0
    frame_t = 0
    landed = False

    # Дешифратор
    decoder = DecoderBox(
        font=pygame.font.SysFont(None, 44),
        title="введите числа через пробел",
        include_yo=True,
        margin_bottom=H - 350
    )
    decoder_started = False

    # --- draw_under для fade_from_black (первый кадр сцены) ---
    def draw_under(surf):
        surf.fill(BG_COLOR)
        blit_midbottom(surf, shi_img, shi_pos)
        # в самом первом кадре Адну лучше показать наверху (до падения)
        blit_midbottom(surf, adna_frames[0], (adna_x, int(adna_y)))

    r = fade_from_black(window, duration_ms=500, fps=60, draw_under=draw_under)
    if r == "exit":
        return "exit"

    # убрать жирный dt/хвосты событий после fade
    clock.tick(60)
    pygame.event.clear()
    pygame.event.pump()
    input_lock_until = pygame.time.get_ticks() + 250

    while True:
        dt = clock.tick(60)
        decoder.update(dt)

        # --- events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"

            # дешифратор имеет приоритет
            if decoder.blocks_input():
                decoder.handle_event(event)
                continue

            if event.type == pygame.KEYDOWN:
                if pygame.time.get_ticks() < input_lock_until:
                    continue
                if event.key == pygame.K_ESCAPE:
                    r = fade_to_black(window, duration_ms=500, fps=60)
                    if r == "exit":
                        return "exit"
                    return "hub"

        # --- update падения ---
        if not landed:
            adna_y += FALL_SPEED_PX_PER_S * (dt / 1000.0)

            frame_t += dt
            if frame_t >= FRAME_MS:
                frame_t = 0
                frame_i = (frame_i + 1) % len(adna_frames)

            if adna_y >= GROUND_Y:
                adna_y = float(GROUND_Y)
                landed = True

        # --- старт дешифратора после приземления (1 раз) ---
        if landed and not decoder_started:
            decoder.show("Впишите тайну, что хотите явить.")
            decoder_started = True

        # --- дешифратор закрыт (Enter/Esc внутри бокса) -> затемнение и выход ---
        if decoder_started and (not decoder.is_visible()) and decoder.is_done():
            r = fade_to_black(window, duration_ms=500, fps=60)
            if r == "exit":
                return "exit"
            return "hub"

        # --- draw ---
        window.fill(BG_COLOR)

        blit_midbottom(window, shi_img, shi_pos)

        adna_img = adna_frames[frame_i] if not landed else adna_land
        blit_midbottom(window, adna_img, (adna_x, int(adna_y)))

        decoder.draw(window)
        pygame.display.flip()