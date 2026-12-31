# Architecture

The design follows LED Baseball: a few flat files, with the rules apart from
everything else.

| File | Job | Knows about |
|---|---|---|
| `engine.py` | equal steps of time, and the list of events | nothing else |
| `classic.py` | rules of the original | `engine.py` |
| `original.py` | starts the original or an extended game, and what all originals share | `shell.py` |
| `handheld.py` | keys, words and sounds of the original | `classic.py`, `original.py` |
| `game.py` | rules of the extended games | `engine.py` |
| `waves.py` | tools for making sounds | nothing else |
| `sounds.py` | this game's sounds | `waves.py` |
| `panel.py` | lights, digits, menus and captions | nothing else |
| `picture.py` | the pictures of all kinds | `classic.py`, `game.py`, `panel.py` |
| `gamemenu.py` | the main menu: games and options by type | nothing else |
| `shell.py` | menus, speech, settings, sound channels, main loop | `sounds.py`, `panel.py` |
| `together.py` | what the game shares with the pack: settings, reports, updates |
| `crashlog.py`, `speech.py`, `dialog.py`, `updates.py` | the log, safe speech, questions with buttons, new versions |
| `main.py` | this game's keys, words, menus and use of sounds | all of them |

`engine.py`, `waves.py`, `panel.py` and `shell.py` are the same, apart from
small fixes, in LED Basketball, LED Sub Chase, LED Tank Battle, LED Bowling,
LED Auto Race and LED Golf. Each game has its own copy, so each stands alone.

## The original and the extended games

Play starts the game chosen in the main menu, which is the original at first.
`gamemenu.py` makes that menu, and it is the same in all games that have it.
While the original is played, `App.original` is a `Handheld`. Methods of `App`
marked `or_original` pass their work to it. Menus, settings, speech and sound
are shared. `original.py` is the same in all games that have it.

The channels in `App.ALWAYS` are the sounds of the handheld. The
option Game sounds turns them off. All other channels are for blind players
and have their own option.

The rest of this page is about the extended games.

## The game's state

    ready -> charge -> flight -> roll -> show -> ready
      ^         |                          |
      +---------+                          +---> hole over -> ready
                                           +---> over

- `ready` and `hole over` wait without any clock.
- `charge` lasts as long as Space is held. Escape, or losing the window, goes
  back to `ready` without a stroke.
- A putt goes from `charge` to `roll`.
- `show` is a pause of one second.

`Rules` holds everything a kind of round may change.

## Places and courses

There is one system of places, in yards: x to the right and y from the tee
toward the green. The picture and the sounds use the same one, and it never
turns. `courses.py` holds each `Hole` as numbers: the cup, the green, the
middle of the fairway, the traps, the slope and the edges. `Hole.terrain()`
tells what any place is.

The holes of the short course are built from lanes 20 yards wide. The
challenge is the same nine holes with more traps and the full slope.

## A stroke

`work_out()` computes a whole stroke when it is made: where it lands, each
tenth of a yard that it rolls, and how it ends. It uses no chance. The `Shot`
is then only played back, so the picture, the sounds and the frame rate cannot
change it.

- Distance is the club's reach times the part of the 20 lights. The lie makes
  the reach smaller.
- Wind bends the flight. It never touches a putt.
- Water, sand and out of bounds end the stroke where the ball lands or rolls
  in.
- A slope bends a putt and makes it shorter or longer.
- The cup takes a ball that passes within about a foot, if it would have run
  only a little farther.

`drop()` goes back along the ball's path from the water to the first place
with two dry yards around it.

## What the player is told

`scan()` gives the ground at the landing place of each light. The picture
draws its dots at the same places. The words, the sounds and the picture all
leave out the same thing: what the wind will do.

## Time

`update(seconds)` cuts time into steps of a hundredth of a second and calls
`tick()` for each. The rules never look at a clock, a key or a sound device.
So the same presses at the same steps with the same seed always give the same
game. A test plays one game at several frame rates and compares them.

The main loop uses `time.perf_counter`, runs several hundred times a second,
and never catches up by more than a tenth of a second. The picture is drawn at
most 60 times a second, and only when something has changed.

## Events

The rules add to `events` when something happens. `main.py` reads them after
each step. Events make sounds and words, and never change the rules. A test
plays the same game with sounds on, in mono and off, and checks that nothing
differs.

## Sound

Each kind of sound has its own channel. A new sound takes the place of the old
one in its channel, and nothing is ever queued, so no sound comes late. The
mixer's buffer is 256 samples, about 6 thousandths of a second. The delay of a
real sound card has not been measured.

`play(..., side=)` places a sound. In stereo that is a place between the ears.
In mono, `with_ticks()` adds ticks that can be counted.

If the sound device does not open, the game says so, goes on in silence and
offers to try again.

## Speech

`make_speaker()` is LED Football's, using accessible_output2. `announce()`
waits until a result's sounds are over. Questions are answered at once, and
`duck` makes the game softer while they are.

## Stopping

Losing the window, Escape and F1 open the game menu. No time passes there, and
held keys are let go. Going on counts in for just over a second.

## Settings and high scores

`PAGES` lists the menu pages and `OPTIONS` lists every choice with its values
and default. Settings and high scores are two JSON files. They are written to
a new file which then replaces the old one. Values that make no sense are
ignored when they are read.

## The picture and the help page

The picture is made of lights, seven-segment digits and simple shapes. Each
kind of thing has its own shape as well as its own colour. `assets/help.html`
is made from README.md and ACCESSIBILITY.md by `make_help.py`.
