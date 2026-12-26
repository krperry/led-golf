# Research

The game that Play starts is Bandai's golf handheld, which Tandy sold as
Championship Electronic Golf. This says what is known about it, how it was
found, and what is a guess.

## Sources

Read on 24 and 25 December 2026:

- **Video:** [YouTube,
  q9yU3_AyYpM](https://www.youtube.com/watch?v=q9yU3_AyYpM), two whole holes
  on Tandy's version, used for the course, the speeds and the sounds
- [Mini-Arcade on Championship
  Golf](https://www.miniarcade.com/bandai/ledgolf.php)
- [Handheld Empire on Tandy's Championship Electronic
  Golf](https://handheldempire.com/game.jsp?game=1595&position=22)
- [Classic Game World Museum on the early Golfcompe, in
  Japanese](https://classicgameworldmuseum.com/kobetsu/%E3%82%B4%E3%83%AB%E3%83%95%E3%82%B3%E3%83%B3%E3%83%9A%EF%BC%88%E5%88%9D%E6%9C%9F%E3%83%90%E3%83%BC%E3%82%B8%E3%83%A7%E3%83%B3%EF%BC%89/)

## The versions

- Bandai sold Golfcompe in Japan. The museum gives 25 July 1978 for the early
  version and May 1979 for a new one.
- The museum describes the early version: nine holes with a par of 36,
  bunkers, a pond and out of bounds, and two players who take turns. The
  distance of a stroke was random.
- Mini-Arcade describes Tandy's Championship Golf, made by Bandai, with a
  question mark after the year 1979. Its only control was a button like a golf
  ball. The longer it was held, the farther the ball went.
- Handheld Empire lists Tandy's model 60-2148 with the year 1983, for one
  player, with one 9-volt battery.

These are different versions, and what is true of one may not be true of
another. The course here is that of the version in the video.

## How it plays

| Fact | Finding | Source |
|---|---|---|
| Lights | one line of 21: a tee, 4 of fairway, out of bounds, fairway, a second tee, fairway, water, fairway, sand, fairway, 3 of green, and the cup | video |
| Display | the strokes; at the tee, while you hold the button, the hole and its par | video |
| Button | hold it longer for a longer stroke | Mini-Arcade |
| Longest stroke in the video | 11 lights | video |
| The ball | a light in 0.36 s, and in 0.61 s on the green | video |
| Too far | the ball comes back from the cup | video |
| Holes | nine, with a par of 36 | the museum, for the early version |
| Stroke | about 4242 and 2121 Hz for 0.36 s | video |
| Step of the ball | about 3692 and 2217 Hz for 0.18 s | video |
| In the cup | about 3423 and 4177 Hz in turns for 2.3 s | video |

## Guesses

- How the power grows. Here it is one light more every 0.2 seconds, and after
  11 it starts again. This fits the two strokes in the video where the button
  can be seen: 2.3 seconds gave one light, and 0.4 seconds gave two. It may
  also have been luck, as in the version of 1978. That is an option here.
- What water, sand and out of bounds cost. No ball lands there in the video.
  Here water and out of bounds cost a stroke, and sand halves the next one.
- The par of each hole, and that holes of par 3 start at the second tee
- No manual was found. If you have one, please tell us.

## Not in the original

- Other speeds, and ticks that tell where the ball would stop
- The sounds that tell a blind player what the lights show, and all speech.
  One setting turns them off.

## The new kinds of game

They are not from any handheld. These are their own ideas:

- Every hole, trap and green
- Strokes without luck
- Three lanes, 20 lights, and a bell at the power that reaches the cup
- The scan, and the notes that tie the aim, the cup and the ball together
- The long course with wind, clubs and slopes, and the daily challenge
- The colours, shapes, layout and every sound

## Where everything here comes from

- **Rules, drawing and words:** written for this game.
- **Sounds:** made from arithmetic by `sounds.py` and `waves.py`. There are no
  recordings of any device, and no music.
- **Voice in the opening announcement:** the speech that comes with Windows.
- **Code for menus, speech and sound:** adapted from LED Baseball and LED
  Football, by the same author, under the MIT License.
- **Icon:** drawn by `picture.py`.

No program, picture or recording of the handheld is in this game. Its sounds
are made again from arithmetic. The video was only used to measure.
