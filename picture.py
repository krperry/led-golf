"""Draws the hole, the ball, the meter and the numbers."""
import math

import pygame

import classic
from courses import FAIRWAY, GREEN, OUT, SAND, TEE, WATER
from game import (CHARGE, FLIGHT, LIGHTS, READY, ROLL, Game)
from panel import BLACK, RED, WHITE, YELLOW, Panel

LAWN, DEEP = (60, 190, 90), (30, 84, 46)
BLUE, TAN, LIME = (70, 140, 255), (222, 184, 110), (150, 255, 120)
VIEW = pygame.Rect(215, 140, 620, 550)       # the ground near the ball
MAP = pygame.Rect(56, 170, 140, 510)         # the whole hole


class Links(Panel):
    CASE = (28, 66, 44)
    TRIM = (180, 220, 160)

    def draw(self, surface, game: Game) -> None:
        self.numbers(surface, game)
        self.look(game)
        self.lights(surface, game)
        self.line(surface, game)
        self.whole(surface, game)
        self.meter(surface, game)
        self.card(surface, game)

    # ---- the ground ------------------------------------------------------
    def look(self, game) -> None:
        """Choose what to show: the green from close by, or a long view."""
        player, (cx, cy) = game.player, game.hole.cup
        far = game.distance()
        if game.putting:
            self.scale = min(60.0, 260 / max(far, 4))
            self.middle = (player.x + cx) / 2, (player.y + cy) / 2
        else:
            self.scale = 2.3 if far > 90 else 4.0
            way = 1 if cy >= player.y else -1
            ahead = min(far / 2 + 5, 95) if far > 90 else far / 2
            self.middle = (player.x + (cx - player.x) * min(
                1, ahead / max(far, 1)), player.y + way * ahead)

    def spot(self, x: float, y: float) -> tuple[int, int]:
        return (round(VIEW.centerx + (x - self.middle[0]) * self.scale),
                round(VIEW.centery - (y - self.middle[1]) * self.scale))

    def lights(self, surface, game) -> None:
        """A light for each bit of ground. Each kind has its own shape."""
        size = 22
        for column in range(VIEW.w // size):
            for row in range(VIEW.h // size):
                px = VIEW.x + size // 2 + column * size
                py = VIEW.y + size // 2 + row * size
                x = self.middle[0] + (px - VIEW.centerx) / self.scale
                y = self.middle[1] - (py - VIEW.centery) / self.scale
                self.ground(surface, game.hole.terrain(x, y), px, py)

    def ground(self, surface, kind, x, y) -> None:
        def color(one):
            return self.lit(WHITE if self.contrast else one)
        if kind == GREEN:
            pygame.draw.circle(surface, color(LIME), (x, y), 7)
        elif kind in (FAIRWAY, TEE):
            pygame.draw.circle(surface, color(LAWN), (x, y), 4)
        elif kind == SAND:
            for dx, dy in ((-5, -4), (4, -5), (0, 1), (-5, 6), (6, 5)):
                pygame.draw.rect(surface, color(TAN), (x + dx - 1, y + dy - 1,
                                                       4, 4))
        elif kind == WATER:
            for dy in (-5, 3):
                pygame.draw.lines(surface, color(BLUE), False, (
                    (x - 9, y + dy), (x - 4, y + dy - 3), (x + 1, y + dy),
                    (x + 6, y + dy - 3), (x + 10, y + dy)), 3)
        elif kind == OUT:
            for way in (-1, 1):
                pygame.draw.line(surface, color((130, 60, 60)),
                                 (x - 4, y - 4 * way), (x + 4, y + 4 * way),
                                 2)
        else:
            for dx in (-4, 0, 4):
                pygame.draw.line(surface, color(DEEP), (x + dx, y + 4),
                                 (x + dx + 2, y - 5), 2)

    def line(self, surface, game) -> None:
        """The cup, the aim, the other balls and the ball."""
        surface.set_clip(VIEW)
        cx, cy = self.spot(*game.hole.cup)
        pygame.draw.circle(surface, BLACK, (cx, cy), 8)
        pygame.draw.circle(surface, WHITE, (cx, cy), 8, 2)
        pygame.draw.line(surface, WHITE, (cx, cy), (cx, cy - 34), 3)
        pygame.draw.polygon(surface, self.lit(RED), (
            (cx, cy - 34), (cx + 20, cy - 27), (cx, cy - 20)))
        if game.state in (READY, CHARGE):
            for light in range(1, LIGHTS + 1):
                x, y = self.spot(*game.ahead(game.comes_down(light)))
                big = light % 5 == 0
                pygame.draw.circle(surface, YELLOW, (x, y), 6 if big else 3)
                if big:
                    self.text(surface, str(light), (x + 18, y), 15, YELLOW)
        for number, other in enumerate(game.players):
            if other is not game.player and not other.done:
                x, y = self.spot(other.x, other.y)
                self.light(surface, (x, y), "ring", WHITE, 9)
                self.text(surface, str(number + 1), (x, y - 18), 15)
        x, y, height = (game.shot.place() if game.shot else
                        (game.player.x, game.player.y, 0))
        x, y = self.spot(x, y)
        if height:
            pygame.draw.circle(surface, (90, 90, 90), (x, y), 6)
        self.light(surface, (x, round(y - height * 40)), "dot", RED,
                   10 + round(5 * height))
        surface.set_clip(None)

    def whole(self, surface, game) -> None:
        """A small map of the whole hole."""
        hole = game.hole
        self.text(surface, "THE HOLE", (MAP.centerx, MAP.y - 18), 16)
        left, right = hole.edges
        scale = min(MAP.w / (right - left), MAP.h / (hole.cup[1] + 50))

        def at(x, y):
            return (round(MAP.centerx + (x - (left + right) / 2) * scale),
                    round(MAP.bottom - (y + 10) * scale))
        colors = {FAIRWAY: LAWN, TEE: LAWN, GREEN: LIME, SAND: TAN,
                  WATER: BLUE}
        step = 7
        for px in range(MAP.x, MAP.right, step):
            for py in range(MAP.y, MAP.bottom, step):
                kind = hole.terrain(
                    (px - MAP.centerx) / scale + (left + right) / 2,
                    (MAP.bottom - py) / scale - 10)
                if kind in colors:
                    pygame.draw.rect(surface, self.lit(
                        colors[kind]), (px, py, 4, 2 if kind == WATER else 4))
        pygame.draw.circle(surface, WHITE, at(*hole.cup), 5, 2)
        x, y, _ = (game.shot.place() if game.shot else
                   (game.player.x, game.player.y, 0))
        pygame.draw.circle(surface, self.lit(RED), at(x, y), 6)

    # ---- numbers ---------------------------------------------------------
    def meter(self, surface, game) -> None:
        marks = (game.mark - 1,) if game.rules.mark and game.state in (
            READY, CHARGE) else ()
        lights = game.lights or (game.shot.lights if game.shot
                                 and game.state in (FLIGHT, ROLL) else 0)
        self.bar(surface, (862, 170, 46, 510), lights, LIGHTS, marks,
                 "POWER")
        for light in (5, 10, 15, 20):
            self.text(surface, str(light), (924, 680 - light * 25.5 + 12),
                      15)

    def numbers(self, surface, game) -> None:
        if game.practice:
            self.text(surface, "PRACTICE", (500, 72), 46)
            self.window(surface, (820, 24), "TO CUP", self.away(game), 28)
            return
        for x, label, text in (
                (250, "HOLE", f"{game.number + 1:2d}"),
                (430, "PAR", str(game.hole.par)),
                (610, "STROKES", f"{game.player.strokes:2d}"),
                (820, "TO CUP", self.away(game))):
            self.window(surface, (x, 24), label, text, 28)

    @staticmethod
    def away(game) -> str:
        far = game.distance()
        return f"{far * 3:3.0f}" if game.putting else f"{far:3.0f}"

    def card(self, surface, game) -> None:
        x = 1040
        for i, line in enumerate((game.club.upper(), game.lie.upper())):
            self.text(surface, line, (x, 165 + i * 28), 21, YELLOW)
        for label, vector, y in (("WIND", game.wind, 250),
                                 ("SLOPE", game.hole.slope, 370)):
            if label == "WIND" and not game.rules.wind:
                continue
            if label == "SLOPE" and not game.putting:
                continue
            self.text(surface, label, (x - 50, y), 18)
            self.arrow(surface, (x + 40, y), vector)
            self.text(surface, f"{math.hypot(*vector):.1f}".rstrip("0")
                      .rstrip("."), (x - 50, y + 26), 22, YELLOW)
        if game.practice:
            return
        self.text(surface, "HOLES WON" if game.rules.match else "TOTAL",
                  (x, 440), 18)
        for number, player in enumerate(game.players):
            y = 470 + number * 52
            if number == game.turn:
                self.light(surface, (965, y + 18), "right", YELLOW, 10)
            self.text(surface, f"P{number + 1}", (995, y + 18), 20)
            count = (game.holes_won[number] if game.rules.match
                     else player.total)
            self.digits(surface, 1025, y, f"{count:3d}", 16)

    def arrow(self, surface, center, vector) -> None:
        """Points where the wind blows, or where the ground falls."""
        length = math.hypot(*vector)
        if not length:
            self.light(surface, center, "off")
            return
        dx, dy = vector[0] / length, -vector[1] / length
        x, y = center
        tip = (x + dx * 28, y + dy * 28)
        pygame.draw.line(surface, YELLOW, (x - dx * 28, y - dy * 28), tip, 6)
        pygame.draw.polygon(surface, YELLOW, (
            (tip[0] + dx * 12, tip[1] + dy * 12),
            (tip[0] - dy * 11, tip[1] + dx * 11),
            (tip[0] + dy * 11, tip[1] - dx * 11)))

    # ---- the original game -----------------------------------------------
    def original(self, surface, game) -> None:
        """The winding course with its 21 lights, and two digits."""
        spots = ((760, 655), (760, 595), (760, 535), (752, 475), (768, 415),
                 (820, 355), (806, 300), (764, 262), (706, 290), (656, 330),
                 (596, 376), (530, 356), (474, 330), (428, 314), (380, 290),
                 (400, 232), (452, 214), (520, 200), (588, 184), (656, 168),
                 (724, 152))
        looks = {classic.OUT: ("open diamond", RED),
                 classic.WATER: ("square", (90, 200, 255)),
                 classic.SAND: ("ring", YELLOW), classic.CUP: ("ring", WHITE)}
        self.window(surface, (600, 24), "", game.digits, 26)
        color = WHITE if self.contrast else (60, 130, 70)
        pygame.draw.lines(surface, color, False, spots[:17], 3)
        pygame.draw.lines(surface, WHITE if self.contrast else
                          (120, 230, 120), False, spots[16:], 7)
        for spot, kind in zip(spots, classic.TRACK):
            if kind in looks:
                shape, shade = looks[kind]
                self.light(surface, spot, shape, shade, 17)
            else:
                self.light(surface, spot, "off")
        for text, spot in (
                ("TEE", (700, 655)), ("TEE, PAR 3", (870, 245)),
                ("OUT OF BOUNDS", (930, 355)), ("WATER", (620, 416)),
                ("SAND", (340, 226)), ("GREEN", (560, 150)),
                ("CUP", (775, 150))):
            self.text(surface, text, spot, 18)
        self.light(surface, spots[game.place], "dot", RED, 15)
        self.text(surface, f"HOLE {game.hole + 1}", (180, 420), 24)
        self.text(surface, f"PAR {game.par}", (180, 460), 24)
        for player in range(game.rules.players):
            self.text(surface, f"PLAYER {player + 1}: {game.total(player)}",
                      (180, 520 + 40 * player), 22)
        self.bar(surface, (1050, 170, 50, 460),
                 game.power if game.state == classic.POWER else 0,
                 classic.MOST, (), "POWER")


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (28, 66, 44), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (100, 100, 824, 824), border_radius=80)
    pygame.draw.ellipse(big, LIME, (180, 640, 664, 200))
    pygame.draw.rect(big, WHITE, (580, 200, 28, 540))
    pygame.draw.polygon(big, RED, ((608, 200), (850, 290), (608, 380)))
    pygame.draw.circle(big, RED, (360, 700), 70)
