# StopWatch app

This is a simple clock, stopwatch and timer app built with [Flet](https://flet.dev/).

It is a demonstration project for students. It shows how to:

- **set up a standard multipage app**, with a navigation bar to change pages. Start with
  `app.py`
- **use timers inside an app**, so that several can run at once while the buttons still
  work, using `async` and `await`. Start with `timekeeping.py`, then `timerview.py`
- **write the same app in two styles**, procedural and declarative, so that you can
  [compare them](#two-versions-of-the-same-app)

## Features
- Three page app for local time, stopwatch and multiple timers
- World clock: add cities to see the time there
- Create, start, pause, reset, and delete timers
- An alarm when a timer finishes, whichever page is on the screen
- Start, stop, lap, and reset the stopwatch
- User-friendly interface with intuitive controls

## Run the app

### uv

[Install uv](https://docs.astral.sh/uv/getting-started/installation/) first. It gets
everything else the app needs, including Python, the first time you run it.

Run as a desktop app:

```
uv run flet run
```

Run as a web app:

```
uv run flet run --web
```

These run the procedural version. To run the declarative one, add its file name:

```
uv run flet run src/main_declarative.py
```

### pip

If you would rather not use uv, you need Python 3.10 or later. Make a virtual environment:

```
python -m venv .venv
```

Activate it with `.venv\Scripts\activate` on Windows, or `source .venv/bin/activate` on
macOS and Linux. Then install Flet and run the app:

```
pip install "flet[all]==1.2.0" flet-audio==1.2.0 tzdata
flet run
```

For the other `flet` and `python` commands on this page, leave out `uv run`.

### More help

- [Installing Flet](https://flet.dev/docs/getting-started/installation)
- [Running a Flet app](https://flet.dev/docs/getting-started/running-app)
- [Testing on a phone](https://flet.dev/docs/getting-started/testing-on-mobile), without building the app

## How the code is organised

```
src/
  main.py               starts the procedural version
  main_declarative.py   starts the declarative version
  procedural/           app.py, homeview.py, stopwatchview.py, timerview.py
  declarative/          app.py, homeview.py, stopwatchview.py, timerview.py
  timekeeping.py        measures time, with no knowledge of the screen
  worldtime.py          works out the time in other cities
  alarm.py              plays a sound and shows a message when a timer finishes
  helpers.py            converts between seconds and text
  window.py             sets the window's title, size and icon
```

In each version, `app.py` puts the pages together, and the other three files are the pages.
Both versions share `timekeeping.py`, `worldtime.py`, `alarm.py`, `helpers.py` and
`window.py`. They can, because none of those files needs to know how the pages are drawn.

## Two versions of the same app

Both versions look the same and do the same things. The difference is how the screen is
kept up to date:

- **Procedural**: when something happens, your code changes each part of the screen that
  needs to change
- **Declarative**: when something happens, your code changes the data. You have already
  described how the page should look for any data, so Flet works out what to change

Here is the stopwatch being started in each style:

```python
# Procedural: change the stopwatch, then every control that it affects
self.stopwatch.start()
self.start_stop_button.content = "Stop"
self.lap_button.disabled = False
self.reset_button.disabled = True
```

```python
# Declarative: change the data...
self.stopwatch.start()
self.running = True

# ...and the page is described in terms of the data
ft.FilledButton("Stop" if running else "Start", on_click=state.start_stop)
ft.FilledTonalButton("Lap", on_click=state.record_lap, disabled=not running)
```

### The procedural version

Each box below `main()` is a class. An object is made once and then changed, so it holds both its data
and its controls. All three pages exist all the time, and only the chosen one is visible.

```mermaid
flowchart TD
    main["main()"] --> App["App<br>shows the chosen page"]
    App --> HomeView["HomeView<br>clock, and list of cities"]
    HomeView --> CityCard["CityCard<br>one for each city"]
    App --> StopwatchView["StopwatchView<br>stopwatch and buttons"]
    App --> TimerView["TimerView<br>box for adding timers"]
    StopwatchView --> LapCard["LapCard<br>one for each lap"]
    TimerView --> TimerCard["TimerCard<br>one for each timer"]
    StopwatchView -.->|uses| Stopwatch(["Stopwatch"])
    TimerCard -.->|uses| Countdown(["Countdown"])
    TimerCard -.->|rings| Alarm(["Alarm"])
    subgraph shared ["timekeeping.py"]
        Stopwatch
        Countdown
    end
```

A click goes to a method, which changes the controls itself:

```mermaid
flowchart LR
    click["Click Start"] --> method["Method changes<br>the stopwatch"] --> controls["Method changes<br>each control"] --> screen["Flet updates<br>the screen"]
```

### The declarative version

Each square box is a function, called a component, that describes part of the page. Flet
calls it again whenever its data changes. The rounded boxes hold the data.

```mermaid
flowchart TD
    main["main()"] --> App["App<br>describes the chosen page"]
    App --> HomePage["HomePage<br>clock, and list of cities"]
    HomePage --> CityCard["CityCard<br>one for each city"]
    App -.->|keeps| cities(["cities<br>list of names"])
    App --> StopwatchPage["StopwatchPage<br>buttons"]
    App --> TimerPage["TimerPage<br>box for adding timers"]
    StopwatchPage --> ElapsedTime["ElapsedTime<br>only this redraws quickly"]
    StopwatchPage --> LapCard["LapCard<br>one for each lap"]
    TimerPage --> TimerCard["TimerCard<br>one for each timer"]
    TimerCard --> RemainingTime["RemainingTime<br>only this redraws quickly"]
    App -.->|keeps| StopwatchState(["StopwatchState<br>running, laps"])
    App -.->|keeps| TimersState(["TimersState<br>list of timers"])
    TimersState -.->|holds| TimerState(["TimerState<br>running, finished"])
    StopwatchState -.->|uses| Stopwatch(["Stopwatch"])
    TimerState -.->|uses| Countdown(["Countdown"])
    App -.->|rings| Alarm(["Alarm"])
    subgraph shared ["timekeeping.py"]
        Stopwatch
        Countdown
    end
```

Only the chosen page exists, so `App` keeps the data. If a page kept its own, changing page
would lose it. `App` also watches for timers finishing, because the timer page may not be
there to do it.

A click goes to a method, which changes only the data:

```mermaid
flowchart LR
    click["Click Start"] --> method["Method changes<br>the data"] --> component["Flet calls the<br>component again"] --> screen["Flet updates<br>what is different"]
```

### Where to look

| | Procedural | Declarative |
| --- | --- | --- |
| A page is | a class | a function marked `@ft.component` |
| The data is | in the page's object | in a class marked `@ft.observable`, or in `ft.use_state` |
| To change the screen | change the controls | change the data |
| To change page | make one page visible and hide the others | describe a different page |
| A redrawing loop starts | in `did_mount`, or when you click Start | in `ft.use_effect` |
| Good because | each step is there to read, in order | the screen can't disagree with the data |
| Harder because | it is easy to forget a control | you need to know when Flet calls your functions |

### Speed

In normal use you can't tell them apart: both redraw a running stopwatch about 60 times a
second. But the declarative version does more work for each change, because Flet describes
the page again and compares it with the last description.

With 100 laps on the page, clicking Start or Stop took about 15 ms in the procedural version
and 90 ms in the declarative one, as it described all 100 cards again. Putting `@ft.memo`
above `LapCard` tells Flet to skip the cards that haven't changed, which cut it to about
11 ms. These times are from one Windows computer, so yours will differ.

### Which to use

The procedural version is the easier one to start with. The declarative style is also how
web tools such as React work.

## Change the icons

The icons are drawn as SVG files in the `icons` folder. `icon.svg` is the main one.
`icon_small.svg` has clock hands instead of digits, because digits are too small to read
in the window's title bar.
After changing one, make the icon files in `src/assets` again with:

```
uv run icons/make_icons.py
```

Without uv, use `pip install pillow resvg-py` and then `python icons/make_icons.py`.

## The alarm

The alarm plays at the device's media volume. On a phone, keep the app on
the screen if you need to hear it: a few seconds after you change to another app, Android
stops this one from starting a sound. The message is there when you come back. A real alarm
clock app asks the phone itself to ring.

On Linux, Flet needs [a few extra steps](https://flet.dev/docs/services/audio/) to play sound.

To change the sound, edit the numbers in `sounds/make_alarm.py` and run:

```
uv run sounds/make_alarm.py
```

## Run the tests

```
uv run python -m unittest discover -s tests
```

- `test_timekeeping.py`, `test_worldtime.py` and `test_helpers.py` check one small piece of code at a time
- `app_tests.py` uses the whole app by clicking and typing, through the pretend window in
  `fake_window.py`, so nothing opens on the screen
- `test_procedural.py` and `test_declarative.py` run `app_tests.py` on each version, to
  show that both do the same things

## Build the app

This makes an app that people can use without installing Python. Some kinds can only be
built on one type of computer. The first build is slow, because Flet downloads the tools
it needs. Add `-v` to see what it is doing.

| For | Command | Build it on | Guide |
| --- | --- | --- | --- |
| Android | `uv run flet build apk` | Windows, macOS or Linux | [Android](https://flet.dev/docs/publish/android/) |
| iOS | `uv run flet build ipa` | macOS | [iOS](https://flet.dev/docs/publish/ios/) |
| macOS | `uv run flet build macos` | macOS | [macOS](https://flet.dev/docs/publish/macos/) |
| Linux | `uv run flet build linux` | Linux, or WSL on Windows | [Linux](https://flet.dev/docs/publish/linux/) |
| Windows | `uv run flet build windows` | Windows, with Visual Studio | [Windows](https://flet.dev/docs/publish/windows/) |
| Web | `uv run flet build web` | Windows, macOS or Linux | [Web](https://flet.dev/docs/publish/web/static-website/) |

These build the procedural version. To build the declarative one, add
`--module-name main_declarative`.

The finished app goes in the `build` folder. The guides explain how to sign an app and
put it in an app store.

GitHub can build the Windows app for you, so you don't need Visual Studio. In your own
copy of this project on GitHub, choose **Actions** (turn it on if GitHub asks), **Windows
app**, then **Run workflow**. When it finishes, download the app from the bottom of the
run's page. The steps are in `.github/workflows/windows.yml`.

## Licence

You can use, change and share this code under the [MIT licence](LICENSE).
