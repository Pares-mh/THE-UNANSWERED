from functools import lru_cache
import math

import pygame as pg

from game import art
from game.fonts import load_font
from settings import AMBER, HEIGHT, INK, MUTED, PAPER, STEEL, WIDTH


class Interface:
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
        self.menu_buttons = [pg.Rect(73, 458 + index * 58, 249, 47) for index in range(2)]
        self.pause_buttons = [pg.Rect(469, 309 + index * 59, 342, 46) for index in range(3)]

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

    def menu(self, surface, elapsed, selected):
        surface.blit(self.menu_background, (0, 0))
        self.menu_rain.draw(surface, elapsed * 0.55, pg.Rect(553, 0, 727, HEIGHT))
        fade = 0.5 + 0.5 * math.sin(elapsed * 1.7)
        glow = "#d6af74" if fade > 0.35 else "#a7855e"
        pg.draw.line(surface, "#293644", (73, 79), (1206, 79))
        pg.draw.line(surface, "#293644", (73, 647), (1206, 647))
        self.text(surface, "PROLOGUE", 74, 107, "mono", glow)
        self.text(surface, "THE", 67, 174, "title")
        self.text(surface, "UNANSWERED", 66, 257, "title")
        self.text(surface, "Not every answer is the truth.", 75, 374, "heading", "#cfbfaa")
        for index, label in enumerate(("New Game", "Exit")):
            self.button(surface, self.menu_buttons[index], label, selected == index)
        self.text(surface, "Md Pares Mahmud  /  2023521460120", 74, 667, "small", MUTED)

    def hud(self, surface, story, nearby, notice):
        self.text(surface, "RS'S APARTMENT", 87, 25, "mono", AMBER)
        time = "11:48 PM" if story.unknown_pending or story.board_available else "11:46 PM"
        self.text(surface, time, 1194, 25, "mono", MUTED, "topright")
        pg.draw.line(surface, "#263341", (86, 62), (1194, 62))
        self.text(surface, story.objective, 86, 668, "small", PAPER)
        self.text(surface, "J  Journal     Tab  Truth Board     Esc  Pause", 1194, 668, "small", MUTED, "topright")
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
        for index, label in enumerate(("Resume", "Main Menu", "Exit")):
            self.button(surface, self.pause_buttons[index], label, selected == index)

    def journal(self, surface, story):
        self.overlay(surface, "Journal", "J or Esc  Close")
        self.text(surface, story.objective, 188, 198, "body", AMBER)
        if not story.evidence:
            self.text(surface, "Collected evidence will appear here.", 188, 256, "body", MUTED)
        for index, (label, detail) in enumerate(story.evidence.values()):
            y = 247 + index * 79
            pg.draw.line(surface, STEEL, (188, y - 9), (1092, y - 9))
            self.text(surface, label, 191, y, "button")
            self.wrap(surface, detail, 191, y + 27, 870, "small", MUTED, 21)

    def board(self, surface, story, claim_index, evidence_index, verdict, solved, feedback):
        self.overlay(surface, "Truth Board", "Tab or Esc  Close")
        claims = story.story["claims"]
        entries = list(story.evidence.values())
        for index, claim in enumerate(claims):
            top = 196 + index * 59
            selected = index == claim_index
            color = AMBER if selected else MUTED
            if selected:
                pg.draw.rect(surface, STEEL, (186, top, 908, 52))
            status = "CHECKED" if index in solved else f"CLAIM {index + 1}"
            self.text(surface, status, 201, top + 14, "mono", color)
            self.wrap(surface, claim["text"], 328, top + 12, 755, "body", PAPER)
        label, detail = entries[evidence_index]
        self.text(surface, f"Evidence {evidence_index + 1}/{len(entries)}   {label}", 188, 382, "button", AMBER)
        self.wrap(surface, detail, 188, 411, 880, "small", MUTED, 22)
        choices = ("Verified", "Contradicted", "Insufficient Evidence")
        for x, index, choice in zip((188, 360, 553), range(1, 4), choices):
            color = AMBER if verdict == choice else MUTED
            self.text(surface, f"{index}  {choice}", x, 473, "body", color)
        if feedback:
            self.wrap(surface, feedback, 188, 516, 883, "body", PAPER)
        self.text(surface, "Up/Down  Claim     Left/Right  Evidence     1-3  Verdict     Enter  Check", 188, 579, "small", MUTED)
