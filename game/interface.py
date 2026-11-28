from functools import lru_cache
import math

import pygame as pg

from game import art
from game.fonts import load_font
from settings import AMBER, HEIGHT, INK, MUTED, PAPER, STEEL, WIDTH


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
        self.menu_rain = art.Rain(727, HEIGHT, 65, 1617)
        self.menu_buttons = [pg.Rect(73, 431 + index * 50, 249, 42) for index in range(4)]
        self.pause_buttons = [pg.Rect(469, 296 + index * 51, 342, 44) for index in range(4)]
        self.difficulty_buttons = [pg.Rect(188, top, 235, 45) for top in (220, 318, 532)]
        self.action_boxes = {
            "Check": pg.Rect(188, 582, 124, 34),
            "Explain": pg.Rect(326, 582, 135, 34),
            "Continue": pg.Rect(820, 582, 139, 34),
            "Next hint": pg.Rect(820, 582, 139, 34),
            "Close": pg.Rect(971, 582, 123, 34),
            "Prev evidence": pg.Rect(768, 375, 152, 30),
            "Next evidence": pg.Rect(936, 375, 158, 30),
            "Earlier": pg.Rect(326, 582, 135, 34),
            "Later": pg.Rect(475, 582, 123, 34),
            "Ask Saizo": pg.Rect(475, 582, 139, 34),
        }
        self.verdict_boxes = [pg.Rect(x, 463, width, 38) for x, width in ((188, 156), (360, 175), (553, 260))]
        self.fade = pg.Surface((WIDTH, HEIGHT)).convert()
        self.fade.fill(INK)

    @staticmethod
    def build_menu(apartment):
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
        pg.draw.rect(surface, "#101720", box)
        pg.draw.rect(surface, "#394755", box, 1)
        pg.draw.line(surface, AMBER, box.topleft, (box.left + 47, box.top), 2)

    def button(self, surface, box, label, active):
        pg.draw.rect(surface, "#293543" if active else "#151e28", box)
        pg.draw.rect(surface, AMBER if active else "#364554", box, 1)
        self.text(surface, label, box.left + 17, box.centery, "button", PAPER, "midleft")
        if active:
            pg.draw.lines(surface, AMBER, False, [(box.right - 23, box.centery - 4),
                          (box.right - 19, box.centery), (box.right - 23, box.centery + 4)], 2)

    def menu(self, surface, elapsed, selected, notice):
        surface.blit(self.menu_background, (0, 0))
        self.menu_rain.draw(surface, elapsed * 0.55, pg.Rect(553, 0, 727, HEIGHT))
        fade = 0.5 + 0.5 * math.sin(elapsed * 1.7)
        glow = "#d6af74" if fade > 0.35 else "#a7855e"
        pg.draw.line(surface, "#293644", (73, 79), (1206, 79))
        pg.draw.line(surface, "#293644", (73, 647), (1206, 647))
        self.text(surface, "PROLOGUE & CHAPTERS I–II", 74, 107, "mono", glow)
        self.text(surface, "THE", 67, 174, "title")
        self.text(surface, "UNANSWERED", 66, 257, "title")
        self.text(surface, "Not every answer is the truth.", 75, 374, "heading", "#cfbfaa")
        for index, label in enumerate(("New Game", "Exit", "Continue", "Difficulty")):
            self.button(surface, self.menu_buttons[index], label, selected == index)
        if notice:
            self.panel(surface, pg.Rect(340, 575, 457, 46))
            self.text(surface, notice, 354, 589, "small", AMBER)
        self.text(surface, "Md Pares Mahmud  /  2023521460120", 74, 667, "small", MUTED)

    def hud(self, surface, location, time, objective, nearby, notice):
        self.text(surface, location, 87, 25, "mono", AMBER)
        self.text(surface, time, 1194, 25, "mono", MUTED, "topright")
        pg.draw.line(surface, "#263341", (86, 62), (1194, 62))
        self.text(surface, objective, 86, 668, "small", PAPER)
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

    def dialogue(self, surface, speaker, line):
        box = pg.Rect(83, 471, 1114, 172)
        self.panel(surface, box)
        self.text(surface, speaker, 109, 492, "mono", AMBER)
        self.wrap(surface, line, 109, 522, 1030, "heading", spacing=34)
        self.text(surface, "Enter  Continue", 1172, 618, "small", MUTED, "midright")

    def overlay(self, surface, title, hint):
        surface.blit(self.veil, (0, 0))
        self.panel(surface, pg.Rect(151, 92, 978, 536))
        self.text(surface, title, 186, 114, "large")
        self.text(surface, hint, 1095, 601, "small", MUTED, "bottomright")
        pg.draw.line(surface, "#374554", (186, 179), (1094, 179))

    def pause(self, surface, selected):
        surface.blit(self.veil, (0, 0))
        self.panel(surface, pg.Rect(427, 195, 426, 345))
        self.text(surface, "Paused", 640, 225, "large", PAPER, "midtop")
        for index, label in enumerate(("Resume", "Main Menu", "Exit", "Difficulty")):
            self.button(surface, self.pause_buttons[index], label, selected == index)

    def difficulty(self, surface, current, selected, notice):
        self.overlay(surface, "Difficulty", "Up/Down  Select     Enter  Confirm     Esc  Back")
        descriptions = (
            "Unexplored interactions are marked. H can lead to a specific next action.",
            "Interactions appear when nearby. H offers a direction and a reasoning prompt.",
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

    def journal(self, surface, story, guide, page):
        pages = max(1, math.ceil(len(story.evidence) / self.JOURNAL_ROWS))
        hint = "Left/Right  Page     H  Hint     J or Esc  Close" if pages > 1 else "H  Hint     J or Esc  Close"
        self.overlay(surface, "Journal", hint)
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

    def board(self, surface, story, claim_index, evidence_index, verdict, solved, feedback, completed):
        self.overlay(surface, "Truth Board", "")
        if completed:
            self.text(surface, "DEDUCTIONS COMPLETE", 1094, 151, "mono", AMBER, "topright")
        claims = story.claims
        entries = list(story.evidence.values())
        first = self.first_board_row(story, claim_index)
        for index in range(first, first + 3):
            claim = claims[index]
            top = 196 + (index - first) * 59
            selected = index == claim_index
            color = AMBER if selected else MUTED
            if selected:
                pg.draw.rect(surface, STEEL, (186, top, 908, 52))
            status = f"{index + 1}/{len(claims)}  " + ("OK" if index in solved else "OPEN")
            self.text(surface, status, 201, top + 14, "mono", color)
            self.wrap(surface, claim["text"], 328, top + 12, 755, "body", PAPER)
        label, detail = entries[evidence_index]
        self.text(surface, f"Evidence {evidence_index + 1}/{len(entries)}   {label}", 188, 382, "button", AMBER)
        self.wrap(surface, detail, 188, 411, 880, "small", MUTED, 22)
        choices = ("Verified", "Contradicted", "Insufficient Evidence")
        for box, index, choice in zip(self.verdict_boxes, range(1, 4), choices):
            color = AMBER if verdict == choice else MUTED
            pg.draw.rect(surface, color if verdict == choice else "#364554", box, 1)
            self.text(surface, f"{index}  {choice}", box.x + 8, box.centery, "body", color, "midleft")
        if feedback:
            self.wrap(surface, feedback, 188, 511, 883, "small", PAPER, 21)
        self.text(surface, "Up/Down  Claim     Left/Right  Evidence     1–3  Verdict     Enter  Check     H  Hint",
                  188, 556, "small", MUTED)

    @staticmethod
    def first_board_row(story, claim_index):
        return min(max(0, claim_index - 1), len(story.claims) - 3)

    @staticmethod
    def board_row(row):
        return pg.Rect(186, 196 + row * 59, 908, 52)

    def puzzle_controls(self, surface, actions, pointer):
        for label, enabled in actions.items():
            box = self.action_boxes[label]
            hovered = enabled and box.collidepoint(pointer)
            primary = enabled and label in ("Continue", "Next hint")
            if enabled:
                self.button(surface, box, label, hovered or primary)
            else:
                pg.draw.rect(surface, INK, box)
                pg.draw.rect(surface, "#364554", box, 1)
                self.text(surface, label, box.left + 17, box.centery, "small", MUTED, "midleft")

    def hint(self, surface, hints, index, pointer):
        self.overlay(surface, "Investigation Hint", "")
        self.text(surface, f"HINT {index + 1} OF {len(hints)}", 188, 232, "mono", AMBER)
        self.wrap(surface, hints[index], 188, 290, 872, "heading", PAPER, 40)
        self.text(surface, "H  Next hint     Esc  Close", 188, 556, "small", MUTED)
        self.puzzle_controls(surface, {"Next hint": index + 1 < len(hints), "Close": True}, pointer)

    def morning(self, surface, elapsed):
        self.chapter_card(surface, elapsed, "CHAPTER I", "The Missing Experiment", "THE FOLLOWING MORNING")

    def chapter_card(self, surface, elapsed, chapter, title, time):
        self.fade.set_alpha(min(255, round(elapsed * 340)))
        surface.blit(self.fade, (0, 0))
        if elapsed >= 0.75:
            self.text(surface, chapter, WIDTH // 2, 265, "mono", AMBER, "midtop")
            self.text(surface, title, WIDTH // 2, 301, "large", PAPER, "midtop")
            self.text(surface, time, WIDTH // 2, 382, "mono", MUTED, "midtop")
            self.text(surface, "Enter  Continue", 1194, 668, "small", MUTED, "topright")

    @staticmethod
    def exit_marker(surface, point, active):
        x, y = point
        color = AMBER if active else "#9a8568"
        pg.draw.lines(surface, color, False, [(x - 8, y - 4), (x, y + 4), (x + 8, y - 4)], 2)

    def timeline(self, surface, cards, selected, feedback):
        self.overlay(surface, "Reconstruct the Timeline", "")
        self.text(surface, "Arrange the records from earliest to latest.", 188, 200, "body", AMBER)
        for index, card in enumerate(cards):
            box = self.timeline_row(index)
            y = box.y
            pg.draw.rect(surface, STEEL if index == selected else "#151e28", box)
            pg.draw.rect(surface, AMBER if index == selected else "#364554", box, 1)
            self.text(surface, card["time"], 209, y + 17, "mono", AMBER)
            self.text(surface, card["label"], 345, y + 8, "button")
            self.text(surface, card["source"], 345, y + 33, "small", MUTED)
        self.text(surface, feedback, 188, 515, "body", AMBER)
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

    def chapter_complete(self, surface, notice, second=False):
        self.overlay(surface, "Chapter II Complete" if second else "Chapter I Complete", "")
        title = "Someone Is Lying" if second else "The Missing Experiment"
        self.text(surface, title, 188, 216, "heading", AMBER)
        summary = ("The records disagree about last night. Rs decides to return to his apartment."
                   if second else
                   "The incident file leaves open who used the credentials. Saizo has sent a private message.")
        self.wrap(surface, summary, 188, 280, 810)
        self.text(surface, notice, 188, 419, "body", MUTED)
