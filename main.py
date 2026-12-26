"""LED Golf, for blind and sighted players. Run: uv run main.py"""
import datetime
import math
import random

import pygame

import handheld
import shell
from courses import (GREEN, LANE, LONG, OUT, RANGE, ROUGH, SAND, SHORT,
                     SHORT_HARD, WATER, Course)
from game import (BREAK, CHARGE, CLUBS, FEET, FLIGHT, HOLE_OVER, LIGHTS, OVER,
                  READY, ROLL, SHOW, Drill, Game, Rules, putt, score_name,
                  to_par)
from original import (DRILLS, KIND, MORE, ORIGINAL, SPEED_OPTION,
                      OriginalFirst, lessons, newer, or_original)
from picture import Links
from shell import LEARN, ON_OFF, QUIZ, VOLUMES, Shell, plural

DELAYS = ("none", "50", "100", "150", "200", "250", "300")
LANES = {-1: "left lane", 0: "middle lane", 1: "right lane"}
WIDE = 45.0                  # degrees off the cup that sound fully sideways
CLUB_NAMES = tuple(CLUBS)
GROUNDS = ("fairway", ROUGH, SAND, WATER, GREEN, OUT)

HELP = [
    "Get the ball from the tee into the cup with as few strokes as you can. "
    "Nothing hurries you between strokes. Ask, aim and think for as long as "
    "you like.",
    "Aim with Left and Right Arrow. On the short course you choose one of "
    "three lanes. On the long course and on every green you turn the aim by "
    "degrees, away from the cup. A bell means straight at the cup, or at "
    "its lane.",
    "Hold the Space bar. The power climbs through 20 lights, and every fifth "
    "one sounds stronger. Let go to swing. Twice as many lights go twice as "
    "far. Escape stops a swing that you do not want.",
    "In most games one light has a bell in it. That much power just reaches "
    "the cup, on flat ground and without wind. It says nothing about what "
    "lies on the way.",
    "Press B to scan along the aim. You hear what the ball lands on with each "
    "number of lights: fairway, rough, sand, water or green. Then you hear "
    "it in words. After it lands, the ball rolls on a little.",
    "Water and out of bounds cost one more stroke. From water you go on at "
    "the last dry place, and from out of bounds where you were. Flying over "
    "water is fine. Rough and sand make the next stroke shorter.",
    "On the green, distances are in feet, and the putter fits its power to "
    "the distance. The ball must get to the cup, but not too fast, or it "
    "runs over. If the green slopes, the ball bends downhill. Press W for "
    "the slope, and aim to the higher side.",
    "The game hands you a club that gets there. Up and Down Arrow choose "
    "another one. A longer club goes farther for each light. On the long "
    "course, wind moves the ball while it flies.",
    "To ask: H for the hole, L for your lie, D for the cup, C for the club, "
    "B for the scan, W for wind and slope, S for the score, Tab for the "
    "score card, G for everything. Backspace says the last message again. "
    "F1 tells you what to do now.",
]
GUIDE = [
    "Start with Learn the sounds. Then play the Guided first hole. It tells "
    "you what to do before every stroke.",
    "In Swings, there is an empty field and a target. Let go on the bell. "
    "The game tells you how many yards you were off.",
    "In Aiming, the hole is straight but the ball lies to one side, in the "
    "rough or behind a trap. Use the scan to find a good way.",
    "In Flat putts, only the power matters. In Sloped putts, press W first. "
    "Aim about two degrees to the high side for each 1 of slope.",
    "In Trouble, you play from sand and rough and over water. Let go two "
    "lights early or late now and then, and hear what it does.",
    "If you always seem late, your headphones may add a delay. Wireless ones "
    "often do. Set it under Sound delay in Settings.",
]


def number(value):
    """A number without a useless .0"""
    return f"{value:.1f}".rstrip("0").rstrip(".")


def side_words(value, left="left", right="right"):
    return left if value < 0 else right


def listed(texts):
    return " and ".join(texts) if len(texts) < 3 else (
        ", ".join(texts[:-1]) + " and " + texts[-1])


def swings():
    return tuple(Drill(RANGE, (0, 200 - far)) for far in (60, 100, 150, 180))


def aims():
    holes = LONG.holes
    return (Drill(holes[1], (0, 150)), Drill(holes[5], (-5, 215)),
            Drill(holes[10], (0, 190)), Drill(holes[8], (20, 300)),
            Drill(holes[13], (14, 270)))


def trouble():
    holes = LONG.holes
    return (Drill(holes[6], (0, 40)), Drill(holes[2], (18, 150)),
            Drill(holes[4], (0, 215)), Drill(holes[0], (-22, 300)),
            Drill(holes[14], (-6, 335)), Drill(holes[17], (0, 320)))


def daily_course(day):
    """Nine holes of the long course, chosen by the date."""
    dice = random.Random(day.toordinal())
    return Course("Daily challenge", tuple(dice.sample(LONG.holes, 9)))


class App(OriginalFirst, Shell):
    NAME = "LED Golf"
    VERSION = "1.1.0"                    # keep the same as pyproject.toml
    CHANNELS = {
        "aim": "Aim and power volume", "ball": "Ball volume",
        "ground": "Ground volume", "arcade": "Score volume"}
    ALWAYS = ("arcade",)       # what the original sounds like
    VOLUME_LINES = ("Aim and power volume", "Ball volume", "Ground volume",
                    "Score volume")
    HANDHELD = handheld.Handheld
    KINDS = {ORIGINAL: "",
             "new, nine holes": "Nine holes",
             "new, nine holes, challenge": "Nine holes, challenge",
             "new, eighteen holes": "Eighteen holes",
             "new, daily challenge": "Daily challenge",
             "new, two players": "Two players",
             "new, custom": "Start the custom round"}
    AGAIN = ("Start this round again",)
    OPTIONS = {
        KIND: (tuple(KINDS), ORIGINAL), **SPEED_OPTION,
        **handheld.OPTIONS,
        "Course": (("nine holes", "nine holes, challenge",
                    "eighteen holes"), "nine holes"),
        "Players": (("1", "2", "3", "4"), "1"),
        "Power climbs": (("slow", "regular", "fast"), "regular"),
        "Bell at the cup's power": (ON_OFF, "on"),
        "Choose clubs": (("myself", "for me"), "myself"),
        "Wind": (ON_OFF, "off"),
        "A hole ends at": (("3 over par", "5 over par", "10 over par"),
                           "5 over par"),
        "Two players count": (("strokes", "holes won"), "strokes"),
        "Sound delay": (DELAYS, "none"),
        "Aim and power volume": (VOLUMES, "80"),
        "Ball volume": (VOLUMES, "80"),
        "Ground volume": (VOLUMES, "80"),
        "Score volume": (VOLUMES, "80")}
    PAGES = {
        "Main menu": ["Play", "Options", "High scores", "Settings", "Help"],
        "Options": [KIND, *SPEED_OPTION, *handheld.OPTIONS, MORE, DRILLS],
        MORE: [
            "Course", "Players", "Power climbs", "Bell at the cup's power",
            "Choose clubs", "Wind", "A hole ends at", "Two players count"],
        DRILLS: [
            "Guided first hole", "Swings", "Aiming", "Flat putts",
            "Sloped putts", "Trouble", "Practice guide"],
        "Settings": ["Sound delay"],
        "Help": [
            LEARN, QUIZ, "How to play", "How to play the new kinds",
            "Full help page", "About"],
        "Game menu": ["Go on with the game", "Start this round again",
                      "Settings", "Help", "Leave the game"]}
    TEXTS = {
        "How to play": handheld.HELP, "How to play the new kinds": HELP,
        "Practice guide": GUIDE,
        "About": [f"{NAME}, version {VERSION}. It plays like the LED golf "
                  "game by Bandai, which Tandy sold as Championship "
                  "Electronic Golf, made again from a video, and has "
                  "newer courses too. It is fan-made and is not connected "
                  "with its makers. The source code is at "
                  "github.com/krperry/led-golf."]}
    RECORDS = {
        **handheld.RECORDS,
        "nine": "Nine holes: {} strokes",
        "nine hard": "Nine holes, challenge: {} strokes",
        "eighteen": "Eighteen holes: {} strokes"}
    HINT = ("Arrows: aim, club   Hold Space: power   H: hole   B: scan   "
            "D: cup   W: slope   S: score   F1: help")
    game: Game | None

    def __init__(self, **more):
        self.later: list[list] = []      # [seconds left, how to play]
        self.result = ""                 # joined to the next message
        self.record = ""
        self.guided = False
        self.restart = (Rules(), "", "", False)
        super().__init__(panel=Links, **more)

    # ---- starting --------------------------------------------------------
    def newer_actions(self):
        c = self.chosen

        def drill(words, *drills):
            return lambda: self.start(Rules(
                meter=c["Power climbs"], drills=drills), words)
        today = datetime.date.today()
        return {
            "Nine holes": lambda: self.start(Rules(), "", "nine"),
            "Nine holes, challenge": lambda: self.start(
                Rules(SHORT_HARD, meter="fast", mark=False, tight=True),
                "Challenge. ", "nine hard"),
            "Eighteen holes": lambda: self.start(
                Rules(LONG, wind=True), "", "eighteen"),
            "Daily challenge": lambda: self.start(
                Rules(daily_course(today), mark=False, wind=True),
                f"Daily challenge for {today:%B} {today.day}. ",
                seed=today.toordinal()),
            "Two players": lambda: self.start(Rules(players=2),
                                              "Two players. "),
            "Start the custom round": lambda: self.start(Rules(
                {"nine holes": SHORT, "nine holes, challenge": SHORT_HARD,
                 "eighteen holes": LONG}[c["Course"]], int(c["Players"]),
                c["Power climbs"], c["Bell at the cup's power"] == "on",
                c["Choose clubs"] == "myself", c["Wind"] == "on",
                c["Course"] == "nine holes, challenge",
                int(c["A hole ends at"].split()[0]),
                c["Two players count"] == "holes won"
                and c["Players"] == "2"), "Custom round. "),
            "Guided first hole": lambda: self.start(
                Rules(Course("Guided hole", SHORT.holes[:1]), meter="slow"),
                "Guided hole. ", guided=True),
            "Swings": drill("Swings. ", *swings()),
            "Aiming": drill("Aiming. ", *aims()),
            "Flat putts": drill("Flat putts. ", *map(putt, (
                6, 12, 20, 35, 60, 9))),
            "Sloped putts": drill(
                "Sloped putts. ", putt(10, (1, 0)), putt(15, (-1, 0)),
                putt(20, (2, 0)), putt(15, (0, 2)), putt(30, (-1, -1)),
                putt(12, (-2, 1), 6)),
            "Trouble": drill("Trouble. ", *trouble()),
            "Start this round again": lambda: self.start(
                *self.restart[:3], guided=self.restart[3])}

    @newer
    def start(self, rules, words="", record="", guided=False, seed=None):
        self.restart = (rules, words, record, guided)
        self.record, self.result, self.later = record, "", []
        self.guided = guided
        self.game = Game(rules, self.rng.randrange(10 ** 9) if seed is None
                         else seed)
        self.begin(words + self.tee_text())

    def try_newer(self):
        self.start(Rules(), seed=1)
        self.game.swing(17)

    def keep_record(self, name, value):
        """In golf the lower score is the better one."""
        if name in self.records and value >= self.records[name]:
            return ""
        self.records[name] = value
        shell.save(self.folder / "scores.json", self.records)
        return " A new best score!"

    # ---- left and right --------------------------------------------------
    def play_side(self, group, name, side, *details, first=()):
        """A side is pan in stereo, and always the note itself.

        So mono needs no ticks here, which would be too slow for the ball.
        """
        side = round(max(-1.0, min(1.0, side)), 2)
        self.play(group, name, *first, side, *details,
                  side=0 if self.mono else side, reach=1)

    def side_of(self, x, y):
        """How far a place is to one side of the way to the cup, -1 to 1."""
        g = self.game
        x0, y0 = (g.shot.start if g.shot else (g.player.x, g.player.y))
        cx, cy = g.hole.cup
        far = math.hypot(cx - x0, cy - y0) or 1.0
        off = ((x - x0) * (cy - y0) - (y - y0) * (cx - x0)) / far
        return off / (1.5 if g.putting else 30)

    def aim_side(self):
        g = self.game
        if g.by_lanes:
            return (g.aim - self.cup_lane()) / 2
        return g.aim / (12 if g.putting else WIDE)

    def cup_lane(self):
        return round(self.game.hole.cup[0] / LANE)

    # ---- keys ------------------------------------------------------------
    def key(self, key):
        if (key == pygame.K_ESCAPE and self.page == "game" and self.game
                and self.game.cancel()):
            self.play("aim", "canceled")
            self.say("No swing.")
            return
        super().key(key)

    @or_original
    def game_key(self, key):
        g = self.game
        ask = {pygame.K_h: self.hole_text, pygame.K_l: self.lie_text,
               pygame.K_c: self.club_text, pygame.K_w: self.weather_text,
               pygame.K_s: self.score_text, pygame.K_TAB: self.card_text,
               pygame.K_g: self.everything_text}
        if key in ask:
            self.say(ask[key]())
        elif key == pygame.K_d:
            self.show_cup()
        elif key == pygame.K_b:
            self.show_scan()
        elif g.state == OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.leave_game()
        elif g.state == HOLE_OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                g.go_on()
        elif key in (pygame.K_LEFT, pygame.K_RIGHT):
            fine = g.putting or pygame.key.get_mods() & pygame.KMOD_SHIFT
            g.turn_aim(1 if key == pygame.K_RIGHT else -1, 1 if fine else 3)
        elif key in (pygame.K_UP, pygame.K_DOWN):
            g.change_club(-1 if key == pygame.K_UP else 1)
        elif key == pygame.K_SPACE and g.state == READY:
            self.be_quiet()
            self.later = []
            g.press()
        self.show_events()

    @or_original
    def game_key_up(self, key):
        if key == pygame.K_SPACE:
            self.game.release(self.delay)
        self.show_events()

    @or_original
    def let_go(self):
        """A swing that has begun is taken back. It is no stroke."""
        self.later = []
        if self.game:
            self.game.cancel()

    # ---- time ------------------------------------------------------------
    @or_original
    def busy(self):
        return self.game is not None and self.game.state in (
            CHARGE, FLIGHT, ROLL, SHOW)

    @or_original
    def advance(self, seconds):
        for item in list(self.later):
            item[0] -= seconds
            if item[0] <= 0 and item in self.later:
                self.later.remove(item)
                group, name, side, *details = item[1]
                self.play_side(group, name, side, first=details)
        self.game.update(seconds)
        self.show_events()

    # ---- what happened ---------------------------------------------------
    @or_original
    def show_events(self):
        for kind, *details in self.game.take_events() if self.game else ():
            getattr(self, "on_" + kind.replace(" ", "_"))(*details)

    def on_edge(self):
        self.play("aim", "edge")

    def on_aim(self, aim):
        self.later = []
        self.play_side("aim", "aim", self.aim_side())
        self.say(self.aim_text())

    def on_club(self, club):
        self.later = []
        self.play("aim", "club", CLUB_NAMES.index(club))
        self.say(self.club_text())

    def on_same_club(self, way):
        """There is no other club that way. Say so, and which one it is."""
        self.later = []
        self.play("aim", "edge")
        g = self.game
        if not g.rules.pick_club:
            why = "In this round the game chooses the club."
        elif len(g.clubs()) == 1:
            why = "This is the only club here."
        else:
            why = f"There is no {'longer' if way < 0 else 'shorter'} club."
        self.say(f"{why} {self.club_text()}")

    def on_meter(self, light):
        g = self.game
        self.play("aim", "meter", light, g.rules.mark and light == g.mark)

    def on_strike(self, club, lights):
        self.play("ball", "strike", club)
        off = lights - self.game.mark
        self.message = f"{plural(lights, 'light')}."
        self.result = ""
        if (self.game.practice or self.guided) and self.game.rules.mark:
            self.result = f"{plural(lights, 'light')}" + (
                ", just at the bell. " if not off else
                f", {abs(off)} {'past' if off > 0 else 'before'} the bell. ")

    def on_fly(self, x, y, height):
        self.play_side("ball", "fly", self.side_of(x, y), round(height, 1))

    def on_roll(self, x, y, height):
        self.play_side("ball", "roll", self.side_of(x, y))

    def on_land(self, ground):
        self.play("ground", "land", ground)

    def on_stopped(self, result, lipped):
        g = self.game
        if result == "cup":
            self.play("ground", "holed")
            self.result += "In the cup! "
            return
        if lipped:
            self.play("ground", "lip")
            self.result += "It ran over the cup. "
        elif g.shot.roll and result in (WATER, SAND, OUT):
            self.play("ground", "land", result)
        penalty = "" if g.practice else " One more stroke."
        words = {WATER: f"In the water.{penalty} You play from the last dry "
                        "place. ",
                 OUT: f"Out of bounds.{penalty} You play from where you "
                      "were. ", SAND: "In the sand. ", ROUGH: "In the "
                 "rough. ", GREEN: "On the green. "}
        if not g.putting or result != GREEN:
            self.result += words.get(result, "On the fairway. ")
        if g.practice or g.putting:
            self.result += self.miss_text()

    def miss_text(self):
        """How far the ball stopped from the cup, and why."""
        shot, (cx, cy) = self.game.shot, self.game.hole.cup
        x, y = shot.roll[-1] if shot.roll else shot.land
        dx, dy = cx - shot.start[0], cy - shot.start[1]
        far = math.hypot(dx, dy) or 1.0
        long = ((x - cx) * dx + (y - cy) * dy) / far
        wide = ((x - cx) * dy - (y - cy) * dx) / far
        unit, times = ("foot", FEET) if self.game.putting else ("yard", 1)
        texts = []
        for value, low, high in ((long, "short", "long"),
                                 (wide, "left", "right")):
            count = round(abs(value) * times)
            if count:
                name = {"foot": "feet"}.get(unit, unit + "s")
                texts.append(f"{count} {unit if count == 1 else name} "
                             f"{side_words(value, low, high)}")
        return f"{' and '.join(texts).capitalize()}. " if texts else (
            "Right beside the cup. ")

    def on_player_done(self, strokes, capped):
        par = self.game.hole.par
        self.play("arcade", "capped" if capped else "good_hole"
                  if strokes <= par else "plain_hole")
        self.result += (f"The hole ends at the limit of {strokes}. "
                        if capped else
                        f"{score_name(strokes, par).capitalize()}, "
                        f"{plural(strokes, 'stroke')}. ")

    def on_next(self):
        self.announce(0.1, self.result + self.turn_text(), needed=True)
        self.result = ""

    def on_hole_over(self):
        text = self.result + self.standing_text()
        self.announce(0.1, f"{text} Press Space for the next hole.",
                      needed=True)
        self.result = ""

    def on_tee(self):
        self.play("arcade", "tee")
        self.announce(0.5, self.tee_text(), needed=True)

    def on_game_over(self):
        self.play("arcade", "over")
        g, extra = self.game, ""
        if len(g.players) > 1:
            best = [f"{i + 1}" for i in g.leaders()]
            text = (f"Player {best[0]} wins! " if len(best) == 1 else
                    f"A tie between players {listed(best)}. ")
        else:
            text = ""
            if self.record:
                extra = self.keep_record(self.record, g.player.total)
        self.announce(1.4, f"{self.result}The round is over. {text}"
                      f"{self.standing_text()}{extra} Press Enter for the "
                      "menu.", needed=True)

    # ---- asking ----------------------------------------------------------
    def show_cup(self):
        """Bells on the side of the cup: more of them when it is near."""
        g = self.game
        text = self.cup_text()
        if self.busy() or not self.indicators:
            self.say(text)
            return
        self.later = []
        # The cup, as heard from where the aim points.
        side = -self.aim_side()
        far = g.distance() * (12 if g.putting else 1)
        near = 5 - sum(far > limit for limit in (60, 120, 200, 300))
        self.play_side("aim", "cup", side, near)
        self.pending.clear()
        self.say_later(0.45 + near * 0.12, text)

    def show_scan(self):
        """The ground along the aim: a sound for each light, then words."""
        g = self.game
        text = self.scan_text()
        if g.state != READY or not self.indicators:
            self.say(text)
            return
        self.later, wait = [], 0.0
        for ground, first, last in g.scan():
            for light in range(first, last + 1):
                self.later.append([wait, (
                    "ground", "ground", light / 10 - 1, ground)])
                wait += 0.11 if light % 5 else 0.2
        self.pending.clear()
        self.hush()
        self.say_later(wait + 0.15, text)

    # ---- words -----------------------------------------------------------
    def far_text(self, yards):
        if self.game.putting:
            feet = max(1, round(yards * FEET))
            return f"{feet} {'foot' if feet == 1 else 'feet'}"
        return plural(max(1, round(yards)), "yard")

    def aim_text(self, short=False):
        g = self.game
        if g.by_lanes:
            here = " The cup is there." if g.aim == self.cup_lane() else ""
            return f"{LANES[g.aim].capitalize()}.{'' if short else here}"
        if not g.aim:
            return "Straight at the cup."
        return (f"{plural(abs(g.aim), 'degree')} {side_words(g.aim)} of the "
                "cup.")

    def cup_text(self):
        """Where the cup is, and how much power would reach it."""
        g = self.game
        where = f"The cup is {self.far_text(g.distance())} away"
        if g.by_lanes:
            where += f", in the {LANES[self.cup_lane()]}"
            if g.hole.cup[1] < g.player.y:
                where += ", behind you"
        each = g.reach() / LIGHTS
        need = g.to_go() / each
        power = (f"That is {number(need)} lights." if need <= LIGHTS else
                 "That is farther than this club goes.")
        return f"{where}. {power} Your aim: {self.aim_text(True).lower()}"

    def club_text(self):
        g = self.game
        each = self.game.reach() / LIGHTS * (FEET if g.putting else 1)
        unit = "feet" if g.putting else "yards"
        if g.putting:
            reach = f"{round(g.reach() * FEET)} feet"
        else:
            reach = f"{round(g.reach())} yards"
        return (f"{g.club.capitalize()}, up to {reach} from here. Each "
                f"light is {number(each)} {unit}.")

    def lie_text(self):
        g = self.game
        lie = {"tee": "On the tee.", GREEN: "On the green.",
               ROUGH: "In the rough. Clubs go three quarters as far.",
               SAND: "In the sand. Clubs go half as far, but the wedge "
                     "loses only a fifth."}.get(g.lie, "On the fairway.")
        if g.lie == "fairway" and g.may_putt:
            lie = "Beside the green, on short grass. You may putt."
        if g.hole.lanes and g.lie not in (GREEN,):
            lane = max(-1, min(1, round(g.player.x / LANE)))
            lie += f" You are in the {LANES[lane]}."
        return lie

    def weather_text(self):
        """Wind and slope, both as felt along the aim."""
        g, texts = self.game, []
        if g.rules.wind and not g.putting:
            onward, right = g.along(g.wind)
            parts = []
            if abs(right) >= 0.5:
                parts.append(f"{round(abs(right))} from the "
                             f"{side_words(-right)}")
            if abs(onward) >= 0.5:
                parts.append(f"{round(abs(onward))} "
                             f"{side_words(onward, 'against', 'behind')} "
                             "you")
            texts.append(f"Wind: {listed(parts)}." if parts else "No wind.")
            drift = right * 0.6
            if abs(drift) >= 0.5:
                texts.append(f"It moves the ball {number(abs(drift))} yards "
                             f"{side_words(drift)} in every 100.")
        onward, right = g.along(g.hole.slope)
        where = "" if g.putting else "The green "
        parts = []
        if abs(right) >= 0.05:
            parts.append(f"falls to the {side_words(right)} "
                         f"{number(abs(right))}")
        if abs(onward) >= 0.05:
            parts.append(f"goes {side_words(onward, 'up', 'down')}hill "
                         f"{number(abs(onward))}")
        if not parts:
            texts.append(f"{where}is flat." if where else "Flat.")
        else:
            text = f"{where}{listed(parts)}."
            texts.append(text[0].upper() + text[1:])
            if g.putting and abs(right) >= 0.05:
                texts.append(f"The ball bends about "
                             f"{number(abs(right) * BREAK)} "
                             f"{side_words(right)}.")
        if not g.rules.wind and not g.putting:
            texts.insert(0, "No wind.")
        return " ".join(texts)

    def scan_text(self):
        g = self.game
        times = FEET if g.putting else 1
        texts = []
        for ground, first, last in g.scan():
            lights = (f"light {first}" if first == last
                      else f"lights {first} to {last}")
            near, far = (round(g.comes_down(light) * times)
                         for light in (first, last))
            texts.append(f"{ground.capitalize()}: {lights}, {near}"
                         + (f" to {far}." if far != near else "."))
        return f"{self.aim_text(True)} " + " ".join(texts)

    def hole_text(self):
        """The hole as it lies in front of the ball."""
        g, hole = self.game, self.game.hole
        texts = [] if g.practice else [
            f"Hole {g.number + 1}, {hole.name}. Par {hole.par}, "
            f"{hole.length} yards."]
        texts.append(self.cup_text())
        if g.putting:
            return " ".join((*texts, self.weather_text()))
        if hole.lanes:
            texts += self.lane_texts()
        else:
            texts += self.trap_texts()
        return " ".join(texts)

    def lane_texts(self):
        """The traps of each lane that are not behind the ball."""
        g, texts = self.game, []
        way = 1 if g.hole.cup[1] >= g.player.y else -1
        for lane, name in LANES.items():
            found = []
            for kind, x0, x1, y0, y1 in sorted(g.hole.traps,
                                               key=lambda t: t[3]):
                near, far = sorted(((y0 - g.player.y) * way,
                                    (y1 - g.player.y) * way))
                if x0 <= lane * LANE <= x1 and far > 0:
                    found.append(f"{kind} {max(0, round(near))} to "
                                 f"{round(far)}")
            texts.append(f"{name.capitalize()}: "
                         f"{', '.join(found) or 'clear'}.")
        return texts

    def trap_texts(self):
        """Each trap ahead: how far, and at which aims."""
        g, texts = self.game, []
        px, py = g.player.x, g.player.y
        cx, cy = g.hole.cup
        base = math.atan2(cx - px, cy - py)

        def seen(x, y):
            angle = math.atan2(x - px, y - py) - base
            angle = (angle + math.pi) % (2 * math.pi) - math.pi
            return math.hypot(x - px, y - py), math.degrees(angle)
        ahead = min(g.reach(), max(0.0, g.distance() - 30))
        if ahead > 60:
            y = py + ahead * math.cos(base)
            _, angle = seen(g.hole.middle(y), y)
            place = (f"at {self.angle_text(angle)}" if round(angle)
                     else "straight ahead")
            texts.append(f"{round(ahead)} yards out, the middle of the "
                         f"fairway is {place}.")
        for kind, x0, x1, y0, y1 in sorted(g.hole.traps, key=lambda t: t[3]):
            if y1 < py:
                continue
            corners = [seen(x, y) for x in (x0, x1)
                       for y in (max(y0, py + 1), y1)]
            nearest = seen(max(x0, min(x1, px)), max(y0, min(y1, py)))[0]
            low = min(angle for _, angle in corners)
            high = max(angle for _, angle in corners)
            low, high = max(-90, low), min(90, high)
            far = max(distance for distance, _ in corners)
            if nearest > g.distance() + 30 or low >= high:
                continue
            texts.append(f"{kind.capitalize()} {round(nearest)} to "
                         f"{round(far)} yards, from {self.angle_text(low)} "
                         f"to {self.angle_text(high)}.")
        return texts

    @staticmethod
    def angle_text(angle):
        angle = round(angle)
        return f"{abs(angle)} {side_words(angle)}" if angle else "straight"

    def who(self):
        g = self.game
        return f"Player {g.turn + 1}. " if len(g.players) > 1 else ""

    def tee_text(self):
        g = self.game
        if g.practice:
            return self.turn_text()
        hole = g.hole
        text = (f"{self.who()}Hole {g.number + 1}, par {hole.par}, "
                f"{hole.length} yards. ")
        if not self.brief:
            text += f"{self.cup_place()}{g.club.capitalize()}. "
            if g.rules.wind:
                text += self.weather_text().split(" The green")[0] + " "
        return text + (self.coach_text() if self.guided else
                       "Press H for the hole, or hold Space to swing.")

    def cup_place(self):
        if not self.game.hole.lanes:
            return ""
        return f"The cup is in the {LANES[self.cup_lane()]}. "

    def turn_text(self):
        """What the player needs before each stroke."""
        g = self.game
        start = self.who()
        if not g.practice:
            start += f"Stroke {g.player.strokes + 1}. "
        start += f"{self.far_text(g.distance())} to the cup. " \
                 f"{g.club.capitalize()}."
        if g.practice and not g.putting:
            start += f" {self.lie_text()}"
        if g.putting and g.hole.slope != (0, 0):
            start += f" {self.weather_text()}"
        if self.guided:
            start += f" {self.coach_text()}"
        return start

    def coach_text(self):
        """The guided hole: what to do now, and why."""
        g = self.game
        if g.state != READY:
            return ""
        if g.putting:
            return ("You are aimed straight at the cup. Hold Space, and let "
                    "go on the note with a bell in it.")
        if g.lie == "tee":
            return ("The cup is farther than one stroke. Press B to hear the "
                    "ground in this lane. It is all fairway, so hold Space "
                    "until about light 17, a little after the third strong "
                    "note.")
        return ("Press D to hear where the cup is. Then hold Space, and let "
                "go on the note with a bell in it.")

    def score_text(self):
        g = self.game
        if g.practice:
            return f"{plural(g.tries, 'stroke')} in practice."
        now = f"{plural(g.player.strokes, 'stroke')} on this hole"
        if g.player.done:
            now = f"Hole {g.number + 1} is over"
        return f"{self.who()}{now}. {self.standing_text()}"

    def standing_text(self):
        """The totals of the holes that are finished."""
        g, texts = self.game, []
        for i, player in enumerate(g.players):
            who = f"Player {i + 1}: " if len(g.players) > 1 else ""
            if g.rules.match:
                texts.append(f"{who}{plural(g.holes_won[i], 'hole')} won.")
            elif player.card:
                par = sum(h.par for h in g.rules.course.holes
                          [:len(player.card)])
                texts.append(f"{who}{player.total} after "
                             f"{plural(len(player.card), 'hole')}, "
                             f"{to_par(player.total - par)}.")
        return " ".join(texts) or "No holes finished yet."

    def card_text(self):
        """The score card in words."""
        g = self.game
        if g.practice:
            return "There is no score card in practice."
        texts = []
        for i, player in enumerate(g.players):
            who = f"Player {i + 1}. " if len(g.players) > 1 else ""
            marks = [f"Hole {n + 1}: {strokes}, " + (
                "stopped at the limit" if n in player.capped else
                score_name(strokes, g.rules.course.holes[n].par))
                for n, strokes in enumerate(player.card)]
            if marks:
                texts.append(f"{who}{'. '.join(marks)}. "
                             f"{plural(player.putts, 'putt')}, "
                             f"{plural(player.penalties, 'penalty stroke')}.")
        return " ".join(texts) or "No holes finished yet."

    def everything_text(self):
        texts = [self.score_text(), self.lie_text(), self.club_text(),
                 self.cup_text(), self.weather_text()]
        return " ".join((*texts, self.what_to_do()))

    @or_original
    def go_on_text(self):
        g = self.game
        if g.state in (OVER, HOLE_OVER):
            return self.what_to_do()
        return self.turn_text()

    @or_original
    def score_line(self):
        g = self.game
        if g.practice:
            return self.score_text()
        return f"{self.who()}{g.hole.name}   {self.aim_text(True)}   " \
               f"{self.standing_text() if g.player.card else ''}"

    @or_original
    def prompt(self):
        g = self.game
        return {READY: "Hold Space for the power",
                CHARGE: "Let go to swing   Esc: no swing",
                HOLE_OVER: "Space: next hole",
                OVER: "Enter: menu"}.get(g.state, "")

    @or_original
    def what_to_do(self):
        g = self.game
        if g.state == READY:
            club = ("Choose the club with Up and Down Arrow. "
                    if len(g.clubs()) > 1 and g.rules.pick_club else "")
            bell = (" The bell is the power that reaches the cup."
                    if g.rules.mark else " Press D to hear how many lights "
                    "reach the cup.")
            return (f"Aim with Left and Right Arrow. {club}Then hold Space, "
                    f"and let go to swing.{bell}")
        return {CHARGE: "Let go of Space to swing.",
                HOLE_OVER: "Press Space for the next hole.",
                OVER: "The round is over. Press Enter for the menu.",
                }.get(g.state, "The ball is moving.")

    # ---- the sound lessons -----------------------------------------------
    @lessons
    def learn_items(self):
        """Every sound: its name, channel, maker, details and side."""
        def pan(side):
            return (0 if self.mono else side, 1)
        sides = ((-1.0, "far to the left"), (-0.5, "to the left"),
                 (0.5, "to the right"), (1.0, "far to the right"))
        items = [("You aim straight at the cup", "aim", "aim", (0.0,), 0)]
        items += [(f"You aim {words}", "aim", "aim", (side,), pan(side))
                  for side, words in sides]
        items += [
            ("The cup is near", "aim", "cup", (0.0, 5), 0),
            ("The cup is far", "aim", "cup", (0.0, 1), 0),
            ("The cup is to the left", "aim", "cup", (-0.5, 3), pan(-0.5)),
            ("The cup is to the right", "aim", "cup", (0.5, 3), pan(0.5))]
        items += [(f"You take the {name}", "aim", "club", (i,), 0)
                  for i, name in enumerate(CLUB_NAMES)]
        items += [
            ("You cannot go farther", "aim", "edge", (), 0),
            ("Power, light 7", "aim", "meter", (7, False), 0),
            ("Power, light 10, a strong one", "aim", "meter", (10, False),
             0),
            ("Power that reaches the cup", "aim", "meter", (13, True), 0),
            ("You stop the swing", "aim", "canceled", (), 0),
            ("The driver hits the ball", "ball", "strike", ("driver",), 0),
            ("The wedge hits the ball", "ball", "strike", ("wedge",), 0),
            ("The putter taps the ball", "ball", "strike", ("putter",), 0),
            ("The ball flies, on the left", "ball", "fly", (-0.6, 0.9),
             pan(-0.6)),
            ("The ball flies, on the right", "ball", "fly", (0.6, 0.9),
             pan(0.6)),
            ("The ball rolls", "ball", "roll", (0.0,), 0)]
        items += [(f"The scan finds {kind}", "ground", "ground", (kind, 0.0),
                   0) for kind in GROUNDS]
        items += [
            ("The ball lands on the fairway", "ground", "land", ("fairway",),
             0),
            ("The ball lands on the green", "ground", "land", (GREEN,), 0),
            ("The ball lands in the rough", "ground", "land", (ROUGH,), 0),
            ("The ball lands in sand", "ground", "land", (SAND,), 0),
            ("The ball falls into water", "ground", "land", (WATER,), 0),
            ("The ball is out of bounds", "ground", "land", (OUT,), 0),
            ("The ball runs over the cup", "ground", "lip", (), 0),
            ("The ball drops into the cup", "ground", "holed", (), 0),
            ("Par or better", "arcade", "good_hole", (), 0),
            ("Over par", "arcade", "plain_hole", (), 0),
            ("The hole ends at the limit", "arcade", "capped", (), 0),
            ("A new hole", "arcade", "tee", (), 0),
            ("The round is over", "arcade", "over", (), 0)]
        return items

    # ---- picture ---------------------------------------------------------
    @or_original
    def board_view(self):
        g = self.game
        ball = g.shot and round(g.shot.done * 40)
        return (g.state, g.number, g.turn, g.aim, g.club, g.lights, ball,
                g.tries, tuple((p.x, p.y, p.strokes, p.done, p.total)
                               for p in g.players), tuple(g.holes_won))

    @or_original
    def draw_board(self, surface):
        self.panel.draw(surface, self.game)


if __name__ == "__main__":
    shell.main(App)
