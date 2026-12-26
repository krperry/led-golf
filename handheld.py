"""Keys, words and sounds of the original golf. See classic.py."""
import pygame

from classic import (CUP, DONE, FAIRWAY, GREEN, HOLE, MOVES, OUT, OVER,
                     PARS, POWER, READY, SAND, TRACK, WATER, Original,
                     Rules)
from game import score_name, to_par
from original import Base
from shell import INDICATORS, ON_OFF, plural

GOLFERS, LUCK = "Golfers", "Distance by luck, as in 1978"
TICKS = "Ticks tell where the ball would stop"
OPTIONS = {GOLFERS: (("1", "2"), "1"), LUCK: (ON_OFF, "off"),
           TICKS: (ON_OFF, "on")}
RECORDS = {"original": "The original: {} strokes"}
HELP = [
    "This plays like the LED golf game by Bandai, which Tandy sold as "
    "Championship Electronic Golf. It has only one button. Get the ball into "
    "the cup with as few strokes as you can.",
    "The course is a line of 21 lights. From the tee there are 4 lights of "
    "fairway, then out of bounds. More fairway and water follow, then more "
    "fairway and sand. The green has 3 lights, and then comes the cup.",
    "Hold Space, and the power climbs from 1 to 11 lights. After 11 it "
    "starts at 1 again. Let go, and the ball moves as many lights. Escape "
    "stops a stroke that you do not want.",
    "You hear a tick for each light of power, and every fifth is stronger. "
    "A tick also tells where the ball would stop: it is dry on the fairway, "
    "it splashes for water, hisses for sand, buzzes for out of bounds, and "
    "rings on the green. The cup is a high double bell.",
    "The ball flies over water, sand and out of bounds. Only the light where "
    "it stops counts. Water and out of bounds cost one more stroke. From out "
    "of bounds you go back to where you were, and from water one light. Out "
    "of the sand the ball goes only half as far.",
    "If a stroke is too long, the ball comes back from the cup. So the ball "
    "must stop right at the cup.",
    "There are nine holes, and par is 36. Holes of par 3 start at the second "
    "tee, near the water. After each hole press Space for the next one.",
    "To ask: D for the way to the cup, B for what lies ahead, L for where "
    "the ball lies, H for the hole, S for the score, and G for everything.",
    "Options changes the speed, and adds a second golfer. The first version "
    "of 1978 chose the distance by luck, and you can turn that on too. Kind "
    f"of game has the newer courses. {INDICATORS}, in Settings, turns the "
    "added sounds and speech off.",
]


def lights(count: int) -> str:
    return plural(count, "light")


class Handheld(Base):
    """The part of the app that plays the original game."""
    HINT = ("Hold Space: power   D: cup   B: what lies ahead   L: ball   "
            "H: hole   S: score   F1: help")
    BUSY, PLAIN, LESS = (POWER, MOVES), Rules(), True

    def __init__(self, app, seed: int) -> None:
        super().__init__(app, Original(Rules(
            int(app.chosen[GOLFERS]), app.is_on(LUCK)), seed))

    # ---- keys ------------------------------------------------------------
    def questions(self) -> dict:
        return {pygame.K_s: self.score_text, pygame.K_h: self.hole_text,
                pygame.K_d: self.cup_text, pygame.K_b: self.ahead_text,
                pygame.K_l: self.lie_text, pygame.K_g: lambda: " ".join((
                    self.score_text(), self.hole_text(), self.lie_text(),
                    self.ahead_text()))}

    def press(self, key: int) -> None:
        if key == pygame.K_SPACE or (
                key == pygame.K_RETURN and self.game.state == DONE):
            self.app.be_quiet()
            self.game.press()

    def release(self, key: int) -> None:
        if key == pygame.K_SPACE:
            self.game.release()

    def let_go(self) -> None:
        self.game.cancel()

    # ---- what happened ---------------------------------------------------
    def on_power(self, power):
        g, ground = self.game, FAIRWAY
        if self.app.is_on(TICKS) and not g.rules.luck:
            steps = (power + 1) // 2 if g.ground == SAND else power
            there = g.place + steps
            ground = TRACK[there if there <= HOLE else 2 * HOLE - there]
        self.app.play("aim", "power_tick", ground, power % 5 == 0,
                      power == 1)

    def on_stroke(self, steps):
        self.app.play("arcade", "swing_beep")
        self.app.message = f"{lights(steps).capitalize()}."

    def on_step(self, place, ground):
        self.app.play("arcade", "step_beep")
        self.app.play("ground", "over_ground", ground)

    def on_stopped(self, ground):
        words = {OUT: "Out of bounds. One more stroke, and back. ",
                 WATER: "In the water. One more stroke. ",
                 SAND: "In the sand. "}.get(ground, "")
        if words:
            self.app.play("ball", "in_trouble", ground)
        self.app.announce(0.3 if words else 0.05, words + self.lie_text(),
                          needed=True)

    def on_holed(self, strokes, par):
        g = self.game
        self.app.play("arcade", "cup_tune")
        name = score_name(strokes, par).rstrip(".")
        so_far = g.total(g.turn) - sum(PARS[:g.hole + 1])
        self.app.announce(
            2.4, f"In the cup! {plural(strokes, 'stroke')}, {name}. "
            f"{self.who()}{to_par(so_far)} so far. Press Space to go on.",
            needed=True)

    def on_tee(self):
        self.app.announce(0.1, self.ready_text(), needed=True)

    def on_game_over(self):
        g, app = self.game, self.app
        totals = [g.total(n) for n in range(g.rules.players)]
        if len(totals) == 1:
            text = (f"The round is over. {totals[0]} strokes, "
                    f"{to_par(totals[0] - sum(PARS))}.")
            text += self.keep("original", totals[0])
        else:
            text = f"Player 1: {totals[0]}. Player 2: {totals[1]}. " + (
                "It is a tie." if totals[0] == totals[1] else
                f"Player {1 + (totals[1] < totals[0])} wins!")
        app.announce(0.2, f"{text} Press Enter for the menu.", needed=True)

    # ---- words -----------------------------------------------------------
    def who(self) -> str:
        g = self.game
        return f"Player {g.turn + 1}. " if g.rules.players > 1 else ""

    def ready_text(self) -> str:
        g = self.game
        if g.state == DONE:
            return "In the cup. Press Space to go on."
        return f"{self.who()}{self.hole_text()} {self.lie_text()}"

    def hole_text(self) -> str:
        return f"Hole {self.game.hole + 1}, par {self.game.par}."

    def lie_text(self) -> str:
        g = self.game
        return f"{g.ground.capitalize()}, {lights(g.away)} to the cup."

    def cup_text(self) -> str:
        return f"{lights(self.game.away).capitalize()} to the cup."

    def ahead_text(self) -> str:
        g, texts = self.game, []
        for place in range(g.place + 1, HOLE + 1):
            if TRACK[place] in (OUT, WATER, SAND, CUP) or (
                    TRACK[place] == GREEN and TRACK[place - 1] != GREEN):
                texts.append(f"{TRACK[place]} {place - g.place}")
        return f"Ahead: {', '.join(texts) or 'the cup'}."

    def score_text(self) -> str:
        g = self.game
        now = "" if g.state in (DONE, OVER) else (
            f"{plural(g.strokes, 'stroke')} on this hole, ")
        if g.rules.players > 1:
            return (f"{now}player 1: {g.total(0)}, player 2: "
                    f"{g.total(1)}.").capitalize()
        return f"{now}{plural(g.total(0), 'stroke')} before.".capitalize() \
            if now else f"{plural(g.total(0), 'stroke')}."

    def score_line(self) -> str:
        g = self.game
        return (f"{self.who()}Hole {g.hole + 1}   Par {g.par}   "
                f"{plural(g.strokes, 'stroke')}")

    def prompt(self) -> str:
        return {READY: "Hold Space for the power", POWER: "Let go to swing",
                DONE: "Space: next hole", OVER: "Enter: menu"}.get(
                    self.game.state, "")

    def what_to_do(self) -> str:
        g = self.game
        return {
            READY: "Hold Space. Each tick is one more light. Let go to hit "
                   f"the ball. The cup is {lights(g.away)} away.",
            POWER: "Let go of Space to hit the ball.",
            DONE: "Press Space to go on.",
            OVER: "The round is over. Press Enter for the menu.",
        }.get(g.state, "The ball is moving.")

    # ---- lessons and picture ---------------------------------------------
    @staticmethod
    def learn_items() -> list[tuple]:
        places = (FAIRWAY, WATER, SAND, OUT, GREEN, CUP)
        items = [(f"Power: the ball would stop on the {place}"
                  if place not in (OUT, CUP, WATER) else
                  f"Power: the ball would stop {place}" if place == OUT else
                  f"Power: the ball would stop in the {place}",
                  "aim", "power_tick", (place, False, False), 0)
                 for place in places]
        items += [("Power: every fifth light", "aim", "power_tick",
                   (FAIRWAY, True, False), 0),
                  ("Power: one light, the first", "aim", "power_tick",
                   (FAIRWAY, False, True), 0),
                  ("You hit the ball", "arcade", "swing_beep", (), 0),
                  ("The ball moves one light", "arcade", "step_beep", (), 0)]
        items += [(f"The ball moves over the {place}" if place != OUT else
                   "The ball moves over the light out of bounds", "ground",
                   "over_ground", (place,), 0) for place in places]
        items += [(f"The ball stops in the {place}" if place != OUT else
                   "The ball stops out of bounds", "ball", "in_trouble",
                   (place,), 0) for place in (WATER, SAND, OUT)]
        return items + [("In the cup", "arcade", "cup_tune", (), 0)]

    def board_view(self) -> tuple:
        g = self.game
        return (g.state, g.hole, g.turn, g.place, g.strokes, g.digits,
                g.power if g.state == POWER else 0)

    def try_out(self) -> None:
        self.game.press()
        self.game.update(1.5)
        self.game.release()
