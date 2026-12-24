"""Rules of LED Golf. No sound, picture or keys here.

A stroke has three parts: aim, hold for the power, let go. The whole path of
the ball is worked out at that moment, with no chance in it. Then it is only
shown and heard. There is no hurry before a stroke.

Places are in yards: x to the right, y from the tee toward the green.
"""
import math
import random
from dataclasses import dataclass, field

from courses import (FAIRWAY, GREEN, LANE, OUT, RANGE, ROUGH, SAND, SHORT,
                     TEE, WATER, Course, Hole)
from engine import TICK, Engine, ran_out

READY = "ready"              # aim and plan; no hurry
CHARGE = "charge"            # holding for the power
FLIGHT = "flight"
ROLL = "roll"
SHOW = "show"                # a pause after the stroke
HOLE_OVER = "hole over"      # everyone is in; no hurry
OVER = "over"

LIGHTS = 20                  # of the power meter
METER = {"slow": 0.2, "regular": 0.15, "fast": 0.1}   # seconds for a light
BEAT = 0.12                  # between two sounds of a moving ball
PAUSE = 1.0
STEP = 0.1                   # yards; the ball is looked at this often
FEET = 3
MAX_AIM = 90
BREAK = 2.0                  # degrees that a slope of 1 bends a putt
HILL = 0.1                   # part of a putt that a slope of 1 adds
WIND = 0.006                 # of the carry, for each mile an hour

PUTTER, WEDGE = "putter", "wedge"
# How far each club goes with full power, and the part of it in the air.
CLUBS = {"driver": (240, 0.88), "wood": (200, 0.88), "long iron": (165, 0.91),
         "mid iron": (125, 0.93), WEDGE: (70, 0.95), PUTTER: (0, 0.0)}
PUTTS = (10, 20, 40, 80, 120)            # feet at full power; it fits itself
LIES = {TEE: 1.0, FAIRWAY: 1.0, ROUGH: 0.75, SAND: 0.5, GREEN: 1.0}
WEDGE_FROM_SAND = 0.8
# How much of a roll each yard uses up.
DRAG = {TEE: 1.0, FAIRWAY: 1.0, GREEN: 1.0, ROUGH: 3.5}
FRINGE_DRAG = 1.25


@dataclass(frozen=True)
class Drill:
    """A practice stroke: where the ball lies, and on what hole."""
    hole: Hole
    ball: tuple[float, float]


@dataclass(frozen=True)
class Rules:
    course: Course = SHORT
    players: int = 1
    meter: str = "regular"
    mark: bool = True            # a mark on the meter: this reaches the cup
    pick_club: bool = True       # the player chooses the club
    wind: bool = False
    tight: bool = False          # the cup forgives less
    limit: int = 5               # strokes over par, then the hole ends
    match: bool = False          # two players count holes, not strokes
    drills: tuple[Drill, ...] = ()


@dataclass
class Player:
    x: float = 0.0
    y: float = 0.0
    strokes: int = 0
    putts: int = 0
    penalties: int = 0
    done: bool = False
    card: list[int] = field(default_factory=list)
    capped: list[int] = field(default_factory=list)      # holes not finished

    @property
    def total(self) -> int:
        return sum(self.card)


@dataclass
class Shot:
    """A stroke, known to its end from the moment it is made."""
    club: str
    lights: int
    start: tuple[float, float]
    land: tuple[float, float]            # the same as start for a putt
    bend: tuple[float, float]            # how far the wind moved it
    roll: list[tuple[float, float]]
    result: str                          # a terrain, or "cup"
    end: tuple[float, float]             # where the next stroke is played
    lipped: bool = False
    done: float = 0.0                    # seconds
    beats: int = 0
    flight_time: float = 0.0
    roll_time: float = 0.0

    def place(self) -> tuple[float, float, float]:
        """Where the ball is now: x, y and its height from 0 to 1."""
        if self.done < self.flight_time:
            part = self.done / self.flight_time
            x, y = self.over(part)
            return x, y, 4 * part * (1 - part)
        if not self.roll:
            return *self.land, 0.0
        part = 1.0 if ran_out(self.roll_time) else min(
            1.0, (self.done - self.flight_time) / self.roll_time)
        gone = 1 - (1 - part) ** 2       # it slows down
        return *self.roll[round(gone * (len(self.roll) - 1))], 0.0

    def over(self, part: float) -> tuple[float, float]:
        """The ground under the flight. The wind moves it more and more."""
        (x0, y0), (x1, y1), (bx, by) = self.start, self.land, self.bend
        return (x0 + (x1 - bx - x0) * part + bx * part ** 2,
                y0 + (y1 - by - y0) * part + by * part ** 2)


class Game(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.dice = rules, random.Random(seed)
        self.players = [Player() for _ in range(rules.players)]
        self.number = 0                      # of the hole, from 0
        self.turn = 0
        self.state = READY
        self.aim = 0                         # a lane, or degrees off the cup
        self.club = "driver"
        self.held = self.timer = 0.0
        self.shot: Shot | None = None
        self.wind = (0.0, 0.0)               # miles an hour: right, away
        self.holes_won = [0] * rules.players
        self.tries = 0
        self.tee_up()
        self.events.clear()

    # ---- what is what ----------------------------------------------------
    @property
    def player(self) -> Player:
        return self.players[self.turn]

    @property
    def practice(self) -> bool:
        return bool(self.rules.drills)

    @property
    def drill(self) -> Drill:
        return self.rules.drills[self.tries % len(self.rules.drills)]

    @property
    def hole(self) -> Hole:
        return (self.drill.hole if self.practice
                else self.rules.course.holes[self.number])

    @property
    def cap(self) -> int:
        return self.hole.par + self.rules.limit

    @property
    def lie(self) -> str:
        return self.hole.terrain(self.player.x, self.player.y)

    @property
    def may_putt(self) -> bool:
        return self.lie == GREEN or self.hole.by_the_green(
            self.player.x, self.player.y)

    @property
    def putting(self) -> bool:
        return self.club == PUTTER

    @property
    def by_lanes(self) -> bool:
        """On the short course full strokes are aimed at a lane."""
        return self.hole.lanes and not self.putting

    def distance(self, player: Player | None = None) -> float:
        player = player or self.player
        cx, cy = self.hole.cup
        return math.hypot(cx - player.x, cy - player.y)

    def to_go(self) -> float:
        """What a stroke must cover: along the lanes, or straight."""
        if self.by_lanes:
            return abs(self.hole.cup[1] - self.player.y)
        return self.distance()

    def reach(self, club: str | None = None) -> float:
        """How far a club goes from here with full power, in yards."""
        club = club or self.club
        if club == PUTTER:
            wanted = self.distance() * FEET * 1.3
            return next((r for r in PUTTS if r >= wanted), PUTTS[-1]) / FEET
        lie = LIES.get(self.lie, 1.0)
        if self.lie == SAND and club == WEDGE:
            lie = WEDGE_FROM_SAND
        return CLUBS[club][0] * lie

    def clubs(self) -> list[str]:
        """The clubs that may be used from here, longest first."""
        if self.lie == GREEN:
            return [PUTTER]
        return [club for club in CLUBS
                if (club != "driver" or self.lie == TEE)
                and (club != PUTTER or self.may_putt)]

    def best_club(self) -> str:
        """The shortest club that gets there, or else the longest."""
        if self.may_putt:
            return PUTTER
        clubs = self.clubs()
        self.club = clubs[0]                 # so that lanes are counted
        far = [c for c in clubs if self.reach(c) >= self.to_go()]
        return far[-1] if far else max(clubs, key=self.reach)

    @property
    def mark(self) -> int:
        """The light that reaches the cup, on flat ground and in no wind."""
        extra = 1.0 / FEET if self.putting else 0.0
        lights = (self.to_go() + extra) / self.reach() * LIGHTS
        lights = math.ceil(lights - 1e-9) if self.putting else round(lights)
        return max(1, min(LIGHTS, lights))

    def heading(self, aim: float | None = None) -> tuple[float, float]:
        """The way the ball would go, as x and y of length 1."""
        aim = self.aim if aim is None else aim
        x, y = self.player.x, self.player.y
        cx, cy = self.hole.cup
        if self.by_lanes:
            return 0.0, (1.0 if cy >= y else -1.0)
        angle = math.atan2(cx - x, cy - y) + math.radians(aim)
        return math.sin(angle), math.cos(angle)

    def ahead(self, yards: float, aim: float | None = None
              ) -> tuple[float, float]:
        """The place that far along the aim. A lane is crossed over to."""
        aim = self.aim if aim is None else aim
        dx, dy = self.heading(aim)
        x, y = self.player.x, self.player.y
        if self.by_lanes:
            return aim * LANE, y + dy * yards
        return x + dx * yards, y + dy * yards

    def along(self, vector: tuple[float, float]) -> tuple[float, float]:
        """A wind or a slope, as seen along the aim: onward, to the right."""
        dx, dy = self.heading()
        return (vector[0] * dx + vector[1] * dy,
                vector[0] * dy - vector[1] * dx)

    def comes_down(self, lights: int) -> float:
        """How far off the ball lands. A putt never flies: where it stops."""
        air = 1.0 if self.putting else CLUBS[self.club][1]
        return self.reach() * lights / LIGHTS * air

    def scan(self) -> list[tuple[str, int, int]]:
        """The ground where a ball lands with each number of lights.

        Returns stretches of the same ground: (terrain, first, last light).
        The wind is not in it.
        """
        parts: list[tuple[str, int, int]] = []
        for light in range(1, LIGHTS + 1):
            ground = self.hole.terrain(*self.ahead(self.comes_down(light)))
            if parts and parts[-1][0] == ground:
                parts[-1] = (ground, parts[-1][1], light)
            else:
                parts.append((ground, light, light))
        return parts

    # ---- the player's part -----------------------------------------------
    def turn_aim(self, way: int, step: int = 1) -> None:
        if self.state != READY:
            return
        most = 1 if self.by_lanes else MAX_AIM
        aim = self.aim + way * (1 if self.by_lanes else step)
        if abs(aim) > most:
            self.tell("edge")
            return
        self.aim = aim
        self.tell("aim", aim)

    def change_club(self, way: int) -> None:
        if self.state != READY:
            return
        clubs = self.clubs()
        place = clubs.index(self.club) + way
        if not self.rules.pick_club or not 0 <= place < len(clubs):
            self.tell("same club", way)
            return
        was_putter = self.putting
        self.club = clubs[place]
        if was_putter != self.putting:
            self.straight()
        self.tell("club", self.club)

    def straight(self) -> None:
        """Aim at the cup, or at the lane it is in."""
        self.aim = round(self.hole.cup[0] / LANE) if self.by_lanes else 0

    def press(self) -> None:
        if self.state == READY:
            self.state, self.held = CHARGE, 0.0
            self.tell("meter", 1)

    def lights_at(self, held: float) -> int:
        each = METER[self.rules.meter]
        return max(1, min(LIGHTS, 1 + int(held / each + 1e-6)))

    @property
    def lights(self) -> int:
        return self.lights_at(self.held) if self.state == CHARGE else 0

    def cancel(self) -> bool:
        """Do not swing after all. This is never a stroke."""
        if self.state != CHARGE:
            return False
        self.state = READY
        return True

    def release(self, delay: float = 0.0) -> None:
        """Let go. delay makes up for slow headphones."""
        if self.state == CHARGE:
            self.swing(self.lights_at(max(0.0, self.held - delay)))

    def swing(self, lights: int) -> None:
        self.shot = shot = self.work_out(lights)
        self.player.strokes += 1
        self.player.putts += self.putting
        self.state = ROLL if self.putting else FLIGHT
        self.tell("strike", shot.club, lights)

    # ---- the ball --------------------------------------------------------
    def work_out(self, lights: int) -> Shot:
        """The whole stroke. It depends on nothing but what can be known."""
        start = self.player.x, self.player.y
        total = self.reach() * lights / LIGHTS
        if self.putting:
            shot = Shot(self.club, lights, start, start, (0, 0), [], "",
                        start)
            self.roll(shot, total, putt=True)
            shot.roll_time = 0.6 + min(3.4, len(shot.roll) * STEP / 6)
            return shot
        carry = total * CLUBS[self.club][1]
        blow = carry * WIND
        bend = self.wind[0] * blow, self.wind[1] * blow
        x, y = self.ahead(carry)
        land = x + bend[0], y + bend[1]
        shot = Shot(self.club, lights, start, land, bend, [], "", land,
                    flight_time=0.8 + carry / 130)
        ground = self.hole.terrain(*land)
        if ground in (WATER, OUT, SAND):
            self.finish(shot, land, ground)
        else:
            self.roll(shot, total - carry)
            shot.roll_time = 0.3 + min(2.0, len(shot.roll) * STEP / 12)
        return shot

    def roll(self, shot: Shot, power: float, putt: bool = False) -> None:
        """Roll over the ground, a tenth of a yard at a time."""
        dx, dy = self.heading()
        x0, y0 = shot.land
        across = 0.0
        if putt:
            onward, across = self.along(self.hole.slope)
            power *= 1 + HILL * onward
        cx, cy = self.hole.cup
        near = (0.6 if self.rules.tight or not putt else 0.9) / FEET
        steps, left = 0, power
        place, ground = shot.land, self.hole.terrain(*shot.land)
        while True:
            away = math.hypot(place[0] - cx, place[1] - cy)
            if away <= near and (steps or not putt):
                feet = left * FEET
                if feet <= self.forgives(power * FEET, putt):
                    shot.roll.append((cx, cy))
                    self.finish(shot, (cx, cy), "cup")
                    return
                shot.lipped = True
            if left <= 1e-9 or ground in (WATER, OUT, SAND):
                break
            steps += 1
            gone = steps * STEP
            side = gone * math.tan(math.radians(BREAK * across)) \
                * gone / max(power, STEP)
            place = (x0 + dx * gone + dy * side, y0 + dy * gone - dx * side)
            ground = self.hole.terrain(*place)
            shot.roll.append(place)
            left -= STEP * (FRINGE_DRAG if putt and ground == FAIRWAY
                            else DRAG.get(ground, 1.0))
        self.finish(shot, place, ground)

    def forgives(self, feet: float, putt: bool) -> float:
        """How many feet too far a ball may be hit, and still drop in."""
        if not putt:
            return 1.5
        return 1 + 0.05 * feet if self.rules.tight else 2 + 0.07 * feet

    def finish(self, shot: Shot, place: tuple, ground: str) -> None:
        """How it ends, and where the next stroke is played."""
        shot.result, shot.end = ground, place
        if ground == OUT:
            shot.end = shot.start
        elif ground == WATER:
            shot.end = self.drop(shot)

    def drop(self, shot: Shot) -> tuple[float, float]:
        """The last dry place under the ball's path, two yards back."""
        track = [shot.over(i / 400) for i in range(401)] + shot.roll
        dry = 0
        for i, place in enumerate(track):
            if self.hole.terrain(*place) not in (WATER, OUT):
                dry = i
        while dry > 0 and (math.dist(track[dry], track[-1])
                           < math.dist(track[-1], shot.start)):
            dry -= 1
            if math.dist(track[dry], shot.start) < 0.5:
                return shot.start
            if (self.hole.terrain(*track[dry]) not in (WATER, OUT)
                    and self.clear(track[dry])):
                return track[dry]
        return shot.start

    def clear(self, place: tuple) -> bool:
        """No water within two yards."""
        x, y = place
        return all(self.hole.terrain(x + dx, y + dy) not in (WATER, OUT)
                   for dx in (-2, 0, 2) for dy in (-2, 0, 2))

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        if self.state == CHARGE:
            before = self.lights
            self.held += TICK
            if self.lights > before:
                self.tell("meter", self.lights)
            if self.held >= METER[self.rules.meter] * (LIGHTS + 2) - 1e-6:
                self.swing(LIGHTS)           # it does not wait for ever
        elif self.state in (FLIGHT, ROLL):
            self.move_ball()
        elif self.state == SHOW:
            self.timer -= TICK
            if ran_out(self.timer):
                self.next_stroke()

    def move_ball(self) -> None:
        shot = self.shot
        shot.done += TICK
        x, y, height = shot.place()
        beats = int(shot.done / BEAT + 1e-6)
        if beats > shot.beats:
            shot.beats = beats
            self.tell("fly" if self.state == FLIGHT else "roll",
                      round(x, 1), round(y, 1), round(height, 2))
        if self.state == FLIGHT and shot.done >= shot.flight_time - 1e-9:
            self.state = ROLL
            self.tell("land", self.hole.terrain(*shot.land))
        if self.state == ROLL and (shot.done >= shot.flight_time
                                   + shot.roll_time - 1e-9):
            self.stop_ball()

    def stop_ball(self) -> None:
        shot, player = self.shot, self.player
        player.x, player.y = shot.end
        self.state, self.timer = SHOW, PAUSE
        if shot.result in (WATER, OUT) and not self.practice:
            player.strokes += 1
            player.penalties += 1
        self.tell("stopped", shot.result, shot.lipped)
        if self.practice:
            return
        if shot.result == "cup" or player.strokes >= self.cap:
            capped = shot.result != "cup"
            player.strokes = min(player.strokes, self.cap)
            player.card.append(player.strokes)
            if capped:
                player.capped.append(self.number)
            player.done = True
            self.tell("player done", player.strokes, capped)

    # ---- whose turn it is ------------------------------------------------
    def next_stroke(self) -> None:
        self.shot = None
        if self.practice:
            self.tries += 1
            self.player.x, self.player.y = self.drill.ball
            self.get_ready()
            self.tell("next")
            return
        waiting = [p for p in self.players if not p.done]
        if not waiting:
            self.count_holes()
            last = self.number == len(self.rules.course.holes) - 1
            self.state = OVER if last else HOLE_OVER
            self.tell("game over" if last else "hole over")
            return
        # The one farthest from the cup plays. From the tee, in order.
        self.turn = self.players.index(max(waiting, key=self.distance))
        self.get_ready()
        self.tell("next")

    def count_holes(self) -> None:
        scores = [p.card[-1] for p in self.players]
        if scores.count(min(scores)) == 1:
            self.holes_won[scores.index(min(scores))] += 1

    def go_on(self) -> None:
        """To the next tee."""
        if self.state == HOLE_OVER:
            self.number += 1
            self.tee_up()

    def tee_up(self) -> None:
        for player in self.players:
            player.x, player.y = (self.drill.ball if self.practice
                                  else (0.0, 0.0))
            player.strokes, player.done = 0, False
        self.turn = 0
        self.wind = (0.0, 0.0)
        if self.rules.wind:
            speed = self.dice.choice((0, 5, 5, 10, 10, 15))
            angle = self.dice.randrange(8) * math.pi / 4
            self.wind = (round(speed * math.sin(angle), 1),
                         round(speed * math.cos(angle), 1))
        self.get_ready()
        self.tell("tee")

    def get_ready(self) -> None:
        self.state = READY
        self.club = self.best_club()
        self.straight()

    def leaders(self) -> list[int]:
        """The players in front: fewest strokes, or most holes won."""
        points = ([-won for won in self.holes_won] if self.rules.match
                  else [p.total for p in self.players])
        return [i for i, p in enumerate(points) if p == min(points)]


def score_name(strokes: int, par: int) -> str:
    if strokes == 1:
        return "hole in one"
    names = {-3: "albatross", -2: "eagle", -1: "birdie", 0: "par",
             1: "bogey", 2: "double bogey", 3: "triple bogey"}
    over = strokes - par
    return names.get(over, f"{abs(over)} {'over' if over > 0 else 'under'} "
                     "par")


def to_par(over: int) -> str:
    if not over:
        return "even par"
    return f"{abs(over)} {'over' if over > 0 else 'under'} par"


def putt(feet: float, slope: tuple = (0, 0), side: float = 0) -> Drill:
    """A practice putt. side is how far left or right the ball starts."""
    hole = Hole("Putting green", 2, (0, 200), (0, 195, 30),
                RANGE.path, RANGE.width, (), slope, RANGE.edges)
    return Drill(hole, (side / FEET, 200 - feet / FEET))
