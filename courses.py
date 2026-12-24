"""The golf courses of LED Golf: numbers only, all designed for this game.

Everything is in yards. y goes from the tee, at 0, toward the green. x goes
from left (below 0) to right. A trap is (kind, left, right, near, far).
"""
from dataclasses import dataclass, field

TEE, FAIRWAY, ROUGH = "tee", "fairway", "rough"
SAND, WATER, GREEN, OUT = "sand", "water", "green", "out of bounds"
LANE = 20                                    # the lanes of the short course
LANE_X = {"L": -LANE, "M": 0, "R": LANE}


@dataclass(frozen=True)
class Hole:
    name: str
    par: int
    cup: tuple[float, float]
    green: tuple[float, float, float]        # its middle and its radius
    path: tuple[tuple[float, float], ...]    # the middle of the fairway: x, y
    width: float                             # of the fairway
    traps: tuple[tuple, ...]
    slope: tuple[int, int] = (0, 0)          # downhill to the right, and away
    edges: tuple[float, float] = (-40, 40)   # out of bounds beyond these
    lanes: bool = False

    @property
    def length(self) -> int:
        return round(self.cup[1])

    def middle(self, y: float) -> float:
        """The middle of the fairway, this far from the tee."""
        path = self.path
        if y <= path[0][1]:
            return path[0][0]
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            if y <= y1:
                return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        return path[-1][0]

    def terrain(self, x: float, y: float) -> str:
        left, right = self.edges
        if not left <= x <= right or not -15 <= y <= self.cup[1] + 45:
            return OUT
        gx, gy, radius = self.green
        if (x - gx) ** 2 + (y - gy) ** 2 <= radius ** 2:
            return GREEN
        for kind, x0, x1, y0, y1 in self.traps:
            if x0 <= x <= x1 and y0 <= y <= y1:
                return kind
        if abs(x) <= 4 and abs(y) <= 4:
            return TEE
        if y <= gy + radius + 4 and abs(x - self.middle(y)) <= self.width / 2:
            return FAIRWAY
        return ROUGH

    def by_the_green(self, x: float, y: float) -> bool:
        """The fringe: short grass from which you may putt."""
        gx, gy, radius = self.green
        return (self.terrain(x, y) == FAIRWAY
                and (x - gx) ** 2 + (y - gy) ** 2 <= (radius + 4) ** 2)


@dataclass(frozen=True)
class Course:
    name: str
    holes: tuple[Hole, ...] = field(repr=False)

    @property
    def par(self) -> int:
        return sum(hole.par for hole in self.holes)


# ---- nine holes with three lanes -----------------------------------------
def lane_hole(name, par, length, lane, cup, traps, more=(), slope=(0, 0)):
    """A straight hole for the short course, plain and for the challenge.

    cup is where the cup is from the middle of the green. A trap is (kind,
    lanes, near, far); each lane is 20 yards wide. The challenge has more
    traps and the full slope.
    """
    def build(traps, slope):
        spots = tuple(
            (kind, LANE_X[each] - LANE / 2, LANE_X[each] + LANE / 2, y0, y1)
            for kind, lanes, y0, y1 in traps for each in lanes)
        x = LANE_X[lane]
        return Hole(name, par, (x + cup[0], length + cup[1]),
                    (x, length, 11),
                    ((0, 0), (0, length)), 3 * LANE, spots, slope,
                    lanes=True)
    gentle = tuple(max(-1, min(1, s)) for s in slope)
    return build(traps, gentle), build((*traps, *more), slope)


NINE = [
    lane_hole("First Light", 4, 300, "M", (4, 2),
              ((SAND, "L", 225, 250), (ROUGH, "R", 150, 200)),
              ((SAND, "M", 230, 250),)),
    lane_hole("Little Pond", 3, 140, "R", (-5, 0),
              ((WATER, "M", 60, 105), (SAND, "M", 125, 150)),
              ((WATER, "L", 100, 150),), (1, 0)),
    lane_hole("Two Ways", 4, 340, "L", (3, -4),
              ((WATER, "MR", 170, 215), (ROUGH, "L", 100, 140)),
              ((SAND, "L", 200, 225), (SAND, "M", 325, 350)), (0, 1)),
    lane_hole("The Ditch", 5, 450, "M", (-4, 3),
              ((WATER, "LMR", 230, 262), (ROUGH, "L", 100, 180)),
              ((SAND, "R", 425, 460), (SAND, "L", 435, 460)), (-1, 0)),
    lane_hole("Sandy Middle", 4, 280, "R", (5, 2),
              ((SAND, "M", 180, 230), (WATER, "L", 200, 285)),
              ((ROUGH, "R", 190, 240),), (2, 0)),
    lane_hole("Over the Creek", 3, 110, "L", (-3, -3),
              ((WATER, "LMR", 40, 72), (SAND, "M", 95, 120)),
              ((SAND, "L", 78, 92),), (0, -2)),
    lane_hole("Long Lake", 4, 370, "M", (6, 0),
              ((WATER, "L", 150, 260), (SAND, "R", 200, 245)),
              ((SAND, "LR", 355, 382),), (-1, 1)),
    lane_hole("The Long One", 5, 480, "R", (-4, -4),
              ((WATER, "MR", 200, 235), (WATER, "LM", 445, 495)),
              ((SAND, "L", 225, 260), (ROUGH, "MR", 300, 340)), (1, -1)),
    lane_hole("Home", 4, 320, "M", (3, 5),
              ((WATER, "LMR", 255, 288), (SAND, "R", 190, 225)),
              ((SAND, "L", 190, 225),), (-2, 1))]
SHORT = Course("Nine Lights", tuple(plain for plain, _ in NINE))
SHORT_HARD = Course("Nine Lights, challenge", tuple(h for _, h in NINE))


# ---- eighteen holes --------------------------------------------------------
def hole(name, par, green, cup, path, width, traps, slope):
    """green is x, y and radius. cup is where the cup is from its middle."""
    gx, gy, _ = green
    xs = [x for x, _ in path] + [gx]
    edges = (min(xs) - 60, max(xs) + 60)
    return Hole(name, par, (gx + cup[0], gy + cup[1]), green,
                ((0, 0), *path, (gx, gy)), width, tuple(traps), slope, edges)


LONG = Course("Seventies Park", (
    hole("Power On", 4, (0, 350, 13), (3, -2), ((0, 200),), 36,
         [(SAND, 18, 34, 205, 235), (SAND, -26, -13, 330, 352)], (1, 0)),
    hole("Gentle Bend", 4, (45, 370, 13), (-4, 0), ((0, 200), (30, 280)), 34,
         [(ROUGH, 17, 50, 120, 200), (SAND, -40, -20, 215, 250),
          (SAND, 60, 74, 355, 380)], (-1, 1)),
    hole("Pocket", 3, (0, 150, 12), (0, 3), ((0, 60),), 26,
         [(SAND, -26, -12, 140, 165), (SAND, 12, 26, 140, 160)], (0, -1)),
    hole("Riverside", 5, (-40, 490, 13), (2, 4), ((0, 220), (-20, 360)), 36,
         [(WATER, 22, 60, 120, 380), (SAND, -62, -53, 480, 505)], (2, 0)),
    hole("Crossing", 4, (0, 360, 13), (-5, 0), ((0, 200),), 36,
         [(WATER, -60, 60, 235, 265), (SAND, 13, 26, 345, 370)], (0, 1)),
    hole("Left Turn", 4, (-60, 380, 12), (0, -4), ((0, 210), (-40, 310)), 34,
         [(SAND, 5, 24, 235, 265), (WATER, -90, -45, 180, 270)], (1, 1)),
    hole("Island Hop", 3, (0, 165, 13), (0, 0), ((0, 30),), 24,
         [(WATER, -60, 60, 70, 142), (SAND, -26, -13, 155, 180)], (-1, 0)),
    hole("Stairway", 4, (20, 400, 13), (4, 4), ((0, 180), (15, 300)), 34,
         [(SAND, -34, -17, 190, 230), (SAND, 34, 50, 385, 410)], (0, -2)),
    hole("Half Time", 5, (30, 480, 14), (-5, -3), ((0, 200), (-15, 330)), 36,
         [(WATER, -60, 90, 375, 402), (SAND, 18, 36, 200, 240)], (-1, -1)),
    hole("Fresh Start", 4, (0, 330, 12), (0, 5), ((0, 160),), 32,
         [(SAND, -10, 10, 215, 240), (SAND, 12, 26, 320, 342)], (2, 0)),
    hole("The Hook", 4, (70, 360, 13), (-3, 3), ((0, 190), (35, 270)), 34,
         [(ROUGH, 20, 60, 100, 200), (WATER, 50, 95, 215, 320),
          (SAND, -36, -18, 200, 240)], (-1, 0)),
    hole("Whisper", 3, (10, 130, 11), (3, 0), ((0, 50),), 24,
         [(WATER, 24, 60, 90, 160), (SAND, -14, -2, 122, 145)], (1, -1)),
    hole("Big Country", 5, (0, 510, 14), (0, -6), ((20, 230), (20, 380)), 38,
         [(SAND, -16, 0, 220, 260), (SAND, 40, 56, 330, 370),
          (SAND, -28, -14, 495, 520)], (0, 2)),
    hole("Narrow Gate", 4, (-10, 390, 13), (5, 0), ((0, 200), (0, 300)), 28,
         [(WATER, -55, -17, 180, 250), (WATER, 17, 55, 180, 250)], (-2, 0)),
    hole("Sand Box", 4, (15, 340, 13), (-4, -4), ((0, 200),), 34,
         [(SAND, -17, 17, 205, 235), (SAND, 28, 42, 325, 355),
          (SAND, -12, 1, 330, 350)], (1, 1)),
    hole("Long Shadow", 3, (-15, 185, 14), (0, 0), ((0, 80),), 28,
         [(SAND, 0, 14, 175, 200), (WATER, -60, -32, 130, 215)], (0, 1)),
    hole("Last Climb", 5, (-30, 500, 13), (4, 0), ((0, 220), (25, 350)), 36,
         [(WATER, -80, 0, 270, 345), (SAND, -16, -4, 485, 510)], (-1, -2)),
    hole("Lights Out", 4, (0, 410, 14), (0, 3), ((-10, 220), (-10, 320)), 34,
         [(WATER, 10, 60, 200, 290), (WATER, -60, 60, 350, 378)], (2, 1))))

# A straight and empty field for practice.
RANGE = Hole("Practice range", 4, (0, 200), (0, 200, 14), ((0, 0), (0, 400)),
             80, (), edges=(-150, 150))
