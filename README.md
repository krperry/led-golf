# LED Golf

Golf in the style of the LED handhelds of the late 1970s. Choose your aim,
hold one key for the power, let go, and hear the ball fly, land and roll
toward the cup. You can play it entirely by ear. Sighted players get a course
made of lights. Both play the same game by the same rules.

There is a short course with nine holes and three lanes, and a long course
with eighteen holes, wind and a bag of clubs. Up to four people can play at
one computer.

## Start

On Windows, download the installer from the [latest
release](https://github.com/krperry/led-golf/releases/latest) and run it. You
do not need Python or an administrator password. The installer is not signed,
so Windows may warn about it.

To run from the source code instead, install [uv](https://docs.astral.sh/uv/)
and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Practice, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## How to play

1. Listen to the hole. Press H for the whole of it, or B to scan the ground
   along your aim.
2. Aim with Left and Right Arrow. A bell means straight at the cup, or at its
   lane.
3. Hold the Space bar. The power climbs through 20 lights. Let go to swing.
4. Do it again from where the ball lies, until it drops into the cup.

Nothing hurries you before a stroke. In most games one light of the power has
a bell in it, and a mark on the screen. That power just reaches the cup, on
flat ground and without wind. It does not know about water and sand on the
way.

## Keys

| Key | What it does |
|---|---|
| Left and Right Arrow | Choose the lane, or turn the aim: 3 degrees at a time, 1 degree on the green |
| Shift with Left or Right Arrow | Turn the aim 1 degree |
| Up and Down Arrow | A longer or a shorter club, with its name and how far it goes |
| Space bar | Hold for the power, and let go to swing. After a hole: go on. |
| Escape | While you hold Space: no swing. Otherwise: stop the game and open the game menu. |
| B | Scan the ground along your aim: a sound for each light, then the words |
| H | The hole: par, length, the cup and every trap ahead |
| D | The cup: bells on its side, then the distance and how many lights reach it |
| L | Your lie: what the ball lies on |
| C | Your club, and how far each light goes |
| W | Wind and slope |
| S | Score |
| Tab | The score card |
| G | Everything |
| Backspace | The last message again |
| F1 | What to do now. Press it again for the full help page. |

The question keys never change the game and never count as a stroke.

## Rules

- Each swing is one stroke. A swing that you stop with Escape is none.
- Twice as many lights go twice as far. After it lands, the ball rolls on for
  about a tenth of the way.
- **Water:** one more stroke. You go on at the last dry place under the ball's
  path, a little back from the edge. Flying over water is fine.
- **Out of bounds:** one more stroke. You play again from the same place.
- **Rough:** clubs go three quarters as far, and a rolling ball soon stops.
- **Sand:** clubs go half as far, but a wedge goes four fifths. A ball that
  lands in sand stays there.
- **The cup:** the ball must reach it, but not too fast. A ball that is too
  fast runs over the edge and on.
- A hole ends at five strokes over par, even if the ball is not in the cup.
  The score card marks it. You can choose another limit in a custom round.
- With more than one player, the one farthest from the cup plays next. At the
  tee, players go in order.
- There is no luck in a stroke. The same aim and power from the same place
  always do the same. The wind is drawn once for each hole and does not change
  on it.

These are simple rules for a small game, not the official rules of golf.

## Clubs

| Club | Full power |
|---|---|
| Driver, only from the tee | 240 yards |
| Wood | 200 yards |
| Long iron | 165 yards |
| Mid iron | 125 yards |
| Wedge | 70 yards |
| Putter, on the green and the short grass beside it | 10 to 120 feet |

Before each stroke the game hands you the shortest club that gets there. Up
and Down Arrow choose another one. In a custom round you can let the game
choose every time.

The putter fits itself to the distance, so a short putt has small steps.

## Kinds of rounds

- **Nine holes:** the short course, par 36. You aim at one of three lanes.
  This is a good first game.
- **Nine holes, challenge:** more traps, steeper greens, a faster power, a cup
  that forgives less, and no bell.
- **Eighteen holes:** the long course, par 72. The holes bend and the wind
  blows.
- **Daily challenge:** nine holes of the long course, chosen by the date. They
  are the same for everyone on that day. It needs no network.
- **Two players:** the short course, taking turns.
- **Custom round:** the course, one to four players, the speed of the power,
  the bell, clubs, wind, and the limit for a hole. Two players may count holes
  won in place of strokes.
- **Practice:** a guided first hole, swings, aiming, flat putts, sloped putts
  and trouble. Practice has no score.

## Settings

The game remembers your choices and high scores in `%APPDATA%\LED Golf`.

- Sounds for blind players: on or off. When off, a game has only the arcade
  sounds and no speech.
- Announcements: full, short or off
- Speakers: stereo or mono. Mono takes the pan away. The notes still tell left
  from right.
- Sound delay: makes up for headphones that play late. Wireless ones often do.
  The game then uses the power that you heard when you let go.
- Volumes: a master volume and one for each kind of sound. Each can be turned
  off.
- Display: brightness, high contrast, full screen. The window can be any size.
- Opening announcement: on, off, or play it now
- Try the sound device again: if it did not open at the start
- Restore the default settings: asks first

Settings change what you hear and see. They never make the game easier. Your
screen reader sets the volume of the speech.

## Menus

Use Up and Down Arrow or Tab, then Enter or Right Arrow. Left Arrow or Escape
goes back. The mouse also works, but is never needed. Leaving the window stops
the game. When you go on, three ticks count you in.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it, and it
can be turned off or played again in Settings. The words are in
`assets/announcement.txt`. This makes `assets/welcome.wav` from them:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and the last
line as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call shout.wav

The other sounds in it are made by `sounds.py`. There is no music. If the file
is missing, the game's own speech welcomes you.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDGolfSetup-<version>.exe` with Inno Setup 6. The installer needs
no administrator password, and players do not need Python. If Inno Setup is
not in `C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer, and publishes it on GitHub with the
changelog's part as the notes. You need the [GitHub command
line](https://cli.github.com/).

## Files

- `game.py`: the rules, with no sound, picture or keys
- `courses.py`: every hole, as numbers
- `engine.py`: the steady clock under the rules
- `main.py`: this game's keys, words and use of sounds
- `shell.py`: menus, speech, settings and the window
- `sounds.py` and `waves.py`: every sound, made from arithmetic
- `picture.py` and `panel.py`: the drawing
- `make_announcement.py`, `make_icon.py` and `make_help.py`: make the files in
  `assets`
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md),
[TESTING.md](TESTING.md), [CHECKLIST.md](CHECKLIST.md),
[CHANGELOG.md](CHANGELOG.md) and [ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

LED Golf is open source under the [MIT License](LICENSE). It is by Ken Perry
and builds on [LED Baseball](https://github.com/krperry/led-baseball) and [LED
Football](https://github.com/krperry/mattal-football).

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

This is a new game in the style of the late 1970s. It is not connected with
Mattel or any other maker, and contains no part of their programs, manuals or
artwork.
