# StopWatch app

This is a simple clock, stopwatch and timer app built with [Flet](https://flet.dev/).

It is a demonstration project for students. It shows how to:

- **set up a standard multipage app**, with a navigation bar to change pages. Start with
  `main.py`
- **use timers inside an app**, so that several can run at once while the buttons still
  work, using `async` and `await`. Start with `timekeeping.py`, then `timerview.py`

## Features
- Three page app for local time, stopwatch and multiple timers
- Create, start, pause, reset, and delete timers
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

### pip

If you would rather not use uv, you need Python 3.10 or later. Make a virtual environment:

```
python -m venv .venv
```

Activate it with `.venv\Scripts\activate` on Windows, or `source .venv/bin/activate` on
macOS and Linux. Then install Flet and run the app:

```
pip install "flet[all]==1.2.0"
flet run
```

For the other `flet` and `python` commands on this page, leave out `uv run`.

### More help

- [Installing Flet](https://flet.dev/docs/getting-started/installation)
- [Running a Flet app](https://flet.dev/docs/getting-started/running-app)
- [Testing on a phone](https://flet.dev/docs/getting-started/testing-on-mobile), without building the app

## How the code is organised

- `timekeeping.py` measures time, with no knowledge of the screen
- `homeview.py`, `stopwatchview.py` and `timerview.py` are the three pages.
  Each has an async loop that redraws the time, then sleeps so that other code can run
- `helpers.py` converts between seconds and text
- `main.py` puts the pages together and starts the app

## Change the icons

The icons are drawn as SVG files in the `icons` folder. `icon.svg` is the main one.
`icon_small.svg` has clock hands instead of digits, because digits are too small to read
in the window's title bar.
After changing one, make the icon files in `src/assets` again with:

```
uv run icons/make_icons.py
```

Without uv, use `pip install pillow resvg-py` and then `python icons/make_icons.py`.

## Run the tests

```
uv run python -m unittest discover -s tests
```

- `test_timekeeping.py` and `test_helpers.py` check one small piece of code at a time
- `test_app.py` uses the whole app by clicking and typing, through the pretend window in
  `fake_window.py`, so nothing opens on the screen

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

The finished app goes in the `build` folder. The guides explain how to sign an app and
put it in an app store.

## Licence

You can use, change and share this code under the [MIT licence](LICENSE).
