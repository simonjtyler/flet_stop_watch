# StopWatch app

This is a simple stopwatch and timer app built with [Flet](https://flet.dev/) using async/await for concurrency.

## Features
- Three page app for local time, stopwatch and multiple timers
- Create, start, pause, reset, and delete timers
- Start, stop, lap, and reset the stopwatch
- User-friendly interface with intuitive controls

## Run the app

### uv

Run as a desktop app:

```
uv run flet run
```

Run as a web app:

```
uv run flet run --web
```

### Poetry

Install dependencies from `pyproject.toml`:

```
poetry install
```

Run as a desktop app:

```
poetry run flet run
```

Run as a web app:

```
poetry run flet run --web
```

For more details on running the app, refer to the [Getting Started Guide](https://flet.dev/docs/getting-started/).

## How the code is organised

- `timekeeping.py` measures time, with no knowledge of the screen
- `homeview.py`, `stopwatchview.py` and `timerview.py` are the three pages.
  Each has an async loop that redraws the time, then sleeps so that other code can run
- `helpers.py` converts between seconds and text
- `main.py` puts the pages together and starts the app

## Change the icons

The icons are drawn as SVG files in the `icons` folder: `large.svg` has the full detail,
and `medium.svg` and `small.svg` are simpler so that they stay clear at small sizes.
`android.svg` leaves room around the edge, because Android cuts icons to a circle.
After changing one, make the icon files in `src/assets` again with:

```
uv run icons/make_icons.py
```

## Run the tests

```
uv run python -m unittest discover -s tests
```

- `test_timekeeping.py` and `test_helpers.py` check one small piece of code at a time
- `test_app.py` uses the whole app by clicking and typing, through the pretend window in
  `fake_window.py`, so nothing opens on the screen

## Build the app

### Android

```
flet build apk -v
```

For more details on building and signing `.apk` or `.aab`, refer to the [Android Packaging Guide](https://flet.dev/docs/publish/android/).

### iOS

```
flet build ipa -v
```

For more details on building and signing `.ipa`, refer to the [iOS Packaging Guide](https://flet.dev/docs/publish/ios/).

### macOS

```
flet build macos -v
```

For more details on building macOS package, refer to the [macOS Packaging Guide](https://flet.dev/docs/publish/macos/).

### Linux

```
flet build linux -v
```

For more details on building Linux package, refer to the [Linux Packaging Guide](https://flet.dev/docs/publish/linux/).

### Windows

```
flet build windows -v
```

For more details on building Windows package, refer to the [Windows Packaging Guide](https://flet.dev/docs/publish/windows/).