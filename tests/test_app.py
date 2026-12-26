"""Keys, sounds and words of LED Golf."""
import datetime
import random
import re

import pygame
import pytest
from helpers import heard, make_app, run_for

import main
from courses import LONG, SAND, SHORT, SHORT_HARD, WATER
from game import (CHARGE, FLIGHT, HOLE_OVER, METER, OVER, READY, ROLL, SHOW,
                  Rules, putt)


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start(Rules(), seed=1)
    return app


def press(app, *keys):
    for key in keys:
        app.key(key)
        app.key_up(key)


def swing(app, lights):
    """Hold Space for this many lights, by the clock."""
    app.key(pygame.K_SPACE)
    run_for(app, METER["regular"] * (lights - 0.5))
    app.key_up(pygame.K_SPACE)


def end_stroke(app):
    while app.game.state in (FLIGHT, ROLL, SHOW):
        app.update(0.01)
    run_for(app, 0.3)


def test_a_stroke_by_keyboard(app):
    assert "Hole 1, par 4, 302 yards." in app.spoken[-1]
    swing(app, 17)
    g = app.game
    assert g.state == FLIGHT and g.shot.lights == 17
    assert [m[2] for m in heard(app, "meter")] == list(range(1, 18))
    assert heard(app, "strike") == [("ball", "strike", "driver")]
    end_stroke(app)
    assert heard(app, "land") == [("ground", "land", "fairway")]
    assert app.spoken[-1] == (
        "On the fairway. Stroke 2. 98 yards to the cup. Mid iron.")


def test_escape_takes_a_swing_back(app):
    app.key(pygame.K_SPACE)
    run_for(app, 1)
    app.key(pygame.K_ESCAPE)
    assert app.page == "game" and app.game.state == READY
    assert app.spoken[-1] == "No swing." and heard(app, "canceled")
    app.key_up(pygame.K_SPACE)
    assert app.game.player.strokes == 0
    app.key(pygame.K_ESCAPE)
    assert app.page == "Game menu"


def test_losing_the_window_takes_a_swing_back(app):
    app.key(pygame.K_SPACE)
    run_for(app, 1)
    app.handle(pygame.event.Event(pygame.WINDOWFOCUSLOST))
    assert app.page == "Game menu" and app.game.state == READY
    app.key_up(pygame.K_SPACE)
    assert app.game.player.strokes == 0


def test_stopping_while_the_ball_flies(app):
    swing(app, 15)
    run_for(app, 0.5)
    app.key(pygame.K_ESCAPE)
    place = app.game.shot.place()
    run_for(app, 3)
    assert app.game.shot.place() == place
    app.key(pygame.K_ESCAPE)
    end_stroke(app)
    run_for(app, 1.5)
    end_stroke(app)
    assert app.game.player.strokes == 1 and app.game.state == READY


def test_aims_are_heard_and_said(app):
    press(app, pygame.K_LEFT)
    assert app.spoken[-1] == "Left lane."
    press(app, pygame.K_RIGHT)
    assert app.spoken[-1] == "Middle lane. The cup is there."
    assert [a[2] for a in heard(app, "aim")] == [-0.5, 0.0]
    app.start(Rules(LONG, pick_club=True), seed=1)
    press(app, pygame.K_RIGHT)
    assert app.spoken[-1] == "3 degrees right of the cup."
    press(app, pygame.K_DOWN)
    assert app.game.club == "wood" and "200 yards" in app.spoken[-1]


def test_clubs_are_chosen_and_said_in_every_round(app):
    for name in ("Nine holes", "Nine holes, challenge", "Eighteen holes",
                 "Daily challenge", "Two players", "Start the custom round",
                 "Guided first hole", "Swings"):
        app.actions()[name]()
        clubs = app.game.clubs()
        for _ in clubs:
            press(app, pygame.K_UP)
        for club in clubs[1:]:
            press(app, pygame.K_DOWN)
            assert app.spoken[-1].startswith(f"{club.capitalize()}, up to")
        press(app, pygame.K_DOWN)
        assert app.spoken[-1].startswith(
            f"There is no shorter club. {clubs[-1].capitalize()}, ")


def test_the_arrows_say_why_the_club_stays(app):
    app.start(Rules(pick_club=False), seed=1)
    press(app, pygame.K_DOWN)
    assert app.spoken[-1].startswith(
        "In this round the game chooses the club. Driver, ")


def test_asking_never_changes_the_game(app):
    for course in (SHORT, LONG):
        app.start(Rules(course, wind=course is LONG, pick_club=True), seed=2)
        for ball in ((0, 0), (0, 200), (3, course.holes[0].length - 8)):
            app.game.player.x, app.game.player.y = ball
            app.game.get_ready()
            for key in (pygame.K_h, pygame.K_l, pygame.K_d, pygame.K_c,
                        pygame.K_b, pygame.K_w, pygame.K_s, pygame.K_TAB,
                        pygame.K_g):
                before = app.board_view()
                app.key(key)
                run_for(app, 5)
                assert app.spoken[-1].strip().endswith("."), key
                assert app.board_view() == before
    assert app.game.player.strokes == 0


def test_the_words_of_the_hole(app):
    app.start(Rules(SHORT_HARD), seed=1)
    app.game.number = 3
    app.game.tee_up()
    press(app, pygame.K_h)
    assert app.spoken[-1] == (
        "Hole 4, The Ditch. Par 5, 453 yards. The cup is 453 yards away, in "
        "the middle lane. That is farther than this club goes. Your aim: "
        "middle lane. Left lane: rough 100 to 180, water 230 to 262, sand "
        "435 to 460. Middle lane: water 230 to 262. Right lane: water 230 "
        "to 262, sand 425 to 460.")


# ---- sound tells what the picture tells ----------------------------------
def test_the_scan_plays_each_light_and_then_says_it(app):
    app.game.number = 3
    app.game.tee_up()
    app.show_events()
    app.played.clear()
    press(app, pygame.K_b)
    run_for(app, 4)
    kinds = [s[2] for s in heard(app, "ground")]
    assert len(kinds) == 20
    assert kinds == [kind for kind, first, last in app.game.scan()
                     for _ in range(first, last + 1)]
    assert "Fairway: lights 1 to 20" in app.spoken[-1]
    app.game.player.y = 100
    app.game.get_ready()
    press(app, pygame.K_b)
    run_for(app, 4)
    assert re.search(r"Water: lights \d+ to \d+, 13\d to 15\d\.",
                     app.spoken[-1])


def test_a_new_key_stops_the_scan(app):
    press(app, pygame.K_b)
    run_for(app, 0.3)
    press(app, pygame.K_LEFT)
    count = len(heard(app, "ground"))
    run_for(app, 3)
    assert len(heard(app, "ground")) == count
    press(app, pygame.K_b)
    app.key(pygame.K_SPACE)
    app.key_up(pygame.K_SPACE)
    before = len(heard(app, "ground"))
    run_for(app, 1)
    assert len(heard(app, "ground")) == before


def test_the_cup_is_heard_on_its_side(app):
    app.start(Rules(LONG, pick_club=True), seed=1)
    press(app, *[pygame.K_LEFT] * 5, pygame.K_d)
    assert heard(app, "cup")[-1][2] > 0.3
    press(app, *[pygame.K_RIGHT] * 10, pygame.K_d)
    assert heard(app, "cup")[-1][2] < -0.3


def test_the_ball_is_heard_on_its_side(app):
    for way, sign in ((pygame.K_LEFT, -1), (pygame.K_RIGHT, 1)):
        app.start(Rules(LONG, pick_club=True), seed=1)
        press(app, *[way] * 4)
        app.played.clear()
        swing(app, 15)
        end_stroke(app)
        sides = [f[2] * sign for f in heard(app, "fly")]
        assert len(sides) > 8 and sides == sorted(sides)
        assert sides[-1] > 0.8


def test_sides_differ_in_mono_without_ticks(app):
    app.chosen["Speakers"] = "mono"
    sounds = []
    really = app.sound

    def listen(name, *details, **how):
        sounds.append((name, details, how.get("side", 0)))
        return really(name, *details, **how)
    app.sound = listen
    for aim in (0, 1, -1):
        app.game.aim = aim
        app.on_aim(aim)
    made = {pygame.sndarray.array(really(name, *details)).tobytes()
            for name, details, _ in sounds}
    assert len(made) == 3 and all(side == 0 for *_, side in sounds)


def test_the_bell_can_be_turned_off(app):
    for bell in (True, False):
        app.start(Rules(mark=bell, drills=(putt(8),)), seed=1)
        app.played.clear()
        app.key(pygame.K_SPACE)
        run_for(app, 2.9)
        app.key_up(pygame.K_SPACE)
        assert any(m[3] for m in heard(app, "meter")) == bell


def play_by_ear(app):
    """Play a round with nothing but the sounds and the words."""
    strong = 0
    while app.game.state != OVER:
        g = app.game
        if g.state == HOLE_OVER:
            run_for(app, 0.3)
            assert "Press Space for the next hole" in app.spoken[-1]
            press(app, pygame.K_SPACE)
            run_for(app, 0.6)
        elif g.state != READY:
            app.update(0.01)
            continue
        words = app.spoken[-1]
        skip = None
        bend = re.search(r"bends about ([\d.]+) (left|right)", words)
        if bend:
            way = pygame.K_LEFT if bend[2] == "right" else pygame.K_RIGHT
            press(app, *[way] * round(float(bend[1]) * 0.8))
        elif "feet to the cup" not in words:
            app.played.clear()
            press(app, pygame.K_b)
            run_for(app, 4)
            skip = [s[2] for s in heard(app, "ground")]
        app.played.clear()
        app.key(pygame.K_SPACE)
        good = 0
        while app.game.state == CHARGE:
            app.update(0.01)
            if app.game.state != CHARGE:
                break
            light, bell = heard(app, "meter")[-1][2:]
            if skip and light < 20:
                near = skip[max(0, light - 1):light + 2]
                if WATER in near or SAND in near:
                    if good and all(k in (WATER, SAND) for k in
                                    skip[light - 1:]):
                        break
                    if not bell:
                        # Is there anything good farther on?
                        if set(skip[light + 1:]) <= {WATER, SAND, "rough"}:
                            app.key_up(pygame.K_SPACE)
                        continue
                good = light
            if bell:
                app.key_up(pygame.K_SPACE)
        app.key_up(pygame.K_SPACE)
        strong += 1
        assert strong < 90
        end_stroke(app)
    return app.game.player


def test_a_round_can_be_played_by_ear_alone(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.draw = lambda: pytest.fail("no looking")
    app.start(Rules(), seed=3)
    player = play_by_ear(app)
    assert len(player.card) == 9 and not player.capped
    assert player.total <= 40


def test_sounds_and_speech_never_change_the_game(tmp_path):
    logs = []
    for choices in ({}, {"Speakers": "mono", "Announcements": "short"},
                    {"Sounds for blind players": "off"}):
        app = make_app(tmp_path)
        app.chosen.update(choices)
        app.welcoming, log, dice = False, [], random.Random(5)
        app.start(Rules(LONG, wind=True, pick_club=True), seed=9)
        for _ in range(120):
            app.key(dice.choice((pygame.K_LEFT, pygame.K_RIGHT, pygame.K_DOWN,
                                 pygame.K_SPACE, pygame.K_SPACE, pygame.K_b,
                                 pygame.K_d)))
            run_for(app, dice.choice((0.2, 1.0, 2.0)), 0.02)
            app.key_up(pygame.K_SPACE)
            log.append(app.board_view())
        logs.append(log)
    assert logs[0] == logs[1] == logs[2]


# ---- words and pages -----------------------------------------------------
def test_water_is_explained(app):
    app.start(Rules(pick_club=True), seed=1)
    app.game.number = 5                                  # over the creek
    app.game.tee_up()
    swing(app, 9)
    end_stroke(app)
    assert app.spoken[-1].startswith(
        "In the water. One more stroke. You play from the last dry place. "
        "Stroke 3.")
    assert heard(app, "land")[-1][2] == WATER


def test_a_missed_putt_says_how(app):
    app.start(Rules(drills=(putt(20),)), seed=1)
    swing(app, 5)
    end_stroke(app)
    assert app.spoken[-1].startswith(
        "5 lights, 6 before the bell. 10 feet short. 20 feet to the cup.")
    swing(app, 19)
    end_stroke(app)
    assert "It ran over the cup. " in app.spoken[-1]
    assert re.search(r"\d+ feet long", app.spoken[-1])


def test_holing_out_and_the_best_score(app):
    for total, best in ((4, True), (6, False), (3, True)):
        app.start(Rules(main.Course("One", SHORT.holes[:1])), "", "nine",
                  seed=1)
        app.game.player.strokes = total - 1
        app.game.player.x, app.game.player.y = 4, 299
        app.game.get_ready()
        app.key(pygame.K_SPACE)
        run_for(app, 0.15 * (app.game.mark - 0.5))
        app.key_up(pygame.K_SPACE)
        end_stroke(app)
        run_for(app, 1.5)
        assert "In the cup!" in app.spoken[-1]
        assert "The round is over." in app.spoken[-1]
        assert ("A new best score!" in app.spoken[-1]) == best
    assert app.records == {"nine": 3}
    app.draw()
    press(app, pygame.K_RETURN)
    assert app.page == "Main menu"


def test_players_are_named_and_the_winner_told(app):
    app.start(Rules(players=2), seed=1)
    assert app.spoken[-1].startswith("Player 1. Hole 1")
    swing(app, 10)
    end_stroke(app)
    assert "Player 2. Stroke 1." in app.spoken[-1]
    for cards, words in ((((4,), (5,)), "Player 1 wins!"),
                         (((4,), (4,)), "A tie between players 1 and 2.")):
        for player, card in zip(app.game.players, cards):
            player.card = list(card)
        app.game.state = OVER
        app.on_game_over()
        run_for(app, 1.5)
        assert words in app.spoken[-1]


def test_the_score_card(app):
    player = app.game.player
    player.card, player.capped, player.putts = [3, 3, 9], [2], 5
    press(app, pygame.K_TAB)
    assert app.spoken[-1] == (
        "Hole 1: 3, birdie. Hole 2: 3, par. Hole 3: 9, stopped at the "
        "limit. 5 putts, 0 penalty strokes.")
    press(app, pygame.K_s)
    assert "15 after 3 holes, 4 over par." in app.spoken[-1]


def test_the_guided_hole_says_what_to_do_each_time(app):
    app.actions()["Guided first hole"]()
    assert "about light 17" in app.spoken[-1]
    app.key(pygame.K_SPACE)
    run_for(app, 0.2 * 16.5)
    app.key_up(pygame.K_SPACE)
    for _ in range(6):
        end_stroke(app)
        if app.game.state == OVER:
            break
        assert "bell" in app.spoken[-1]
        app.key(pygame.K_SPACE)
        run_for(app, 0.2 * (app.game.mark - 0.5))
        app.key_up(pygame.K_SPACE)
    assert app.game.state == OVER and app.game.player.total <= 4


def test_the_daily_challenge_is_the_same_all_day():
    day = datetime.date(2027, 1, 2)
    one, two = main.daily_course(day), main.daily_course(day)
    assert one == two and len(set(one.holes)) == 9
    other = main.daily_course(day + datetime.timedelta(1))
    assert other.holes != one.holes


def test_every_kind_of_round_starts_and_draws(app):
    kinds = [*main.App.KINDS, *main.App.PAGES.get(main.DRILLS, [])]
    for kind in kinds:
        for line in ("Play" if kind in main.App.KINDS else kind,):
            app.chosen[main.KIND] = (kind if line == "Play" else
                                     main.ORIGINAL)
            if line in app.actions():
                app.leave_game()
                app.actions()[line]()
                assert app.page == "game", line
                app.draw()
                app.key(pygame.K_SPACE)
                run_for(app, 0.8)
                app.draw()
                app.key_up(pygame.K_SPACE)
                run_for(app, 0.6)
                app.draw()
                end_stroke(app)
                app.draw()


def test_every_practice_stroke_can_be_drawn_and_told(app):
    for line in ("Swings", "Aiming", "Flat putts", "Sloped putts",
                 "Trouble"):
        app.actions()[line]()
        for number in range(len(app.game.rules.drills)):
            app.game.tries = number
            player = app.game.player
            player.x, player.y = app.game.drill.ball
            app.game.get_ready()
            assert app.game.lie not in (WATER, "out of bounds")
            assert "to the cup" in app.turn_text()
            app.draw()


def test_custom_rules_come_from_the_options(app):
    app.chosen.update({"Course": "eighteen holes", "Players": "2",
                       "Wind": "on", "Two players count": "holes won",
                       "A hole ends at": "3 over par"})
    app.actions()["Start the custom round"]()
    assert app.game.rules == Rules(LONG, 2, wind=True, limit=3, match=True)
