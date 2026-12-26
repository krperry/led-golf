"""Ties the original handheld game to the app. See classic.py, handheld.py.

Play starts the kind of game chosen in Options, and that is the original
until the player picks another. While it is played, App.original is a
Handheld, and the methods of App marked or_original leave their work to it.
"""
import functools

import pygame

import shell

KIND, ORIGINAL, SPEED = "Kind of game", "the original", "Speed"
SPEEDS = {"half speed": 0.5, "regular": 1.0, "50 percent faster": 1.5,
          "super fast": 2.0}
MORE = "Options of the new kinds of game"
DRILLS = "Practice for the new kinds of game"
SPEED_OPTION = {SPEED: (tuple(SPEEDS), "regular")}
READY, OVER = "ready", "over"            # every original has these states


def or_original(method):
    """While the original is played, its Handheld does this instead."""
    @functools.wraps(method)
    def run(self, *details, **more):
        if self.original and self.game:
            return getattr(self.original, method.__name__)(*details, **more)
        return method(self, *details, **more)
    return run


def newer(method):
    """This starts a newer kind of game."""
    @functools.wraps(method)
    def run(self, *details, **more):
        self.original, self.HINT = None, type(self).HINT
        return method(self, *details, **more)
    return run


def lessons(method):
    """The sounds to learn are those of the chosen kind of game."""
    @functools.wraps(method)
    def run(self):
        if self.chosen[KIND] == ORIGINAL:
            return self.HANDHELD.learn_items()
        return method(self)
    return run


class OriginalFirst:
    """Goes before Shell in the app's list of parents."""
    HANDHELD: type                       # this game's Handheld
    KINDS: dict[str, str]                # a kind of game: its action
    AGAIN: tuple[str, ...]               # lines that start the game again
    original = None

    def actions(self):
        found = {**self.newer_actions(), "Play": self.play_chosen}
        if self.original:
            found.update(dict.fromkeys(self.AGAIN, self.start_original))
        return found

    def play_chosen(self):
        kind = self.chosen[KIND]
        if kind == ORIGINAL:
            self.start_original()
        else:
            self.newer_actions()[self.KINDS[kind]]()

    def start_original(self, seed=None):
        self.original = self.HANDHELD(self, self.rng.randrange(10 ** 9)
                                      if seed is None else seed)
        self.game, self.HINT = self.original.game, self.HANDHELD.HINT
        self.begin(self.original.ready_text())

    def try_out(self):
        """Both kinds, and the one in which time passes comes last."""
        def original():
            self.start_original(seed=1)
            self.original.try_out()
            self.original.show_events()
        first, last = ((self.try_newer, original) if self.HANDHELD.BUSY
                       else (original, self.try_newer))
        first()
        self.draw()
        last()


class Base:
    """What the Handhelds of all these games have in common."""
    HINT = ""
    BUSY: tuple[str, ...] = ()           # states in which time passes
    LESS = False                         # is a lower number a better one?
    PLAIN = None                         # the rules of the original

    def __init__(self, app, game) -> None:
        self.app, self.game = app, game
        self.pace = SPEEDS[app.chosen.get(SPEED, "regular")]
        self.result = ""

    # ---- keys ------------------------------------------------------------
    def questions(self) -> dict:
        """Keys that ask something, and what makes the answer."""
        return {}

    def press(self, key: int) -> None: ...
    def release(self, key: int) -> None: ...
    def let_go(self) -> None: ...

    def game_key(self, key: int) -> None:
        ask = self.questions()
        if key in ask:
            self.app.say(ask[key]())
        elif self.game.state == OVER:
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.app.leave_game()
                return
        else:
            self.press(key)
        self.show_events()

    def game_key_up(self, key: int) -> None:
        self.release(key)
        self.show_events()

    # ---- time ------------------------------------------------------------
    def busy(self) -> bool:
        return self.game.state in self.BUSY

    def advance(self, seconds: float) -> None:
        self.game.update(seconds * self.pace)
        self.show_events()
        self.listen(seconds)

    def listen(self, seconds: float) -> None:
        """Sounds that repeat."""

    def show_events(self) -> None:
        for kind, *details in self.game.take_events():
            handler = getattr(self, "on_" + kind.replace(" ", "_"), None)
            if handler:
                handler(*details)

    # ---- the end ---------------------------------------------------------
    @property
    def counts(self) -> bool:
        """Only the original's rules and speed count for a high score."""
        return self.pace == 1 and self.game.rules == self.PLAIN

    def keep(self, name: str, value: float) -> str:
        app = self.app
        if not self.counts:
            return ""
        if not self.LESS:
            return app.keep_record(name, value)
        if value >= app.records.get(name, float("inf")):
            return ""
        app.records[name] = value
        shell.save(app.folder / "scores.json", app.records)
        return " A new best result!"

    # ---- words -----------------------------------------------------------
    def ready_text(self) -> str: return ""
    def score_text(self) -> str: return ""
    def prompt(self) -> str: return ""
    def what_to_do(self) -> str: return self.go_on_text()
    def score_line(self) -> str: return self.score_text()

    def go_on_text(self) -> str:
        return ("Press Enter for the menu." if self.game.state == OVER
                else self.ready_text())

    # ---- lessons, picture and self-test ----------------------------------
    @staticmethod
    def learn_items() -> list[tuple]: return []
    def board_view(self) -> tuple: return ()

    def draw_board(self, surface: pygame.Surface) -> None:
        self.app.panel.original(surface, self.game)

    def try_out(self) -> None:
        """Get a game going, for the self-test."""
