"""Required stops and short routes on the same grid as player collision."""

from collections import deque

import pygame as pg

from game.finale import tasks as finale_tasks
from game.revelation import tasks as revelation_tasks


class Routes:
    STEP = 8
    NEIGHBORS = ((8, 0), (-8, 0), (0, 8), (0, -8))

    def __init__(self):
        self.fields = {}

    def path(self, world, target, limit=8):
        key = (world, tuple(target))
        if key not in self.fields:
            self.fields[key] = self.build(world, target)
        field = self.fields[key]
        x, y = (round(value / self.STEP) * self.STEP for value in world.position)
        candidates = [(x + dx, y + dy) for dx, dy in ((0, 0), *self.NEIGHBORS)]
        start = min((point for point in candidates if point in field and
                     world.can_stand(world.position.lerp(pg.Vector2(point), 0.5))),
                    key=world.position.distance_squared_to, default=None)
        path = []
        while start is not None and len(path) < limit:
            path.append(start)
            start = field[start]
        return path

    @classmethod
    def build(cls, world, target):
        target = pg.Vector2(target)
        step = cls.STEP
        floor = world.floor
        nodes = {(x, y) for x in range(floor.left // step * step, floor.right, step)
                 for y in range(floor.top // step * step, floor.bottom, step)
                 if world.can_stand(pg.Vector2(x, y))}
        queue = deque(sorted(node for node in nodes if target.distance_squared_to(node) <= 18**2))
        field = dict.fromkeys(queue)
        while queue:
            x, y = queue.popleft()
            for dx, dy in cls.NEIGHBORS:
                node = (x + dx, y + dy)
                if (node in nodes and node not in field
                        and world.can_stand(pg.Vector2(x + dx / 2, y + dy / 2))):
                    field[node] = (x, y)
                    queue.append(node)
        return field


def required_stop(game):
    evidence = game.story.evidence
    if game.in_finale:
        return game.finale_step[0]
    if game.in_revelation:
        return game.revelation_step[0]
    if game.in_chapter_four:
        return game.wing_target
    if game.in_chapter_three:
        return game.night_target
    if game.area == "home":
        return None
    if game.area == "apartment":
        if "saizo_text" not in evidence or game.story.unknown_pending:
            return "phone"
        if "notes" not in evidence:
            return "laptop"
        if "portrait" not in evidence:
            return "photo"
        return "morning"
    if game.in_chapter_two:
        if game.story.second_complete:
            return "campus_door" if game.area == "lab" else "home_gate"
        if "phone_comparison" not in evidence:
            return "campus_door" if game.area == "lab" else "saizo_campus"
        if "photo_findings" not in evidence:
            return "campus_door" if game.area == "lab" else "mira_private"
        if "archive_provenance" not in evidence:
            return "lab_door" if game.area == "campus" else "bench"
        return None
    if game.story.complete:
        return None
    if game.area == "campus":
        return "lab_door"
    for target, item in (("terminal", "security_audit"), ("voss", "transcript"), ("mira", "shift_sheet")):
        if item not in evidence:
            return target
    if not game.timeline_done:
        return "timeline"
    return "casefile" if game.story.ready_to_file(game.solved) else None


def chapter_tasks(game):
    evidence = game.story.evidence
    if game.in_finale:
        return finale_tasks(game.story)
    if game.in_revelation:
        return revelation_tasks(game.story, game.solved)
    if game.in_chapter_four:
        return "Chapter IV", (
            ("Meet Saizo at the courtyard shelter", game.story.met_saizo),
            ("Find the handoff and unlock Room 317", game.story.access_open),
            ("Restore power to the terminal", "power317" in evidence),
            ("Read the three required files and check the claims", game.story.ready_for_warning(game.solved)),
            ("Read the warning and check on Saizo", game.story.fourth_complete),
        )
    if game.in_chapter_three:
        return "Chapter III", (
            ("Feed Lula and inspect Echo's bowl", "bowl_observation" in evidence),
            ("Observe Echo by the window", "echo_sighting" in evidence),
            ("Find the card and compare its records", "memory_comparison" in evidence),
            ("Check the four Chapter III claims", game.story.ready_for_message(game.solved)),
            ("Read the anonymous message", game.story.third_complete),
        )
    if game.in_chapter_two:
        return "Chapter II", (
            ("Compare the phone records", "phone_comparison" in evidence),
            ("Compare Mira's photograph and the survey", "photo_findings" in evidence),
            ("Read the archive records", "archive_provenance" in evidence),
            ("Check the four deductions and read the final message", game.story.second_complete),
            ("Return home through the south gate", game.area == "home"),
        )
    if game.area == "apartment":
        return "Prologue", (
            ("Read Saizo's text", "saizo_text" in evidence),
            ("Inspect the laptop", "notes" in evidence),
            ("Inspect the photograph", "portrait" in evidence),
            ("Read the new phone notification", "unknown_text" in evidence),
        )
    return "Chapter I", (
        ("Gather the three lab records", game.story.timeline_available),
        ("Reconstruct the timeline", game.timeline_done),
        ("Check the four Chapter I deductions", game.story.chapter_claims <= game.solved),
        ("File the incident report", game.story.complete),
    )


TUTORIAL_STEPS = (
    ("move", "Walk a few steps with WASD or the arrow keys."),
    ("saizo_text", "Walk to the coffee table and press E to talk to Saizo by phone. Enter advances the exchange."),
    ("notes", "Inspect the desk laptop with E and read to the end to collect the notes."),
    ("journal", "Press J to read your evidence in the journal."),
    ("hint", "Press H to open a hint. Press Esc to return."),
    ("board", "Read the desk photograph and the new phone notification. Press Tab when the Truth Board unlocks."),
    ("save", "Close the Truth Board, then press F5 to save."),
    ("continue", "Use Esc, choose Main Menu, then select Continue to resume your save."),
)
