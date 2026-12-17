import pygame

def fade_to_black(window, duration_ms=500, fps=60):
    """Затемнение (к чёрному) за duration_ms. Рисует поверх текущего кадра."""
    clock = pygame.time.Clock()
    W, H = window.get_size()
    overlay = pygame.Surface((W, H))
    overlay.fill((0, 0, 0))

    t = 0
    while t < duration_ms:
        dt = clock.tick(fps)
        t += dt

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "exit"

        a = int(255 * min(1.0, t / duration_ms))
        overlay.set_alpha(a)
        window.blit(overlay, (0, 0))
        pygame.display.flip()

    return None


def fade_from_black(window, duration_ms=500, fps=60, draw_under=None):
    """
    Выход из затемнения (из чёрного) за duration_ms.
    draw_under(window) — функция, которая рисует стартовый кадр уровня/хаба (БЕЗ flip/update).
    """
    clock = pygame.time.Clock()
    W, H = window.get_size()
    overlay = pygame.Surface((W, H))
    overlay.fill((0, 0, 0))

    # ✅ ВАЖНО: сразу показать "чёрный кадр", чтобы не было вспышки
    if draw_under is not None:
        draw_under(window)
    overlay.set_alpha(255)
    window.blit(overlay, (0, 0))
    pygame.display.flip()

    t = 0
    while t < duration_ms:
        dt = clock.tick(fps)
        t += dt

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "exit"

        if draw_under is not None:
            draw_under(window)

        a = int(255 * (1.0 - min(1.0, t / duration_ms)))
        overlay.set_alpha(a)
        window.blit(overlay, (0, 0))
        pygame.display.flip()

    return None

def _wrap_lines(text, font, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.size(test)[0] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

class MessageBox:
    """
    Анимированный бокс:
    - show(text): появление
    - handle_event(event): закрытие ТОЛЬКО по Enter (когда fully shown)
    - update(dt): обновление анимации
    - draw(window): рисование
    """
    def __init__(self,
                 font=None,
                 margin_bottom=90,
                 padding=18,
                 box_w_ratio=0.85,
                 box_h=120,
                 border=3,
                 anim_ms=220):
        self.font = font or pygame.font.SysFont(None, 40)
        self.margin_bottom = margin_bottom
        self.padding = padding
        self.box_w_ratio = box_w_ratio
        self.box_h = box_h
        self.border = border
        self.anim_ms = anim_ms

        self.state = "hidden"   # hidden | showing | shown | hiding
        self.text = ""
        self._t = 0
        self._lines = []
        self._cached_rect = None
        self.text_color = (255, 255, 255)

    def show(self, text, color=None):
        self.text = text
        self.text_color = (255, 255, 255) if color is None else color
        self.state = "showing"
        self._t = 0
        self._lines = []
        self._cached_rect = None

    def hide(self):
        if self.state in ("shown", "showing"):
            self.state = "hiding"
            self._t = 0

    def is_visible(self):
        return self.state != "hidden"

    def blocks_input(self):
        return self.state != "hidden"

    def is_fully_shown(self):
        return self.state == "shown"

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            self.hide()
            return True
        return False

    def update(self, dt):
        if self.state == "hidden":
            return

        self._t += dt
        if self._t >= self.anim_ms:
            self._t = self.anim_ms
            if self.state == "showing":
                self.state = "shown"
            elif self.state == "hiding":
                self.state = "hidden"

    def _progress(self):
        if self.state == "shown":
            return 1.0
        if self.state == "showing":
            return min(1.0, self._t / self.anim_ms)
        if self.state == "hiding":
            return 1.0 - min(1.0, self._t / self.anim_ms)
        return 0.0

    def draw(self, window):
        if self.state == "hidden":
            return None

        W, H = window.get_size()
        box_w = int(W * self.box_w_ratio)
        box_h = int(self.box_h)

        x = (W - box_w) // 2
        y = H - self.margin_bottom - box_h
        rect = pygame.Rect(x, y, box_w, box_h)

        if not self._lines or self._cached_rect != rect.size:
            max_text_w = box_w - 2 * self.padding
            self._lines = _wrap_lines(self.text, self.font, max_text_w)
            self._cached_rect = rect.size

        p = self._progress()
        lift = int((1.0 - p) * 12)
        scale = 0.96 + 0.04 * p
        alpha = int(255 * p)

        surf_w = int(box_w * scale)
        surf_h = int(box_h * scale)
        surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

        pygame.draw.rect(surf, (0, 0, 0, alpha), (0, 0, surf_w, surf_h))
        pygame.draw.rect(surf, (255, 255, 255, alpha), (0, 0, surf_w, surf_h), self.border)

        yy = self.padding
        for line in self._lines:
            txt = self.font.render(line, True, self.text_color)
            txt.set_alpha(alpha)
            surf.blit(txt, (self.padding, yy))
            yy += txt.get_height() + 6

        dst = surf.get_rect()
        dst.centerx = rect.centerx
        dst.centery = rect.centery - lift

        window.blit(surf, dst)
        return rect


class ConfirmBox:
    """
    Диалог Да/Нет с анимацией.
    Управление:
      - Left/Right или Up/Down: сменить выбор
      - Enter: подтвердить выбор
      - Esc: сразу "Нет"
    """
    def __init__(self,
                 font=None,
                 margin_bottom=90,
                 padding=18,
                 box_w_ratio=0.85,
                 box_h=150,
                 border=3,
                 anim_ms=220):
        self.font = font or pygame.font.SysFont(None, 40)
        self.margin_bottom = margin_bottom
        self.padding = padding
        self.box_w_ratio = box_w_ratio
        self.box_h = box_h
        self.border = border
        self.anim_ms = anim_ms

        self.state = "hidden"   # hidden | showing | shown | hiding
        self.text = ""
        self._t = 0

        self._lines = []
        self._cached_size = None

        self.selected = 0  # 0 = Да, 1 = Нет
        self._done = False
        self._result = None  # True/False

    def show(self, text, default_yes=True):
        self.text = text
        self.state = "showing"
        self._t = 0
        self._lines = []
        self._cached_size = None

        self.selected = 0 if default_yes else 1
        self._done = False
        self._result = None

    def hide(self):
        if self.state in ("shown", "showing"):
            self.state = "hiding"
            self._t = 0

    def is_visible(self):
        return self.state != "hidden"

    def blocks_input(self):
        return self.state != "hidden"

    def is_done(self):
        return self._done

    def get_result(self):
        return self._result

    def _progress(self):
        if self.state == "shown":
            return 1.0
        if self.state == "showing":
            return min(1.0, self._t / self.anim_ms)
        if self.state == "hiding":
            return 1.0 - min(1.0, self._t / self.anim_ms)
        return 0.0

    def handle_event(self, event):
        if self.state in ("hidden", "hiding"):
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._result = False
                self._done = True
                self.hide()
                return True

            if event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_UP, pygame.K_w):
                self.selected = 0
                return True

            if event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_DOWN, pygame.K_s):
                self.selected = 1
                return True

            if event.key == pygame.K_RETURN:
                self._result = (self.selected == 0)
                self._done = True
                self.hide()
                return True

        return False

    def update(self, dt):
        if self.state == "hidden":
            return

        self._t += dt
        if self._t >= self.anim_ms:
            self._t = self.anim_ms
            if self.state == "showing":
                self.state = "shown"
            elif self.state == "hiding":
                self.state = "hidden"

    def draw(self, window):
        if self.state == "hidden":
            return None

        W, H = window.get_size()
        box_w = int(W * self.box_w_ratio)
        box_h = int(self.box_h)

        x = (W - box_w) // 2
        y = H - self.margin_bottom - box_h
        rect = pygame.Rect(x, y, box_w, box_h)

        if not self._lines or self._cached_size != rect.size:
            max_text_w = box_w - 2 * self.padding
            self._lines = _wrap_lines(self.text, self.font, max_text_w)
            self._cached_size = rect.size

        p = self._progress()

        lift = int((1.0 - p) * 12)
        scale = 0.96 + 0.04 * p
        alpha = int(255 * p)

        surf_w = int(box_w * scale)
        surf_h = int(box_h * scale)
        surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

        pygame.draw.rect(surf, (0, 0, 0, alpha), (0, 0, surf_w, surf_h))
        pygame.draw.rect(surf, (255, 255, 255, alpha), (0, 0, surf_w, surf_h), self.border)

        yy = self.padding
        for line in self._lines:
            txt = self.font.render(line, True, (255, 255, 255))
            txt.set_alpha(alpha)
            surf.blit(txt, (self.padding, yy))
            yy += txt.get_height() + 6

        btn_font = pygame.font.SysFont(None, max(28, self.font.get_height()))
        btn_w = int((surf_w - 2 * self.padding - 20) / 2)
        btn_h = 40
        btn_y = surf_h - self.padding - btn_h

        yes_rect = pygame.Rect(self.padding, btn_y, btn_w, btn_h)
        no_rect  = pygame.Rect(self.padding + btn_w + 20, btn_y, btn_w, btn_h)

        def draw_button(r, label, selected):
            if selected:
                pygame.draw.rect(surf, (255, 255, 255, alpha), r, 2)
            else:
                pygame.draw.rect(surf, (180, 180, 180, alpha), r, 1)

            t = btn_font.render(label, True, (255, 255, 255))
            t.set_alpha(alpha)
            surf.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))

        draw_button(yes_rect, "ДА", self.selected == 0)
        draw_button(no_rect, "НЕТ", self.selected == 1)

        dst = surf.get_rect()
        dst.centerx = rect.centerx
        dst.centery = rect.centery - lift
        window.blit(surf, dst)
        return rect


class AlphaNumBox:
    """
    Ввод числа -> показывает букву русского алфавита по номеру.
    Буква обновляется сразу при вводе (без Enter).
    Backspace — стереть, Esc — выйти.

    1..33 при include_yo=True, иначе 1..32
    """
    def __init__(self,
                 font=None,
                 margin_bottom=90,
                 padding=18,
                 box_w_ratio=0.85,
                 box_h=180,
                 border=3,
                 anim_ms=220,
                 title="введите число",
                 include_yo=True):
        self.font = font or pygame.font.SysFont(None, 44)
        self.margin_bottom = margin_bottom
        self.padding = padding
        self.box_w_ratio = box_w_ratio
        self.box_h = box_h
        self.border = border
        self.anim_ms = anim_ms

        self.title = title
        self.include_yo = include_yo

        self.alphabet_33 = list("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")
        self.alphabet_32 = list("АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")

        self.state = "hidden"  # hidden | showing | shown | hiding
        self._t = 0

        self.input_str = ""
        self._done = False

    def show(self, title=None, preset=""):
        if title is not None:
            self.title = title
        self.state = "showing"
        self._t = 0
        self._done = False
        self.input_str = str(preset) if preset is not None else ""

    def hide(self):
        if self.state in ("shown", "showing"):
            self.state = "hiding"
            self._t = 0

    def is_visible(self):
        return self.state != "hidden"

    def blocks_input(self):
        return self.state != "hidden"

    def is_done(self):
        return self._done

    def _progress(self):
        if self.state == "shown":
            return 1.0
        if self.state == "showing":
            return min(1.0, self._t / self.anim_ms)
        if self.state == "hiding":
            return 1.0 - min(1.0, self._t / self.anim_ms)
        return 0.0

    def _alphabet(self):
        return self.alphabet_33 if self.include_yo else self.alphabet_32

    def _max_n(self):
        return len(self._alphabet())

    def _parse(self):
        if not self.input_str:
            return None
        try:
            return int(self.input_str)
        except ValueError:
            return None

    def _compute_letter_live(self):
        n = self._parse()
        if n is None:
            return None
        if 1 <= n <= self._max_n():
            return self._alphabet()[n - 1]
        return None

    def handle_event(self, event):
        if self.state in ("hidden", "hiding"):
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._done = True
                self.hide()
                return True

            if event.key == pygame.K_BACKSPACE:
                self.input_str = self.input_str[:-1]
                return True

            # цифры (и верхний ряд, и numpad)
            if event.unicode and event.unicode.isdigit():
                ch = event.unicode
                if ch == "0" and self.input_str == "":
                    return True
                if len(self.input_str) < 3:
                    self.input_str += ch
                return True

            if pygame.K_KP0 <= event.key <= pygame.K_KP9:
                ch = str(event.key - pygame.K_KP0)
                if ch == "0" and self.input_str == "":
                    return True
                if len(self.input_str) < 3:
                    self.input_str += ch
                return True

        return False

    def update(self, dt):
        if self.state == "hidden":
            return

        self._t += dt
        if self._t >= self.anim_ms:
            self._t = self.anim_ms
            if self.state == "showing":
                self.state = "shown"
            elif self.state == "hiding":
                self.state = "hidden"

    def draw(self, window):
        if self.state == "hidden":
            return None

        W, H = window.get_size()
        box_w = int(W * self.box_w_ratio)
        box_h = int(self.box_h)

        x = (W - box_w) // 2
        y = H - self.margin_bottom - box_h
        rect = pygame.Rect(x, y, box_w, box_h)

        p = self._progress()
        lift = int((1.0 - p) * 12)
        scale = 0.96 + 0.04 * p
        alpha = int(255 * p)

        surf_w = int(box_w * scale)
        surf_h = int(box_h * scale)
        surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

        pygame.draw.rect(surf, (0, 0, 0, alpha), (0, 0, surf_w, surf_h))
        pygame.draw.rect(surf, (255, 255, 255, alpha), (0, 0, surf_w, surf_h), self.border)

        # заголовок
        title = self.font.render(self.title, True, (255, 255, 255))
        title.set_alpha(alpha)
        surf.blit(title, (self.padding, self.padding))

        # ввод
        field_font = pygame.font.SysFont(None, max(52, self.font.get_height() + 10))
        val = self.input_str if self.input_str else "_"
        field = field_font.render(val, True, (255, 255, 255))
        field.set_alpha(alpha)

        # буква (живая)
        live = self._compute_letter_live()
        show_letter = live if live is not None else "-"
        letter_font = pygame.font.SysFont(None, 90)
        letter_surf = letter_font.render(show_letter, True, (255, 255, 255))
        letter_surf.set_alpha(alpha)

        yy = self.padding + title.get_height() + 14
        surf.blit(field, (self.padding, yy))

        lx = surf_w - self.padding - letter_surf.get_width()
        ly = yy - 10
        surf.blit(letter_surf, (lx, ly))

        # подсказки: только Backspace и Esc
        hint_font = pygame.font.SysFont(None, 28)
        hint = f"1..{self._max_n()}  Backspace - стереть  Esc - выход"
        hint_s = hint_font.render(hint, True, (200, 200, 200))
        hint_s.set_alpha(alpha)
        surf.blit(hint_s, (self.padding, surf_h - self.padding - hint_s.get_height()))

        dst = surf.get_rect()
        dst.centerx = rect.centerx
        dst.centery = rect.centery - lift
        window.blit(surf, dst)
        return rect
class DecoderBox:
    """
    Управление:
      - цифры и пробел: ввод
      - Backspace: стереть символ
      - Enter или Esc: выйти (закрыть бокс)
    """

    def __init__(self,
                 font=None,
                 margin_bottom=90,
                 padding=18,
                 box_w_ratio=0.90,
                 box_h=220,
                 border=3,
                 anim_ms=220,
                 title="введите числа через пробел",
                 include_yo=True,
                 max_len=80):
        self.font = font or pygame.font.SysFont(None, 44)
        self.margin_bottom = margin_bottom
        self.padding = padding
        self.box_w_ratio = box_w_ratio
        self.box_h = box_h
        self.border = border
        self.anim_ms = anim_ms

        self.title = title
        self.include_yo = include_yo
        self.max_len = max_len

        self.alphabet_33 = list("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")
        self.alphabet_32 = list("АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")

        self.state = "hidden"  # hidden | showing | shown | hiding
        self._t = 0
        self._done = False

        self.input_str = ""

        # кеш для переноса строк результата
        self._cached_size = None
        self._decoded_lines = []
        self._cached_decoded_for = None

    def _alphabet(self):
        return self.alphabet_33 if self.include_yo else self.alphabet_32

    def _max_n(self):
        return len(self._alphabet())

    def show(self, title=None, preset=""):
        if title is not None:
            self.title = title
        self.state = "showing"
        self._t = 0
        self._done = False
        self.input_str = str(preset) if preset is not None else ""

        self._cached_size = None
        self._decoded_lines = []
        self._cached_decoded_for = None

    def hide(self):
        if self.state in ("shown", "showing"):
            self.state = "hiding"
            self._t = 0

    def is_visible(self):
        return self.state != "hidden"

    def blocks_input(self):
        return self.state != "hidden"

    def is_done(self):
        return self._done

    def _progress(self):
        if self.state == "shown":
            return 1.0
        if self.state == "showing":
            return min(1.0, self._t / self.anim_ms)
        if self.state == "hiding":
            return 1.0 - min(1.0, self._t / self.anim_ms)
        return 0.0

    def _decode_live(self):
        """
        Правила:
        - разделитель только пробел
        - пустые токены игнорируем
        - число вне диапазона -> "?"
        """
        s = self.input_str.strip()
        if not s:
            return ""

        out = []
        alpha = self._alphabet()
        max_n = len(alpha)

        # split по пробелам
        parts = [p for p in s.split(" ") if p != ""]
        for p in parts:
            if not p.isdigit():
                out.append("?")
                continue
            n = int(p)
            if 1 <= n <= max_n:
                out.append(alpha[n - 1])
            else:
                out.append("?")
        return "".join(out)

    def handle_event(self, event):
        if self.state in ("hidden", "hiding"):
            return False

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self._done = True
                self.hide()
                return True

            if event.key == pygame.K_BACKSPACE:
                self.input_str = self.input_str[:-1]
                return True

            # пробел — не даём ставить два пробела подряд
            if event.key == pygame.K_SPACE:
                if len(self.input_str) < self.max_len:
                    if self.input_str and self.input_str[-1] != " ":
                        self.input_str += " "
                return True

            # цифры верхнего ряда
            if event.unicode and event.unicode.isdigit():
                if len(self.input_str) < self.max_len:
                    # не разрешаем начинать токен с 0
                    if event.unicode == "0":
                        # если мы в начале токена
                        if (self.input_str == "") or (self.input_str[-1] == " "):
                            return True
                    self.input_str += event.unicode
                return True

            # цифры numpad
            if pygame.K_KP0 <= event.key <= pygame.K_KP9:
                ch = str(event.key - pygame.K_KP0)
                if len(self.input_str) < self.max_len:
                    if ch == "0" and ((self.input_str == "") or (self.input_str[-1] == " ")):
                        return True
                    self.input_str += ch
                return True

        return False

    def update(self, dt):
        if self.state == "hidden":
            return
        self._t += dt
        if self._t >= self.anim_ms:
            self._t = self.anim_ms
            if self.state == "showing":
                self.state = "shown"
            elif self.state == "hiding":
                self.state = "hidden"

    def draw(self, window):
        if self.state == "hidden":
            return None

        W, H = window.get_size()
        box_w = int(W * self.box_w_ratio)
        box_h = int(self.box_h)

        x = (W - box_w) // 2
        y = H - self.margin_bottom - box_h
        rect = pygame.Rect(x, y, box_w, box_h)

        p = self._progress()
        lift = int((1.0 - p) * 12)
        scale = 0.96 + 0.04 * p
        alpha = int(255 * p)

        surf_w = int(box_w * scale)
        surf_h = int(box_h * scale)
        surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

        pygame.draw.rect(surf, (0, 0, 0, alpha), (0, 0, surf_w, surf_h))
        pygame.draw.rect(surf, (255, 255, 255, alpha), (0, 0, surf_w, surf_h), self.border)

        # title
        title_s = self.font.render(self.title, True, (255, 255, 255))
        title_s.set_alpha(alpha)
        surf.blit(title_s, (self.padding, self.padding))

        # input field
        field_font = pygame.font.SysFont(None, max(46, self.font.get_height() + 6))
        val = self.input_str if self.input_str else "_"
        field_s = field_font.render(val, True, (255, 255, 255))
        field_s.set_alpha(alpha)

        yy = self.padding + title_s.get_height() + 10
        surf.blit(field_s, (self.padding, yy))

        # decoded (wrapped)
        decoded = self._decode_live()
        max_text_w = surf_w - 2 * self.padding

        # пересчёт переноса только если изменился текст или размер
        if self._cached_size != (surf_w, surf_h) or self._cached_decoded_for != decoded:
            if decoded:
                self._decoded_lines = _wrap_lines(decoded, field_font, max_text_w)
            else:
                self._decoded_lines = []
            self._cached_size = (surf_w, surf_h)
            self._cached_decoded_for = decoded

        dec_font = pygame.font.SysFont(None, 56)
        dec_y = yy + field_s.get_height() + 10

        if decoded:
            # рисуем 1-2 строки (сколько влезет по высоте)
            cur_y = dec_y
            for line in self._decoded_lines[:2]:
                ds = dec_font.render(line, True, (255, 255, 255))
                ds.set_alpha(alpha)
                surf.blit(ds, (self.padding, cur_y))
                cur_y += ds.get_height() + 6
        else:
            ds = dec_font.render("-", True, (200, 200, 200))
            ds.set_alpha(alpha)
            surf.blit(ds, (self.padding, dec_y))

        # hint
        hint_font = pygame.font.SysFont(None, 28)
        hint = f" Backspace - стереть | Enter/Esc - выход"
        hint_s = hint_font.render(hint, True, (200, 200, 200))
        hint_s.set_alpha(alpha)
        surf.blit(hint_s, (self.padding, surf_h - self.padding - hint_s.get_height()))

        dst = surf.get_rect()
        dst.centerx = rect.centerx
        dst.centery = rect.centery - lift
        window.blit(surf, dst)
        return rect
class Code4Box:
    """
    Ввод 4-значного кода стрелками.
    Управление:
      - Left/Right (A/D): выбрать ячейку
      - Up/Down (W/S): изменить цифру (0..9, по кругу)
      - Enter: подтвердить
      - Esc: отмена
    """

    def __init__(self,
                 font=None,
                 margin_bottom=90,
                 padding=18,
                 box_w_ratio=0.70,
                 box_h=190,
                 border=3,
                 anim_ms=220,
                 title="Введите код",
                 sfx_move="move.mp3",
                 sfx_change="change.mp3"):
        self.font = font or pygame.font.SysFont(None, 44)
        self.margin_bottom = margin_bottom
        self.padding = padding
        self.box_w_ratio = box_w_ratio
        self.box_h = box_h
        self.border = border
        self.anim_ms = anim_ms
        self.title = title

        self.state = "hidden"  # hidden | showing | shown | hiding
        self._t = 0

        self.digits = [0, 0, 0, 0]
        self.sel = 0

        self._done = False
        self._result = None  # None / "ok" / "cancel"

        # звуки
        self.sfx_move = None
        self.sfx_change = None

        try:
            self.sfx_move = pygame.mixer.Sound(sfx_move)
            self.sfx_move.set_volume(0.3)
        except Exception:
            self.sfx_move = None

        try:
            self.sfx_change = pygame.mixer.Sound(sfx_change)
            self.sfx_change.set_volume(0.3)
        except Exception:
            self.sfx_change = None

    def show(self, title=None, preset="0000"):
        if title is not None:
            self.title = title

        # preset может быть строкой "0123" или числом 123
        s = str(preset)
        s = "".join([ch for ch in s if ch.isdigit()])
        s = (s[-4:] if len(s) >= 4 else s.rjust(4, "0"))

        self.digits = [int(ch) for ch in s]
        self.sel = 0

        self.state = "showing"
        self._t = 0
        self._done = False
        self._result = None

    def hide(self):
        if self.state in ("shown", "showing"):
            self.state = "hiding"
            self._t = 0

    def is_visible(self):
        return self.state != "hidden"

    def blocks_input(self):
        return self.state != "hidden"

    def is_done(self):
        return self._done

    def get_result(self):
        # "ok" или "cancel" (или None если ещё не done)
        return self._result

    def get_code(self) -> str:
        return "".join(str(d) for d in self.digits)

    def _play_move_sfx(self):
        if self.sfx_move is not None:
            self.sfx_move.play()

    def _play_change_sfx(self):
        if self.sfx_change is not None:
            self.sfx_change.play()

    def _progress(self):
        if self.state == "shown":
            return 1.0
        if self.state == "showing":
            return min(1.0, self._t / self.anim_ms)
        if self.state == "hiding":
            return 1.0 - min(1.0, self._t / self.anim_ms)
        return 0.0

    def handle_event(self, event):
        if self.state in ("hidden", "hiding"):
            return False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._done = True
                self._result = "cancel"
                self.hide()
                return True

            if event.key == pygame.K_RETURN:
                self._done = True
                self._result = "ok"
                self.hide()
                return True

            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.sel = (self.sel - 1) % 4
                self._play_move_sfx()
                return True

            if event.key in (pygame.K_RIGHT, pygame.K_d):
                self.sel = (self.sel + 1) % 4
                self._play_move_sfx()
                return True

            if event.key in (pygame.K_UP, pygame.K_w):
                self.digits[self.sel] = (self.digits[self.sel] + 1) % 10
                self._play_change_sfx()
                return True

            if event.key in (pygame.K_DOWN, pygame.K_s):
                self.digits[self.sel] = (self.digits[self.sel] - 1) % 10
                self._play_change_sfx()
                return True

        return False

    def update(self, dt):
        if self.state == "hidden":
            return
        self._t += dt
        if self._t >= self.anim_ms:
            self._t = self.anim_ms
            if self.state == "showing":
                self.state = "shown"
            elif self.state == "hiding":
                self.state = "hidden"

    def draw(self, window):
        if self.state == "hidden":
            return None

        W, H = window.get_size()
        box_w = int(W * self.box_w_ratio)
        box_h = int(self.box_h)

        x = (W - box_w) // 2
        y = H - self.margin_bottom - box_h
        rect = pygame.Rect(x, y, box_w, box_h)

        p = self._progress()
        lift = int((1.0 - p) * 12)
        scale = 0.96 + 0.04 * p
        alpha = int(255 * p)

        surf_w = int(box_w * scale)
        surf_h = int(box_h * scale)
        surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

        pygame.draw.rect(surf, (0, 0, 0, alpha), (0, 0, surf_w, surf_h))
        pygame.draw.rect(surf, (255, 255, 255, alpha), (0, 0, surf_w, surf_h), self.border)

        # title
        title_s = self.font.render(self.title, True, (255, 255, 255))
        title_s.set_alpha(alpha)
        surf.blit(title_s, (self.padding, self.padding))

        # digits row
        digit_font = pygame.font.SysFont(None, 72)

        gap = 10
        cell_w = 56
        cell_h = 74

        row_w = 4 * cell_w + 3 * gap
        start_x = (surf_w - row_w) // 2
        y_cells = self.padding + title_s.get_height() + 18

        for i in range(4):
            cx = start_x + i * (cell_w + gap)
            cell = pygame.Rect(cx, y_cells, cell_w, cell_h)

            if i == self.sel:
                pygame.draw.rect(surf, (255, 255, 255, alpha), cell, 3)
            else:
                pygame.draw.rect(surf, (180, 180, 180, alpha), cell, 1)

            ds = digit_font.render(str(self.digits[i]), True, (255, 255, 255))
            ds.set_alpha(alpha)
            surf.blit(ds, (cell.centerx - ds.get_width() // 2, cell.centery - ds.get_height() // 2))

        dst = surf.get_rect()
        dst.centerx = rect.centerx
        dst.centery = rect.centery - lift
        window.blit(surf, dst)
        return rect