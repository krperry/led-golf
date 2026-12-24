"""The rules of LED Golf, with no clock, sound or picture."""
import math

import pytest

from courses import (FAIRWAY, GREEN, LONG, NINE, OUT, RANGE, ROUGH, SAND,
                     SHORT, SHORT_HARD, TEE, WATER, Course, Hole)
from game import (CHARGE, CLUBS, FEET, FLIGHT, HOLE_OVER, LIGHTS, METER,
                  OVER, PUTTER, READY, ROLL, SHOW, Drill, Game, Rules, putt,
                  score_name, to_par)

FIELD = Hole("Field", 4, (0, 300), (0, 300, 12), ((0, 0), (0, 300)), 60,
             ((WATER, -40, 40, 100, 130), (SAND, -40, 40, 180, 200),
              (ROUGH, -40, 40, 220, 240)), edges=(-70, 70))


def on(hole=FIELD, ball=(0, 0), **rules):
    """A game with one hole, and the ball at a place."""
    game = Game(Rules(Course("Test", (hole,)), pick_club=True, **rules))
    game.player.x, game.player.y = ball
    game.get_ready()
    return game


def finish(game):
    """Until the next stroke, or the end of the hole."""
    game.update(0.01)
    while game.state in (FLIGHT, ROLL, SHOW):
        game.update(0.05)


def swing(game, lights):
    game.swing(lights)
    finish(game)


def play_well(game):
    """Try every stroke that is allowed and take the best one."""
    options = []
    clubs = game.clubs() if game.rules.pick_club else [game.club]
    for club in clubs:
        game.club = club
        aims = ((-1, 0, 1) if game.by_lanes else range(-8, 9)
                if game.putting else range(-40, 41, 5))
        for aim in aims:
            game.aim = aim
            for lights in range(2, LIGHTS + 1, 1 if game.putting else 2):
                shot = game.work_out(lights)
                cost = {"cup": -100, WATER: 60, OUT: 60, SAND: 40,
                        ROUGH: 15}.get(shot.result, 0)
                options.append((cost + math.dist(shot.end, game.hole.cup),
                                club, aim, lights))
    _, game.club, game.aim, lights = min(options)
    game.swing(lights)


# ---- courses -------------------------------------------------------------
@pytest.mark.parametrize("course, holes, par, kinds", [
    (SHORT, 9, 36, (2, 5, 2)), (SHORT_HARD, 9, 36, (2, 5, 2)),
    (LONG, 18, 72, (4, 10, 4))])
def test_courses_have_the_right_pars(course, holes, par, kinds):
    pars = [hole.par for hole in course.holes]
    assert len(pars) == holes and course.par == par
    assert tuple(map(pars.count, (3, 4, 5))) == kinds
    assert len({hole.name for hole in course.holes}) == holes


@pytest.mark.parametrize("course", [SHORT, SHORT_HARD, LONG])
def test_every_hole_makes_sense(course):
    for hole in course.holes:
        assert hole.terrain(0, 0) == TEE, hole.name
        assert hole.terrain(*hole.cup) == GREEN, hole.name
        limits = {3: (100, 200), 4: (270, 440), 5: (440, 530)}[hole.par]
        assert limits[0] <= hole.length <= limits[1], hole.name
        for _, x0, x1, y0, y1 in hole.traps:
            assert x0 < x1 and y0 < y1 and y0 > 20


@pytest.mark.parametrize("rules", [
    Rules(), Rules(SHORT_HARD, tight=True, limit=3),
    Rules(LONG, pick_club=True, wind=True)])
def test_every_hole_can_be_finished_under_the_limit(rules):
    game = Game(rules, seed=4)
    while game.state != OVER:
        if game.state == READY:
            play_well(game)
        elif game.state == HOLE_OVER:
            game.go_on()
        game.update(0.05)
    assert not game.player.capped
    assert game.player.total <= rules.course.par


def test_the_challenge_only_adds_traps():
    for plain, hard in NINE:
        assert set(plain.traps) <= set(hard.traps)
        assert plain.cup == hard.cup and plain.par == hard.par


# ---- aim and clubs -------------------------------------------------------
def test_lanes_and_degrees_have_limits():
    game = Game()
    for _ in range(3):
        game.turn_aim(-1)
    assert game.aim == -1 and game.take_events()[-1] == ("edge",)
    game = on()
    for _ in range(40):
        game.turn_aim(1, 3)
    assert game.aim == 90


def test_the_best_club_just_gets_there():
    for far, club in ((230, "driver"), (150, "long iron"), (110, "mid iron"),
                      (60, "wedge"), (5, PUTTER)):
        assert on(RANGE, (0, 200 - far) if far < 200 else (0, 0)
                  ).club == club or far == 230
    assert on().club == "driver"


def test_clubs_that_may_be_used():
    assert on().clubs()[0] == "driver" and PUTTER not in on().clubs()
    assert "driver" not in on(ball=(0, 60)).clubs()
    assert on(ball=(0, 295)).clubs() == [PUTTER]
    fringe = on(ball=(0, 286))
    assert fringe.lie == FAIRWAY and PUTTER in fringe.clubs()
    assert "wedge" in fringe.clubs()


def test_the_game_may_keep_the_choice_of_clubs():
    game = Game(Rules(pick_club=False))
    game.change_club(1)
    assert game.club == "driver" and game.take_events() == [
        ("same club", 1)]


def test_lies_shorten_the_clubs():
    grass, rough, sand = (on(ball=(0, y)) for y in (150, 230, 190))
    assert (grass.lie, rough.lie, sand.lie) == (FAIRWAY, ROUGH, SAND)
    assert rough.reach("wood") == 0.75 * grass.reach("wood") == 150
    assert sand.reach("wood") == 100 and sand.reach("wedge") == 56


def test_the_putter_fits_itself_to_the_distance():
    for feet, most in ((5, 10), (15, 20), (25, 40), (50, 80), (85, 120)):
        game = Game(Rules(drills=(putt(feet),)))
        assert round(game.reach() * FEET) == most


# ---- the meter -----------------------------------------------------------
@pytest.mark.parametrize("meter", list(METER))
def test_the_meter_counts_twenty_lights(meter):
    each = METER[meter]
    for held, lights in ((0, 1), (each * 9.5, 10), (each * 19.5, 20)):
        game = on(meter=meter)
        game.press()
        game.update(held)
        assert game.state == CHARGE and game.lights == lights
        game.release()
        assert game.shot.lights == lights and game.player.strokes == 1


def test_the_swing_comes_by_itself_at_the_end():
    game = on()
    game.press()
    game.update(METER["regular"] * (LIGHTS + 2) + 0.01)
    assert game.state == FLIGHT and game.shot.lights == LIGHTS


def test_a_canceled_swing_is_no_stroke():
    game = on()
    game.press()
    game.update(1)
    assert game.cancel() and game.state == READY
    game.release()
    assert game.player.strokes == 0 and not game.cancel()


def test_slow_headphones_are_made_up_for():
    lights = []
    for late, delay in ((0, 0), (0.3, 0.3), (0.3, 0)):
        game = on()
        game.press()
        game.update(1.0 + late)
        game.release(delay)
        lights.append(game.shot.lights)
    assert lights[0] == lights[1] < lights[2]


def test_nothing_can_be_done_while_the_ball_moves():
    game = on()
    game.swing(10)
    for act in (game.press, game.release, game.go_on,
                lambda: game.turn_aim(1), lambda: game.change_club(1)):
        act()
    assert game.state == FLIGHT and game.player.strokes == 1
    assert game.aim == 0


# ---- the ball ------------------------------------------------------------
def test_more_lights_go_farther_and_twice_as_many_twice_as_far():
    game = on(Hole("Long", 4, (0, 400), (0, 400, 9), ((0, 0), (0, 400)),
                   40, ()))
    ends = [game.work_out(lights).end[1] for lights in range(1, 21)]
    assert ends == sorted(ends)
    assert ends[19] == pytest.approx(240, abs=0.2)
    assert ends[9] == pytest.approx(120, abs=0.2)


def test_flying_over_water_is_fine_but_landing_in_it_is_not():
    game = on()
    assert game.work_out(14).result == FAIRWAY           # 148 in the air
    shot = game.work_out(10)                             # 106 in the air
    assert shot.result == WATER
    assert 90 < shot.end[1] <= 98 and not shot.roll
    swing(game, 10)
    assert game.player.strokes == 2 and game.player.penalties == 1
    assert game.lie == FAIRWAY and game.state == READY


def test_rolling_into_water_counts_too():
    shot = on().work_out(9)                              # 95, and it rolls
    assert shot.land[1] < 100 and shot.result == WATER
    assert shot.roll[-1][1] < 100.2                      # it goes no farther


def test_a_drop_is_always_on_dry_ground():
    for course in (SHORT_HARD, LONG):
        for hole in course.holes:
            for y in range(0, hole.length, 35):
                game = on(hole, (hole.middle(y), y))
                if game.lie in (WATER, OUT) or game.putting:
                    continue
                aims = (-1, 0, 1) if game.by_lanes else (-60, -15, 0, 30)
                for game.aim in aims:
                    for lights in (7, 13, 20):
                        x, y_ = game.work_out(lights).end
                        assert hole.terrain(x, y_) not in (WATER, OUT)


def test_out_of_bounds_goes_back():
    game = on(ball=(0, 150))
    game.aim = 90
    swing(game, 20)
    assert (game.player.x, game.player.y) == (0, 150)
    assert game.player.strokes == 2


def test_sand_stops_the_ball_and_rough_slows_it():
    game = on(ball=(0, 140))
    game.club = "mid iron"
    assert game.work_out(8).result == SAND
    assert game.work_out(8).end == game.work_out(8).land
    grass, rough = (on(Hole("Long", 4, (0, 400), (0, 400, 9),
                            ((0, 0), (0, 400)), 40, traps)).work_out(20)
                    for traps in ((), ((ROUGH, -30, 30, 150, 300),)))
    assert rough.land == grass.land and rough.end[1] < grass.end[1] - 15


def test_wind_moves_the_ball_in_the_air_only():
    game = on(RANGE)
    calm = game.work_out(20)
    game.wind = (10.0, 0.0)
    windy = game.work_out(20)
    assert windy.land[0] == pytest.approx(calm.land[1] * 0.06)
    game.wind = (0.0, -10.0)
    assert game.work_out(20).land[1] < calm.land[1]
    putting = Game(Rules(drills=(putt(10),)))
    putting.wind = (15.0, 0.0)
    assert putting.work_out(5).end[0] == 0


def test_the_scan_tells_where_the_ball_lands():
    game = on()
    for ground, first, last in game.scan():
        for lights in range(first, last + 1):
            assert FIELD.terrain(*game.work_out(lights).land) == ground


# ---- putting -------------------------------------------------------------
def putt_ends(feet, tight=False, slope=(0, 0), aim=0):
    game = Game(Rules(drills=(putt(feet, slope),), tight=tight))
    game.aim = aim
    return game, [game.work_out(lights) for lights in range(1, 21)]


@pytest.mark.parametrize("feet", [1, 3, 6, 12, 20, 35, 60, 85])
def test_the_mark_always_holes_a_flat_putt(feet):
    for tight in (False, True):
        game, shots = putt_ends(feet, tight)
        assert shots[game.mark - 1].result == "cup"


def test_short_right_and_too_fast():
    game, shots = putt_ends(12)
    results = [shot.result for shot in shots]
    first = results.index("cup")
    assert first == game.mark - 1 or first == game.mark - 2
    last = max(i for i, r in enumerate(results) if r == "cup")
    assert set(results[first:last + 1]) == {"cup"} and last - first < 6
    assert not any(shot.lipped for shot in shots[:first])
    assert all(shot.lipped for shot in shots[last + 1:]) and last < 19
    assert shots[-1].end[1] > 201


def test_the_tight_cup_forgives_less():
    good = [sum(s.result == "cup" for s in putt_ends(20, tight)[1])
            for tight in (False, True)]
    assert good[0] > good[1] >= 1


def test_a_slope_bends_the_ball_downhill():
    for slope in ((2, 0), (-2, 0)):
        _, shots = putt_ends(20, slope=slope)
        assert shots[5].end[0] * slope[0] > 0
        assert all(shot.result != "cup" for shot in shots)
        aims = [aim for aim in range(-8, 9) if any(
            s.result == "cup" for s in putt_ends(20, slope=slope, aim=aim)
            [1])]
        assert aims and all(aim * slope[0] < 0 for aim in aims)


def test_uphill_is_shorter_than_downhill():
    up, flat, down = (putt_ends(30, slope=(0, s))[1][9].end[1]
                      for s in (-2, 0, 2))
    assert up < flat < down


def test_a_ball_can_drop_in_from_off_the_green():
    game = on(RANGE, (0, 184.5))
    assert game.lie == FAIRWAY and game.club == PUTTER
    assert any(game.work_out(n).result == "cup" for n in range(1, 21))


# ---- the score -----------------------------------------------------------
def test_score_names():
    for strokes, par, name in (
            (1, 3, "hole in one"), (2, 5, "albatross"), (2, 4, "eagle"),
            (3, 4, "birdie"), (4, 4, "par"), (5, 4, "bogey"),
            (6, 4, "double bogey"), (9, 4, "5 over par")):
        assert score_name(strokes, par) == name
    assert to_par(0) == "even par" and to_par(-2) == "2 under par"


def test_a_hole_ends_at_the_limit_and_is_marked():
    game = on(limit=3)
    game.player.strokes = 6
    swing(game, 1)
    assert game.state == OVER
    assert game.player.card == [7] and game.player.capped == [0]


def test_a_penalty_never_goes_over_the_limit():
    game = on(limit=3)
    game.player.strokes = 6
    swing(game, 10)
    assert game.player.card == [7]


def test_the_farthest_player_goes_next_and_balls_are_apart():
    game = Game(Rules(players=3), seed=1)
    order = []
    for lights in (17, 5, 11):
        order.append(game.turn)
        swing(game, lights)
    assert order == [0, 1, 2]                 # all are at the tee, in order
    assert game.turn == 1
    assert len({p.y for p in game.players}) == 3
    assert [p.strokes for p in game.players] == [1, 1, 1]


def test_holes_won_and_ties():
    game = Game(Rules(players=2, match=True))
    for cards, won in (((4, 5), [1, 0]), ((4, 4), [1, 0]),
                       ((6, 3), [1, 1])):
        for player, strokes in zip(game.players, cards):
            player.card.append(strokes)
        game.count_holes()
        assert game.holes_won == won
    assert game.leaders() == [0, 1]
    game.rules = Rules(players=2)
    assert game.leaders() == [1]              # 14 strokes against 12


def test_practice_never_counts():
    game = Game(Rules(drills=(putt(6), putt(12)), pick_club=True))
    swing(game, 1)
    assert game.tries == 1 and not game.player.card
    assert game.distance() * FEET == pytest.approx(12)


# ---- the same game every time --------------------------------------------
def test_any_frame_rate_gives_the_same_game():
    logs = []
    for step in (0.01, 0.017, 0.05):
        game = Game(Rules(LONG, wind=True, pick_club=True), seed=8)
        log = []
        for lights in (20, 15, 9, 14, 3, 6):
            game.swing(lights)
            game.update(0)
            while game.state in (FLIGHT, ROLL, SHOW):
                game.update(step)
            log += [game.player.x, game.player.y, game.player.strokes]
            game.go_on()
        logs.append(log)
    assert logs[0] == logs[1] == logs[2]


def test_the_ball_is_shown_on_its_real_way():
    game = on(RANGE)
    game.wind = (10.0, 0.0)
    game.swing(20)
    shot, places = game.shot, []
    while game.state in (FLIGHT, ROLL):
        places.append(shot.place())
        game.update(0.01)
    assert places[0][:2] == (0, 0) and max(p[2] for p in places) > 0.99
    assert [p[1] for p in places] == sorted(p[1] for p in places)
    assert math.dist(places[-1][:2], shot.end) < 0.3


def test_wind_is_seeded():
    winds = [[Game(Rules(LONG, wind=True), seed).wind for seed in range(9)]
             for _ in range(2)]
    assert winds[0] == winds[1] and len(set(winds[0])) > 3
    assert Game(Rules(LONG), 3).wind == (0, 0)


def test_all_clubs_are_known():
    assert list(CLUBS)[-1] == PUTTER
    assert Drill(RANGE, (0, 0)).hole is RANGE
