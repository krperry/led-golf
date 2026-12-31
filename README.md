# LED Golf

Bandai's golf handheld, which Tandy sold as Championship Electronic Golf, made
again for blind and sighted players. You can play it entirely by ear. Sighted
players get a course made of lights. Both play the same game by the same
rules.

It has one button. The longer you hold it, the farther the ball goes.

Play starts the original. To play the newer games, set Game type in the main
menu to extended.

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

New to the game? Open Help, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## How to play

The course is a line of 21 lights. From the tee there are 4 lights of fairway,
then out of bounds. More fairway and water follow, then more fairway and sand.
The green has 3 lights, and then comes the cup.

Hold Space, and the power climbs from 1 to 11 lights. After 11 it starts at 1
again. Let go, and the ball moves as many lights. Escape stops a stroke that
you do not want.

You hear a tick for each light of power, and every fifth is stronger. A tick
also tells where the ball would stop: it is dry on the fairway, it splashes
for water, hisses for sand, buzzes for out of bounds, and rings on the green.
The cup is a high double bell.

The ball flies over water, sand and out of bounds. Only the light where it
stops counts. Water and out of bounds cost one more stroke. From out of bounds
you go back to where you were, and from water one light. Out of the sand the
ball goes only half as far.

If a stroke is too long, the ball comes back from the cup. So the ball must
stop right at the cup.

There are nine holes, and par is 36. Holes of par 3 start at the second tee,
near the water. After each hole press Space for the next one.

To ask: D for the way to the cup, B for what lies ahead, L for where the ball
lies, H for the hole, S for the score, and G for everything.

| Key | What it does |
|---|---|
| Space bar | Hold it for the power, and let go to hit the ball. After a hole: go on. |
| D | How far the cup is |
| B | What lies ahead, and how far |
| L | Where the ball lies |
| H | The hole and its par |
| S | Strokes |
| G | Everything about the game |
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Take back a stroke that has only begun, or stop the game and open the game menu |

## Choose a game

The main menu has these lines, in this order:

1. **Play** starts the chosen game at once.
2. **Game type** is original or extended. Original is the game of the
   handheld. Extended has the newer games.
3. **Extended game** chooses one of the newer games. This line is there only
   when Game type is extended.
4. **Options** has the options of that type.
5. **High scores**, **Settings** and **Help** come last.

The game remembers what you chose, also the next time you start it.

## Options of the original

- **Speed:** regular, half speed, 50 percent faster or super fast
- **Golfers:** 1 or 2
- **Distance by luck, as in 1978:** off or on
- **Ticks tell where the ball would stop:** on or off

Only games with the original's own choices, which are named first, count for
its high scores.

The sounds and speech for blind players are on at first. Turn them off in
Settings, under Sounds for blind players, and only the sounds of the handheld
are left.

[RESEARCH.md](RESEARCH.md) says how the original was studied and what is not
known.

## How to play the extended games

Set Game type to extended, and choose one under Extended game. Their practice
is in Options, under Practice.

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

## Keys of the extended games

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
| Backspace, or Grave (`) | The last message again |
| F1 | What to do now. Press it again for the full help page. |

The question keys never change the game and never count as a stroke.

## Rules of the extended games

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

## Clubs of the extended games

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

## The extended games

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

## Options of the extended games

The Custom round uses these, and most of the practice uses Power climbs. The
other rounds have settings of their own.

- **Course:** nine holes; nine holes, challenge; eighteen holes. At first nine
  holes.
- **Players:** 1, 2, 3 or 4. At first 1.
- **Power climbs:** slow; regular; fast. At first regular.
- **Bell at the cup's power:** on at first
- **Choose clubs:** myself; for me. At first myself.
- **Wind:** off at first
- **A hole ends at:** 3 over par; 5 over par; 10 over par. At first 5 over
  par.
- **Two players count:** strokes; holes won. At first strokes.
- **Practice:** Guided first hole; Swings; Aiming; Flat putts; Sloped putts;
  Trouble; Practice guide.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### The original game

| Control | What it does |
| --- | --- |
| A | Hold it for the power, and let go to hit the ball. After a hole: go on. |
| B | While you hold A: no swing. |
| X | How far the cup is. |
| Y | What lies ahead, and how far. |
| Left bumper | Where the ball lies. |
| Right bumper | The hole and its par. |
| Left trigger | Everything about the game. |
| Right trigger | Strokes. |

### The extended games

| Control | What it does |
| --- | --- |
| Directional pad or left stick, left and right | Choose the lane, or turn the aim: 3 degrees at a time, 1 degree on the green. |
| Directional pad or left stick, up and down | A longer or a shorter club, with its name and how far it goes. |
| A | Hold for the power, and let go to swing. After a hole: go on. |
| B | While you hold A: no swing. |
| X | The cup: bells on its side, then the distance and how many lights reach it. |
| Y | Scan the ground along your aim: a sound for each light, then the words. |
| Left bumper | Hold it and press left or right to turn the aim by 1 degree. |
| Right bumper | The hole: par, length, the cup and every trap ahead. |
| Left trigger | Your lie: what the ball lies on. |
| Right trigger | Wind and slope. |
| Right stick, up and down | Choose one of these, and press the stick to do it: Your club, and how far each light goes; Score; The score card; Everything. |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices and high scores in `%APPDATA%\LED Golf`.

- Sounds for blind players: on or off. When off, a game has only the game
  sounds and no speech.
- Game sounds: on or off. These are all the other sounds in a game. When off,
  the sounds for blind players and the opening announcement do not change.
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

- `classic.py`: the rules of the original, with no sound, picture or keys
- `handheld.py`: the keys, words and sounds of the original
- `original.py`: starts the original or an extended game
- `game.py`: the rules of the extended games
- `courses.py`: every hole, as numbers
- `engine.py`: the steady clock under the rules
- `gamemenu.py`: the main menu, with the games and their options
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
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

This is a fan-made game. It is not connected with Bandai or Tandy, and
contains no part of their programs, manuals, recordings or artwork.
