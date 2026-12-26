"""The original golf handheld: Bandai's game, sold by Tandy as Championship
Electronic Golf.

No sound, picture or keys here. The course is one line of 21 lights, from
the tee to the cup. RESEARCH.md says where each number comes from.
"""
import random
from dataclasses import dataclass

from engine import TICK, Engine, ran_out

TEE, FAIRWAY, OUT, WATER, SAND, GREEN, CUP = (
    "tee", "fairway", "out of bounds", "water", "sand", "green", "cup")
TRACK = (TEE, *[FAIRWAY] * 4, OUT, FAIRWAY, TEE, *[FAIRWAY] * 2, WATER,
         *[FAIRWAY] * 4, SAND, FAIRWAY, *[GREEN] * 3, CUP)
HOLE = len(TRACK) - 1        # the light of the cup
SHORT_TEE = 7                # holes of par 3 start here
PARS = (4, 3, 5, 4, 4, 3, 5, 4, 4)       # 36 together, as in the original
READY, POWER, MOVES, DONE, OVER = "ready", "power", "moves", "done", "over"

MOST = 11                    # the longest stroke, in lights
CLIMB = 0.2                  # seconds until the power is one more
FIRST = 0.4                  # from the stroke to the first step
STEP, PUTT = 0.36, 0.61      # seconds for a step, and for one on the green


@dataclass(frozen=True)
class Rules:
    players: int = 1
    luck: bool = False       # the first version of 1978: nobody knows


class Original(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.dice = rules, random.Random(seed)
        self.hole = self.turn = 0
        self.cards: list[list[int]] = [[] for _ in range(rules.players)]
        self.state, self.wait, self.power = READY, 0.0, 0
        self.left, self.way = 0, 1       # steps to go, and forward or back
        self.tee_off()

    def tee_off(self) -> None:
        self.place = self.start
        self.origin, self.strokes = self.place, 0
        self.state = READY

    @property
    def par(self) -> int:
        return PARS[self.hole]

    @property
    def start(self) -> int:
        return SHORT_TEE if self.par == 3 else 0

    @property
    def ground(self) -> str:
        return TRACK[self.place]

    @property
    def away(self) -> int:
        """Lights to the cup."""
        return HOLE - self.place

    # ---- the only button -------------------------------------------------
    def press(self) -> None:
        if self.state == READY:
            self.state, self.power, self.wait = POWER, 1, CLIMB
            self.tell("power", 1)
        elif self.state == DONE:
            self.next_hole()

    def release(self) -> None:
        if self.state != POWER:
            return
        steps = self.power
        if self.rules.luck:
            steps = self.dice.randint(1, MOST)
        if self.ground == SAND:
            steps = (steps + 1) // 2
        self.state, self.left, self.way = MOVES, steps, 1
        self.origin, self.wait = self.place, FIRST
        self.strokes += 1
        self.tell("stroke", steps)

    def cancel(self) -> bool:
        """Take back a stroke that has only begun."""
        if self.state != POWER:
            return False
        self.state = READY
        return True

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        if self.state not in (POWER, MOVES):
            return
        self.wait -= TICK
        if not ran_out(self.wait):
            return
        if self.state == POWER:
            self.power = self.power % MOST + 1
            self.wait += CLIMB
            self.tell("power", self.power)
        elif self.left:
            self.step()
        else:
            self.stop()

    def step(self) -> None:
        if self.place == HOLE:
            self.way = -1                # too far, so it comes back
        self.place += self.way
        self.left -= 1
        self.wait += PUTT if self.ground in (GREEN, CUP) else STEP
        self.tell("step", self.place, self.ground)

    def stop(self) -> None:
        ground = self.ground
        if ground == CUP:
            self.cards[self.turn].append(self.strokes)
            self.state = DONE
            self.tell("holed", self.strokes, self.par)
            return
        self.state = READY
        if ground in (OUT, WATER):
            self.strokes += 1
            self.place = self.origin if ground == OUT else (
                self.place - 1 if self.way > 0 else self.place + 1)
        self.tell("stopped", ground)

    def next_hole(self) -> None:
        self.turn = (self.turn + 1) % self.rules.players
        if self.turn == 0:
            self.hole += 1
        if self.hole == len(PARS):
            self.hole -= 1
            self.state = OVER
            self.tell("game over")
        else:
            self.tee_off()
            self.tell("tee")

    # ---- the display -----------------------------------------------------
    def total(self, player: int) -> int:
        return sum(self.cards[player])

    @property
    def digits(self) -> str:
        """Strokes. While you hold the button at the tee: hole and par."""
        if self.state == OVER:
            return f"{self.total(self.turn):3d}"
        if self.state == POWER and not self.strokes:
            return f"{self.hole + 1} {self.par}"
        return f"{self.strokes:3d}"
