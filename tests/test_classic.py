"""The original golf, checked against a video of Tandy's game."""
import random

import pygame
import pytest
from helpers import heard, make_app, run_for

import handheld
import main
import shell
from classic import (CLIMB, CUP, DONE, FIRST, GREEN, HOLE, MOST, OUT, OVER,
                     PARS, POWER, READY, SAND, SHORT_TEE, STEP, TRACK, WATER,
                     Original, Rules)
from gamemenu import TYPE
from original import SPEED


def hit(game, power):
    game.press()
    game.update((power - 1) * CLIMB + 0.05)
    assert game.power == power
    game.release()
    while game.state not in (READY, DONE):
        game.update(0.01)


def kinds(game):
    return [event[0] for event in game.take_events()]


@pytest.mark.parametrize("strokes, places", (
    ((1, 11, 4, 1, 5, 2), (1, 12, 16, 17, 18, 20)),
    ((2, 5, 6, 5, 1, 1), (2, 7, 13, 18, 19, 20))))
def test_both_holes_of_the_video(strokes, places):
    game = Original()
    for power, place in zip(strokes, places):
        hit(game, power)
        assert game.place == place
    assert game.state == DONE and game.digits == "  6"


def test_how_long_a_stroke_takes():
    game = Original()
    game.press()
    game.update(10 * CLIMB + 0.05)
    game.release()
    game.update(FIRST + 10 * STEP - 0.02)
    assert game.place == 10
    game.update(0.04)
    assert game.place == 11


def test_the_power_starts_over():
    game = Original()
    game.press()
    game.update(2.3)                     # as long as in the video
    assert game.power == 1
    assert Original().digits == "  0" and game.digits == "1 4"


def test_the_course():
    assert len(TRACK) == 21 and TRACK.count(GREEN) == 3
    assert sum(PARS) == 36 and len(PARS) == 9
    assert [TRACK.index(kind) for kind in (OUT, WATER, SAND, CUP)] == [
        5, 10, 15, HOLE]


def test_out_of_bounds_water_and_sand():
    game = Original()
    hit(game, 1)
    hit(game, 4)
    assert (game.place, game.strokes) == (1, 3)
    hit(game, 9)
    assert (game.place, game.strokes) == (9, 5)
    hit(game, 6)
    assert (game.ground, game.strokes) == (SAND, 6)
    hit(game, 9)                         # only half of it: 5
    assert game.state == DONE and game.strokes == 7


def test_a_ball_comes_back_from_the_cup():
    game = Original()
    game.place = HOLE - 1
    hit(game, 1)
    assert game.state == DONE
    game = Original()
    game.place = HOLE - 1
    hit(game, 11)
    assert game.place == HOLE - 9 and game.strokes == 2     # water


def test_a_whole_round():
    game, starts = Original(), []
    while game.state != OVER:
        if game.state == DONE:
            game.press()
            game.release()
            continue
        if not game.strokes:
            starts.append(game.place)
        hit(game, min(MOST, game.away))
    assert starts == [SHORT_TEE if par == 3 else 0 for par in PARS]
    assert game.total(0) == 9 * 2 and len(game.cards[0]) == 9


def test_two_players_play_each_hole_in_turn():
    game, turns = Original(Rules(2)), []
    while game.state != OVER:
        if game.state == DONE:
            turns.append((game.hole, game.turn))
            game.press()
        else:
            hit(game, min(MOST, game.away))
    assert turns[:3] == [(0, 0), (0, 1), (1, 0)] and len(turns) == 18


def test_a_stroke_can_be_taken_back():
    game = Original()
    game.press()
    assert game.cancel() and game.state == READY and not game.strokes
    game.release()
    assert game.strokes == 0 and not game.cancel()


def test_luck_chooses_the_distance():
    found = set()
    for seed in range(60):
        game = Original(Rules(luck=True), seed)
        game.press()
        game.release()
        found.add(game.left)
    assert found == set(range(1, MOST + 1))


def test_the_same_presses_give_the_same_game():
    ends = []
    for step in (0.01, 0.1):
        game, dice = Original(seed=5), random.Random(5)
        for _ in range(80):
            game.press()
            for _ in range(round(dice.randint(1, 20) * 0.1 / step)):
                game.update(step)
            game.release()
            for _ in range(round(7 / step)):
                game.update(step)
        ends.append((game.hole, game.place, game.strokes, game.total(0)))
    assert ends[0] == ends[1]


# ---- the app ---------------------------------------------------------------
@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start_original(seed=2)
    return app


def test_play_starts_the_original_unless_extended_is_chosen(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.key(pygame.K_RETURN)
    assert app.original and app.game.rules == Rules()
    app.leave_game()
    app.chosen[TYPE] = main.EXTENDED
    app.actions()["Play"]()
    assert app.original is None and app.HINT == main.App.HINT


def test_the_options(app):
    app.chosen.update({handheld.GOLFERS: "2", handheld.LUCK: "on",
                       SPEED: "half speed"})
    app.start_original()
    assert app.game.rules == Rules(2, True) and not app.original.counts
    app.key(pygame.K_SPACE)
    run_for(app, 0.5)
    assert app.game.power == 2
    assert {sound[2] for sound in heard(app, "power_tick")} == {"fairway"}


def test_escape_takes_a_stroke_back(app):
    app.key(pygame.K_SPACE)
    assert app.game.state == POWER
    app.key(pygame.K_ESCAPE)
    assert app.page == "game" and app.game.state == READY
    app.key(pygame.K_ESCAPE)
    assert app.page == "Game menu"
    app.actions()[main.App.AGAIN[0]]()
    assert app.original and app.game.strokes == 0


def test_asking_changes_nothing(app):
    before = app.board_view()
    for key in "shdblg":
        app.key(ord(key))
        assert app.spoken[-1].endswith(".")
    assert app.board_view() == before
    app.key(ord("b"))
    assert app.spoken[-1] == (
        "Ahead: out of bounds 5, water 10, sand 15, green 17, cup 20.")
    app.key(pygame.K_F1)
    assert "Hold Space" in app.tip


def test_a_blind_player_can_play_par(app):
    """Go for the cup's bell, or for the green, or the longest dry tick."""
    app.draw = lambda: pytest.fail("no looking")
    app.last = None
    while app.game.state != OVER:
        if app.game.state == DONE:
            app.key(pygame.K_SPACE)
            app.key_up(pygame.K_SPACE)
            continue
        ticks = []
        for wanted in (None, "choose"):
            if wanted:
                best = max(range(11), key=lambda n: (
                    {"cup": 3, "green": 2, "fairway": 1}.get(ticks[n], 0),
                    n))
            app.played.clear()
            app.key(pygame.K_SPACE)
            run_for(app, best * CLIMB + 0.1 if wanted else 11 * CLIMB - 0.05)
            if wanted:
                app.key_up(pygame.K_SPACE)
            else:
                ticks = [sound[2] for sound in heard(app, "power_tick")]
                app.key(pygame.K_ESCAPE)
        run_for(app, 8)
    assert app.game.total(0) <= 36
    run_for(app, 1)
    assert "A new best result!" in app.spoken[-1]
    assert app.records == {"original": app.game.total(0)}


def test_without_the_added_sounds_only_those_of_the_handheld_are_left(app):
    app.chosen[shell.INDICATORS] = "off"
    made, really = set(), app.sound
    app.sound = lambda name, *a, **k: made.add(name) or really(name, *a, **k)
    said, dice = len(app.spoken), random.Random(1)
    for _ in range(60):
        app.key(pygame.K_SPACE)
        run_for(app, dice.random() * 2, 0.05)
        app.key_up(pygame.K_SPACE)
        run_for(app, 8, 0.05)
        app.draw()
    assert len(app.spoken) == said
    assert made == {"swing_beep", "step_beep", "cup_tune"}


def test_every_lesson_plays(app):
    app.leave_game()
    app.open_page(shell.LEARN)
    for item in app.learn_items():
        app.play_item(item)
