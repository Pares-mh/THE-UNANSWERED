from functools import lru_cache
import math

import pygame as pg

from game import art
from game.assets import DIALOGUE_ART, LOGO_SIZE, PORTRAIT_SIZE, png, portrait_id
from game.audio import VOLUME_KEYS
from game.fonts import load_font
from settings import AMBER, HEIGHT, INK, MUTED, PAPER, PIXEL_SIZE, STEEL, WIDTH


class Interface:
    JOURNAL_ROWS = 4

    def __init__(self, apartment):
        self.fonts = {
            "title": load_font("LibreCaslonText-Regular.ttf", 88),
            "large": load_font("LibreCaslonText-Regular.ttf", 44),
            "heading": load_font("LibreCaslonText-Regular.ttf", 29),
            "body": load_font("Barlow-Regular.ttf", 22),
            "button": load_font("Barlow-SemiBold.ttf", 22),
            "small": load_font("Barlow-Regular.ttf", 17),
            "mono": load_font("IBMPlexMono-Regular.ttf", 16),
        }
        self.veil = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        self.veil.fill((4, 8, 14, 185))
        self.menu_background = self.build_menu(apartment)
        self.logos = tuple(self.load_scaled(f"logo_{name}", LOGO_SIZE, "rgba") for name in ("unanswered", "answered"))
        self.menu_rain = art.Rain(727, HEIGHT, 65, 1617)
        self.menu_buttons = [pg.Rect(73, 431 + index * 50, 249, 42) for index in range(4)]
        self.menu_buttons.extend((pg.Rect(340, 531, 249, 42), pg.Rect(340, 581, 249, 42), pg.Rect(340, 481, 249, 42)))
        self.pause_buttons = [pg.Rect(469, 296 + index * 51, 342, 44) for index in range(5)]
        self.new_game_buttons = (pg.Rect(366, 403, 250, 43), pg.Rect(637, 403, 275, 43))
        self.volume_sliders = [pg.Rect(477, 228 + index * 90, 505, 36) for index in range(3)]
        self.audio_back = pg.Rect(952, 548, 140, 40)
        self.difficulty_buttons = [pg.Rect(188, top, 235, 45) for top in (220, 318, 532)]
        self.objectives_box = pg.Rect(844, 14, 211, 37)
        self.tutorial_box = pg.Rect(704, 14, 126, 37)
        self.journal_tasks = pg.Rect(894, 127, 200, 36)
        self.action_boxes = {
            "Check": pg.Rect(188, 582, 153, 34),
            "Explain": pg.Rect(350, 582, 111, 34),
            "Hint": pg.Rect(470, 582, 89, 34),
            "Continue": pg.Rect(746, 582, 213, 34),
            "Next hint": pg.Rect(820, 582, 139, 34),
            "Close": pg.Rect(971, 582, 123, 34),
            "Prev evidence": pg.Rect(768, 375, 152, 30),
            "Next evidence": pg.Rect(936, 375, 158, 30),
            "Find evidence [R]": pg.Rect(831, 463, 263, 38),
            "Earlier": pg.Rect(568, 582, 84, 34),
            "Later": pg.Rect(661, 582, 76, 34),
            "Ask Saizo": pg.Rect(568, 582, 128, 34),
            "Reset": pg.Rect(568, 582, 128, 34),
            "More help": pg.Rect(793, 582, 166, 34),
            "Show answer": pg.Rect(782, 582, 177, 34),
            "Reveal answer": pg.Rect(779, 582, 180, 34),
            "Toggle route": pg.Rect(579, 582, 189, 34),
            "Start tutorial": pg.Rect(188, 582, 180, 34),
            "Skip tutorial": pg.Rect(382, 582, 178, 34),
            "Submit choice": pg.Rect(188, 582, 215, 34),
            "Next record": pg.Rect(693, 503, 174, 34),
            "Skip scene": pg.Rect(188, 582, 153, 34),
            "Replay scene": pg.Rect(188, 582, 153, 34),
            "Decision checkpoint": pg.Rect(188, 582, 245, 34),
            "Endings": pg.Rect(746, 582, 213, 34),
        }
        self.verdict_boxes = [pg.Rect(x, 463, width, 38) for x, width in ((188, 156), (360, 175), (553, 260))]
        self.fade = pg.Surface((WIDTH, HEIGHT)).convert()
        self.fade.fill(INK)

    @staticmethod
    def build_menu(apartment):
        cinematic = png(art.ROOT, "menu_cinematic", (WIDTH, HEIGHT))
        if cinematic is not None:
            return cinematic
        artwork = Interface.load_scaled("menu_background", PIXEL_SIZE)
        if artwork is not None:
            return artwork
        scene = pg.Surface((WIDTH, HEIGHT)).convert()
        apartment.draw(scene, 0, [])
        view = scene.subsurface((184, 88, 672, 528))
        backdrop = pg.Surface((WIDTH, HEIGHT)).convert()
        backdrop.fill(INK)
        backdrop.blit(pg.transform.scale(view, (920, 724)), (360, -2))
        gradient = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        for x in range(WIDTH):
            fade = min(1.0, max(0.0, (x - 240) / 720))
            pg.draw.line(gradient, (9, 13, 20, round(255 - 155 * fade)), (x, 0), (x, HEIGHT))
        backdrop.blit(gradient, (0, 0))
        return backdrop

    @staticmethod
    def load_scaled(name, size, mode="opaque"):
        image = png(art.ROOT, name, size, mode)
        if image is not None:
            return pg.transform.scale(image, (size[0] * 2, size[1] * 2))
        return None

    @lru_cache(maxsize=12)
    def illustration(self, name):
        return self.load_scaled(name, PIXEL_SIZE)

    def dialogue_art(self, scene):
        name = DIALOGUE_ART.get(scene)
        return self.illustration(name) if name else None

    def speaker_art(self, surface, speaker, y):
        identifier = portrait_id(speaker)
        portrait = png(art.ROOT, f"portrait_{identifier}", PORTRAIT_SIZE, "rgba") if identifier else None
        if portrait is not None:
            surface.blit(portrait, (109, y))
            return 226
        return 109

    @lru_cache(maxsize=768)
    def rendered(self, value, font, color):
        return self.fonts[font].render(value, True, color)

    def text(self, surface, value, x, y, font="body", color=PAPER, align="topleft"):
        image = self.rendered(value, font, color)
        box = image.get_rect(**{align: (x, y)})
        surface.blit(image, box)

    def wrap(self, surface, value, x, y, width, font="body", color=PAPER, spacing=29):
        current = ""
        for word in value.split():
            candidate = f"{current} {word}".strip()
            if current and self.fonts[font].size(candidate)[0] > width:
                self.text(surface, current, x, y, font, color)
                y += spacing
                current = word
            else:
                current = candidate
        if current:
            self.text(surface, current, x, y, font, color)
        return y + spacing

    def panel(self, surface, box):
        pg.draw.rect(surface, "#0b1017", box.move(0, 3))
        pg.draw.rect(surface, "#121a24", box)
        pg.draw.rect(surface, "#465767", box, 1)
        pg.draw.line(surface, AMBER, box.topleft, (box.left + 47, box.top), 2)

    def button(self, surface, box, label, active):
        pg.draw.rect(surface, "#303c48" if active else "#192430", box)
        pg.draw.rect(surface, AMBER if active else "#455968", box, 1)
        if active:
            pg.draw.line(surface, AMBER, (box.left + 3, box.top + 5), (box.left + 3, box.bottom - 6), 2)
        self.text(surface, label, box.left + 17, box.centery, "button", PAPER, "midleft")
        if active:
            pg.draw.lines(surface, AMBER, False, [(box.right - 23, box.centery - 4),
                          (box.right - 19, box.centery), (box.right - 23, box.centery + 4)], 2)

    def menu(self, surface, elapsed, selected, notice, show_endings=False, show_memories=False):
        surface.blit(self.menu_background, (0, 0))
        self.menu_rain.draw(surface, elapsed * 0.55, pg.Rect(553, 0, 727, HEIGHT))
        fade = 0.5 + 0.5 * math.sin(elapsed * 1.7)
        glow = "#d6af74" if fade > 0.35 else "#a7855e"
        pg.draw.line(surface, "#293644", (73, 79), (1206, 79))
        pg.draw.line(surface, "#293644", (73, 647), (1206, 647))
        self.text(surface, "PROLOGUE & CHAPTERS I–VII", 74, 107, "mono", glow)
        logo = self.logos[0]
        if logo is not None:
            surface.blit(logo, (66, 174))
        else:
            self.text(surface, "THE", 67, 174, "title")
            self.text(surface, "UNANSWERED", 66, 257, "title")
        self.text(surface, "Not every answer is the truth.", 75, 374, "heading", "#cfbfaa")
        labels = ("New Game", "Exit", "Continue", "Difficulty",
                  *(("Endings",) if show_endings else ()), *(("Memories",) if show_memories else ()), "Audio")
        for index, (box, label) in enumerate(zip(self.menu_choices(show_endings, show_memories), labels)):
            self.button(surface, box, label, selected == index)
        if notice:
            self.panel(surface, pg.Rect(608, 575, 490, 46))
            self.text(surface, notice, 622, 589, "small", AMBER)
        self.text(surface, "Md Pares Mahmud  /  2023521460120", 74, 667, "small", MUTED)

    def menu_choices(self, show_endings, show_memories):
        boxes = self.menu_buttons
        return (*boxes[:4], *(boxes[4:5] if show_endings else ()),
                *(boxes[5:6] if show_memories else ()), boxes[-1])

    def hud(self, surface, location, time, objective, nearby, notice, tutorial=False, step=None):
        self.text(surface, location, 87, 25, "mono", AMBER)
        self.text(surface, time, 1194, 25, "mono", MUTED, "topright")
        pg.draw.line(surface, "#263341", (86, 62), (1194, 62))
        self.button(surface, self.objectives_box, "Objective / Hints", False)
        if tutorial:
            self.button(surface, self.tutorial_box, "Tutorial", False)
        self.wrap(surface, objective, 86, 662, 606, "small", PAPER, 17)
        self.text(surface, "H  Hint     J  Journal     Tab  Truth Board     F5  Save     Esc  Pause",
                  1194, 668, "small", MUTED, "topright")
        if nearby:
            label = nearby["label"]
            box = pg.Rect(0, 0, max(165, self.fonts["body"].size(label)[0] + 73), 38)
            box.midbottom = (640, 633)
            self.panel(surface, box)
            self.text(surface, "E", box.left + 20, box.centery, "mono", AMBER, "midleft")
            self.text(surface, label, box.left + 49, box.centery, "body", PAPER, "midleft")
        if notice:
            self.text(surface, notice, 1194, 605, "small", AMBER, "topright")
        if step:
            self.text(surface, f"Tutorial · {step}", 86, 691, "small", AMBER)

    def navigation(self, surface, position, objects, target, route):
        for item in objects:
            if "sign" in item or item is target:
                x, y = (value * 2 for value in item["icon"])
                label = item.get("sign", item["label"].upper())
                width = self.fonts["mono"].size(label)[0] + 24
                box = pg.Rect(0, 0, width, 27)
                box.center = x, y - (73 if item["point"][1] > 290 else 31)
                self.panel(surface, box)
                self.text(surface, label, *box.center, "mono", AMBER if item is target else PAPER, "center")
        if target is None:
            return
        x, y = (value * 2 for value in target["point"])
        y += 4 if target["point"][1] > 300 else -3 if "sign" in target else -27
        diamond = [(x, y - 10), (x + 9, y), (x, y + 10), (x - 9, y)]
        pg.draw.polygon(surface, "#1b232b", diamond)
        pg.draw.polygon(surface, "#f2c76d", diamond, 2)
        pg.draw.circle(surface, "#f2c76d", (x, y), 2)
        if position.distance_squared_to(target["point"]) <= 58**2:
            return
        start = position * 2
        for node in route[1:]:
            pg.draw.circle(surface, "#b39a6d", (node[0] * 2, node[1] * 2), 2)
        destination = route[min(1, len(route) - 1)] if route else target["point"]
        offset = pg.Vector2(destination) - position
        if offset.length_squared() > 1:
            direction = offset.normalize()
            tip = start + direction * 36
            base = tip - direction * 12
            flank = pg.Vector2(-direction.y, direction.x) * 6
            pg.draw.polygon(surface, "#f2c76d", [tip, base + flank, base - flank])

    def dialogue(self, surface, speaker, line):
        box = pg.Rect(83, 471, 1114, 172)
        self.panel(surface, box)
        x = self.speaker_art(surface, speaker, 502)
        self.text(surface, speaker, x, 492, "mono", AMBER)
        self.wrap(surface, line, x, 522, 1139 - x, "heading", spacing=34)
        self.text(surface, "Enter  Continue", 1172, 618, "small", MUTED, "midright")

    def overlay(self, surface, title, hint):
        surface.blit(self.veil, (0, 0))
        self.panel(surface, pg.Rect(151, 92, 978, 536))
        self.text(surface, title, 186, 114, "large")
        self.text(surface, hint, 1095, 601, "small", MUTED, "bottomright")
        pg.draw.line(surface, "#374554", (186, 179), (1094, 179))

    def pause(self, surface, selected):
        surface.blit(self.veil, (0, 0))
        self.panel(surface, pg.Rect(427, 195, 426, 373))
        self.text(surface, "Paused", 640, 225, "large", PAPER, "midtop")
        for index, label in enumerate(("Resume", "Main Menu", "Exit", "Difficulty", "Audio")):
            self.button(surface, self.pause_buttons[index], label, selected == index)

    def confirm_new_game(self, surface, selected):
        surface.blit(self.veil, (0, 0))
        self.panel(surface, pg.Rect(335, 222, 608, 256))
        self.text(surface, "Start a new game?", 366, 246, "large")
        self.wrap(surface, "Starting again replaces the current campaign save. Your settings and discovered endings "
                  "are kept. The gallery returns after you finish this playthrough.", 366, 319, 527, "body", spacing=24)
        for index, label in enumerate(("Keep current game", "Start new game")):
            self.button(surface, self.new_game_buttons[index], label, selected == index)

    def audio_settings(self, surface, audio, selected, notice, preview=False):
        self.overlay(surface, "Audio", "")
        for index, (key, label, box) in enumerate(zip(VOLUME_KEYS, ("Master", "Music", "Sound effects"),
                                                     self.volume_sliders)):
            volume = audio.volumes[key]
            color = AMBER if selected == index else MUTED
            self.text(surface, label, 188, box.centery, "body", color, "midleft")
            pg.draw.rect(surface, "#293543", (box.x, box.centery - 3, box.width, 6))
            peg = box.x + round(volume * (box.width - 1))
            pg.draw.line(surface, color, (box.x, box.centery), (peg, box.centery), 4)
            pg.draw.circle(surface, color, (peg, box.centery), 8)
            self.text(surface, f"{volume:.0%}", 1092, box.centery, "mono", PAPER, "midright")
        if notice:
            self.text(surface, notice, 188, 496, "small", AMBER)
        if not preview:
            self.text(surface, "Up / Down Select    Left / Right Adjust    Click a slider    Esc Back", 188, 557, "small", MUTED)
            self.button(surface, self.audio_back, "Back", False)

    def difficulty(self, surface, current, selected, notice):
        self.overlay(surface, "Difficulty", "Up/Down  Select     Enter  Confirm     Esc  Back")
        descriptions = (
            "Follow gold markers and route dots. The Truth Board can find relevant evidence.",
            "Read the journal and explore independently. Press H if you want more guidance.",
        )
        for index, (name, description) in enumerate(zip(("Story Mode", "Detective Mode"), descriptions)):
            box = self.difficulty_buttons[index]
            self.button(surface, box, name, selected == index)
            next_line = self.wrap(surface, description, 447, box.top + 1, 637, "body", spacing=25)
            if current.value == name:
                self.text(surface, "CURRENT", 447, next_line + 5, "mono", AMBER)
        self.text(surface, "Both modes use the same evidence, puzzle rules, and campaign progress.", 188, 425, "body", MUTED)
        self.text(surface, notice, 188, 472, "small", AMBER)
        self.button(surface, self.difficulty_buttons[2], "Back", selected == 2)

    def journal(self, surface, story, guide, page, tasks):
        pages = max(1, math.ceil(len(story.evidence) / self.JOURNAL_ROWS))
        hint = "Left/Right  Page     H  Hint     J or Esc  Close" if pages > 1 else "H  Hint     J or Esc  Close"
        self.overlay(surface, "Journal", hint)
        self.button(surface, self.journal_tasks, f"Progress  {sum(done for _, done in tasks)}/{len(tasks)}", False)
        self.text(surface, guide.objective, 188, 191, "button", AMBER)
        self.text(surface, guide.detail, 188, 217, "small", PAPER)
        if pages > 1:
            self.text(surface, f"{page + 1} / {pages}", 188, 601, "mono", MUTED, "bottomleft")
        if not story.evidence:
            self.text(surface, "Collected evidence will appear here.", 188, 256, "body", MUTED)
        first = page * self.JOURNAL_ROWS
        entries = list(story.evidence.values())[first:first + self.JOURNAL_ROWS]
        for index, (label, detail) in enumerate(entries):
            y = 254 + index * 79
            pg.draw.line(surface, STEEL, (188, y - 9), (1092, y - 9))
            self.text(surface, label, 191, y, "button")
            self.wrap(surface, detail, 191, y + 27, 870, "small", MUTED, 21)

    def board(self, surface, story, claim_index, evidence_index, verdict, solved, feedback, completed, assisted=False):
        self.overlay(surface, "Truth Board", "")
        if completed:
            self.text(surface, "DEDUCTIONS COMPLETE", 1094, 151, "mono", AMBER, "topright")
        claims = story.claims
        entries = list(story.evidence.values())
        first = self.first_board_row(story, claim_index)
        for index in range(first, min(first + 3, len(claims))):
            claim = claims[index]
            top = 196 + (index - first) * 59
            selected = index == claim_index
            color = AMBER if selected else MUTED
            if selected:
                pg.draw.rect(surface, STEEL, (186, top, 908, 52))
            if index in solved:
                status = "DONE"
            elif claim["evidence"] not in story.evidence:
                status = "MISSING"
            else:
                status = "OPEN"
            self.text(surface, f"{index + 1}/{len(claims)}", 201, top + 14, "mono", color)
            self.text(surface, status, 253, top + 14, "small", color)
            self.wrap(surface, claim["text"], 328, top + 12, 755, "body", PAPER)
        label, detail = entries[evidence_index]
        relevant = assisted and list(story.evidence)[evidence_index] == claims[claim_index]["evidence"]
        evidence_title = f"Evidence {evidence_index + 1}/{len(entries)}   {label}"
        title_right = 756
        if relevant:
            pg.draw.rect(surface, "#3e3729", (186, 373, 570, 34))
            self.text(surface, "Relevant", 745, 383, "small", AMBER, "topright")
            title_right = 733 - self.fonts["small"].size("Relevant")[0]
        title_font = "button" if self.fonts["button"].size(evidence_title)[0] <= title_right - 188 else "small"
        self.text(surface, evidence_title, 188, 380 if title_font == "button" else 383, title_font, AMBER)
        self.wrap(surface, detail, 188, 411, 880, "small", MUTED, 22)
        choices = ("Verified", "Contradicted", "Insufficient Evidence")
        descriptions = ("The record agrees.", "The record conflicts.", "The record leaves it unclear.")
        for box, index, choice, description in zip(self.verdict_boxes, range(1, 4), choices, descriptions):
            color = AMBER if verdict == choice else MUTED
            pg.draw.rect(surface, color if verdict == choice else "#364554", box, 1)
            self.text(surface, f"{index}  {choice}", box.x + 7, box.y + 1, "small", color)
            self.text(surface, description, box.x + 7, box.y + 18, "small", MUTED)
        if feedback:
            self.wrap(surface, feedback, 188, 511, 883, "small", PAPER, 21)
        self.text(surface, "Up/Down  Claim     Left/Right  Evidence     1–3  Verdict     Enter  Check     H  Hint",
                  188, 556, "small", MUTED)

    @staticmethod
    def first_board_row(story, claim_index):
        return max(0, min(claim_index - 1, len(story.claims) - 3))

    @staticmethod
    def board_row(row):
        return pg.Rect(186, 196 + row * 59, 908, 52)

    def puzzle_controls(self, surface, actions, pointer, captions=None):
        captions = {"Check": "Check Answer", **(captions or {})}
        for label, enabled in actions.items():
            box = self.action_boxes[label]
            caption = captions.get(label, label)
            hovered = enabled and box.collidepoint(pointer)
            primary = enabled and label in ("Continue", "Next hint")
            if enabled:
                pg.draw.rect(surface, "#293543" if hovered or primary else "#151e28", box)
                pg.draw.rect(surface, AMBER if hovered or primary else "#364554", box, 1)
                self.text(surface, caption, *box.center, "small", PAPER, "center")
            else:
                pg.draw.rect(surface, INK, box)
                pg.draw.rect(surface, "#364554", box, 1)
                self.text(surface, caption, *box.center, "small", MUTED, "center")

    def hint(self, surface, hints, index, pointer, answer, confirming, actions):
        self.overlay(surface, "Investigation Hint", "")
        if confirming:
            label, text = "CONFIRM SOLUTION", "Reveal the exact answer for this puzzle?"
        elif answer:
            label, text = "HINT 4 · EXACT SOLUTION", answer
        else:
            label, text = f"HINT {index + 1}", hints[index]
        self.text(surface, label, 188, 232, "mono", AMBER)
        self.wrap(surface, text, 188, 290, 872, "heading", PAPER, 40)
        self.text(surface, "H  Next hint     Enter  Reveal when asked     Esc  Close", 188, 556, "small", MUTED)
        self.puzzle_controls(surface, actions, pointer)

    def objectives(self, surface, chapter, tasks, guide, route, actions, pointer):
        complete = sum(done for _, done in tasks)
        self.overlay(surface, f"{chapter} · Objectives", "")
        self.text(surface, f"{complete}/{len(tasks)} complete", 1093, 143, "mono", AMBER, "topright")
        self.text(surface, guide.objective, 188, 200, "button", AMBER)
        self.wrap(surface, guide.detail, 188, 236, 882, "body")
        self.task_rows(surface, tasks, top=315)
        self.puzzle_controls(surface, actions, pointer, {"Toggle route": "Route: On  [G]" if route else "Route: Off  [G]"})

    def task_rows(self, surface, tasks, top):
        for index, (label, done) in enumerate(tasks):
            y = top + index * 35
            pg.draw.line(surface, STEEL, (188, y - 4), (1094, y - 4))
            self.text(surface, "DONE" if done else "TO DO", 190, y + 5, "mono", AMBER if done else MUTED)
            self.text(surface, label, 274, y + 2, "body")

    def tutorial(self, surface, step, actions, pointer):
        self.overlay(surface, "Apartment Tutorial", "")
        self.wrap(surface, step or "Practice the controls while playing the prologue. You can skip or reopen the tutorial at any time.",
                  188, 230, 875, "heading", PAPER, 39)
        self.text(surface, "Enter  Start     S  Skip     Esc  Close", 188, 551, "small", MUTED)
        self.puzzle_controls(surface, actions, pointer)

    def morning(self, surface, elapsed):
        self.chapter_card(surface, elapsed, "CHAPTER I", "The Missing Experiment", "THE FOLLOWING MORNING")

    def chapter_card(self, surface, elapsed, chapter, title, time):
        self.fade.set_alpha(min(255, round(elapsed * 340)))
        surface.blit(self.fade, (0, 0))
        if elapsed >= 0.75:
            illustration = self.illustration(f"cinematic_{chapter.lower().replace(' ', '_')}")
            if illustration is not None:
                surface.blit(illustration, (0, 0))
                surface.blit(self.veil, (0, 0))
            self.text(surface, chapter, WIDTH // 2, 265, "mono", AMBER, "midtop")
            self.text(surface, title, WIDTH // 2, 301, "large", PAPER, "midtop")
            self.text(surface, time, WIDTH // 2, 382, "mono", MUTED, "midtop")
            self.text(surface, "Enter  Continue", 1194, 668, "small", MUTED, "topright")

    def timeline(self, surface, cards, selected, feedback):
        self.overlay(surface, "Reconstruct the Timeline", "")
        self.text(surface, "Select a card and move it. Put the earliest time first.", 188, 200, "body", AMBER)
        for index, card in enumerate(cards):
            box = self.timeline_row(index)
            y = box.y
            pg.draw.rect(surface, STEEL if index == selected else "#151e28", box)
            pg.draw.rect(surface, AMBER if index == selected else "#364554", box, 1)
            self.text(surface, card["time"], 209, y + 17, "mono", AMBER)
            self.text(surface, card["label"], 345, y + 8, "button")
            self.text(surface, card["source"], 345, y + 33, "small", MUTED)
            if index == selected:
                self.text(surface, "SELECTED", 1074, y + 18, "mono", AMBER, "topright")
        self.wrap(surface, feedback, 188, 509, 900, "small", AMBER, 20)
        self.text(surface, "Up/Down  Select     Left/Right  Move     Enter  Check or continue     H  Hint",
                  188, 556, "small", MUTED)

    @staticmethod
    def timeline_row(index):
        return pg.Rect(188, 241 + index * 65, 904, 56)

    def correction(self, surface, elapsed):
        self.overlay(surface, "Archive Review", "")
        if elapsed < 0.58:
            for index in range(3):
                x = 189 + int(elapsed * 110) + index * 24
                pg.draw.rect(surface, ("#334656", "#405260", "#354453")[index],
                             (x, 253 + index * 25, 560 - index * 42, 2))
        else:
            self.text(surface, "Correction accepted.", 188, 260, "heading", AMBER)
            if elapsed >= 1.28:
                self.text(surface, "Previous explanation withdrawn.", 188, 310, "heading")
        self.text(surface, "Enter or Esc  Continue", 1092, 577, "small", MUTED, "topright")

    def wing_blackout(self, surface, elapsed):
        dim = max(0.0, min(1.0, elapsed / 0.55, (2.0 - elapsed) / 0.55))
        self.fade.set_alpha(round(246 * dim))
        surface.blit(self.fade, (0, 0))
        if 0.65 < elapsed < 1.48:
            pg.draw.line(surface, "#382b3d", (188, 351), (861, 351), 2)
            self.text(surface, "LOCAL LIGHT SUPPLY INTERRUPTED", 640, 369, "mono", MUTED, "midtop")

    def chapter_complete(self, surface, chapter, tasks, saved, home):
        self.overlay(surface, f"{chapter} Complete", "")
        summary = ("Your reconstruction is filed. Continue when you're ready to hear VERITAS's offer."
                   if chapter == "Chapter VI" else
                   "The investigation log is filed. Continue when you're ready to enter the control room."
                   if chapter == "Chapter V" else
                   "The terminal's records are in the journal. Continue when you're ready to follow the next clue."
                   if chapter == "Chapter IV" else
                   "Rs and Lula are safe at home. Continue when you're ready to meet Saizo."
                   if chapter == "Chapter III" else
                   "Rs has reached the apartment. Continue when you're ready to begin Chapter III." if home else
                   "Return home through the south courtyard gate to finish this build." if chapter == "Chapter II" else
                   "You filed the investigation report. Saizo has sent a private message.")
        self.wrap(surface, summary, 188, 204, 867, "body")
        self.task_rows(surface, tasks, top=258)
        self.text(surface, "Checkpoint saved." if saved else "Save failed. Close this screen and press F5 to retry.",
                  188, 475, "body", AMBER)
