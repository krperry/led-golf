# Changelog

The version is in `main.py` and `pyproject.toml`, and a test checks that they
match.

## 1.4.0, 30 December 2026

- Works with a game controller, in the menus and in the games. The part Game
  controller in the help tells what each button does, and so does Controller
  buttons in the Help menu. The keyboard works as before.
- The controller vibrates with what happens in a game. Controller vibration,
  in Settings, turns that off.

## 1.3.0, 29 December 2026

- Settings has a new line, Game sounds. Three kinds of sound can now each be
  on or off: the opening announcement, the sounds for blind players, and the
  game sounds. Turning one off never changes the other two.
- The opening announcement fits everybody. It no longer talks about listening.

## 1.2.0, 25 December 2026

- The main menu now has Game type, which is original or extended. Play
  starts the original, or the extended game that is chosen in the line after
  Game type. Options has only the options of that type.
- The newer kinds of game are now called the extended games.

## 1.1.0, 25 December 2026

- The game now plays like Bandai's golf handheld, which Tandy sold as
  Championship Electronic Golf. It has one button and one course of 21 lights.
  The course, the speeds and the sounds were taken from a video.
- The sounds and speech for blind players are on. Turn them off in Settings,
  and only the sounds of the original are left.
- Options for speed and more. The original's own choices come first.
- The games of version 1.0.1 are still here. Choose them in Options, under
  Kind of game.

## 1.0.1, 24 December 2026

- Up and Down Arrow now choose the club in every round. On the nine-hole
  course they only made a sound, and said nothing.
- The game still hands you a fitting club before each stroke. In a custom
  round you can let it choose every time.
- If there is no longer or shorter club, the game says so.

## 1.0.0, 24 December 2026

The first version. The automatic tests pass, but blind players have not tested
it yet, and their reports are very welcome.

- A short course with nine holes, three lanes and a harder challenge
- A long course with eighteen holes, wind, slopes and six clubs
- A daily challenge, and rounds for one to four players
- A scan that lets you hear the ground before you swing
- Practice for swings, aiming, putts and trouble, and a guided first hole
- Speech through JAWS, NVDA, other screen readers or Windows
- Stereo or mono, with a note for every side
- Practice, sound lessons and a sound quiz
- An opening announcement and the script that makes it
- A Windows installer
- Open source under the MIT License
