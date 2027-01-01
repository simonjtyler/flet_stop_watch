"""A pretend window, so that tests can use the whole app without opening a real one.

Flet normally sends the page to a window, and the window sends clicks back. FakeWindow
takes the window's place. It finds things by the words on them, as a person would.
"""

import asyncio

import flet as ft
import msgpack
from flet.components.component import Component
from flet.controls.context import _context_page
from flet.messaging.connection import Connection
from flet.messaging.protocol import (
    MessageAction,
    configure_encode_object_for_msgpack,
    decode_ext_from_msgpack,
)
from flet.messaging.session import Session
from flet.pubsub.pubsub_hub import PubSubHub

# The declarative version redraws just after a click, not during it
REDRAW_WAIT = 0.03  # seconds


class FakeWindow(Connection):
    """Opens the app, then clicks, types and reads what is shown."""

    def __init__(self, main):
        super().__init__()
        self.loop = asyncio.get_running_loop()
        self.pubsubhub = PubSubHub()
        self._received = ""  # everything the app has sent, as one long string
        self.sounds_played = 0
        self._session = Session(self)
        self.page = self._session.page
        _encode(self._session.get_page_patch())  # a window gets the empty page first
        _context_page.set(self.page)  # how components find the page they are on
        main(self.page)

    async def click(self, words):
        """Click the first button, tab or icon with these words on it."""
        for control in self._visible_controls():
            if words in _words_on(control) and getattr(control, "on_click", None):
                await self._session.dispatch_event(control._i, "click", None)
                await asyncio.sleep(REDRAW_WAIT)
                return
        await self._click_tab(words)

    async def type(self, label, text):
        """Replace the text in the box with this label."""
        for control in self._visible_controls():
            if isinstance(control, ft.TextField) and control.label == label:
                self._session.apply_patch(control._i, {"value": text})
                await self._session.dispatch_event(control._i, "change", text)
                await asyncio.sleep(REDRAW_WAIT)
                return
        raise AssertionError(f"There is no box labelled {label!r}")

    async def choose(self, label, option, delay=0):
        """Choose an option from the drop-down list with this label.

        delay is the time in seconds between the list changing and the app being told.
        """
        for control in self._visible_controls():
            if isinstance(control, ft.Dropdown) and control.label == label:
                if option not in [offered.key for offered in control.options]:
                    raise AssertionError(f"{option!r} is not in the list {label!r}")
                self._session.apply_patch(control._i, {"value": option, "text": option})
                await asyncio.sleep(delay)
                await self._session.dispatch_event(control._i, "select", option)
                await asyncio.sleep(REDRAW_WAIT)
                return
        raise AssertionError(f"There is no list labelled {label!r}")

    async def close(self):
        """Close the window, which ends the app."""
        await asyncio.sleep(0.05)  # time for the app to finish what it was doing
        self._session.close()
        await asyncio.sleep(0.05)  # time for the app to hear about it

    def shows(self, words):
        """Whether these words are on the page, and the app has sent them.

        If the same words were sent earlier in the test, this can't tell whether the app
        remembered to send them again.
        """
        on_page = any(words in _words_on(c) for c in self._visible_controls())
        return on_page and words in self._received

    def times(self):
        """All the times on the page, such as 00:01:30.0, from top to bottom."""
        texts = [c.value for c in self._visible_controls() if isinstance(c, ft.Text)]
        return [text for text in texts if text.count(":") == 2]

    async def wait_for(self, words, seconds=2):
        """Wait until the words are shown. Fail if they take too long."""
        for _ in range(seconds * 100):
            if self.shows(words):
                return
            await asyncio.sleep(0.01)
        raise AssertionError(f"{words!r} was not shown within {seconds} seconds")

    def send_message(self, message):
        """Flet calls this to send something to the window."""
        body = _encode(message.body)
        self._received += str(body)
        if message.action == MessageAction.INVOKE_METHOD:
            if body["name"] == "play":
                self.sounds_played += 1
            # The app waits for an answer to requests such as focus(), so say "done"
            self._session.handle_invoke_method_results(
                body["control_id"], body["call_id"], None, None
            )

    async def _click_tab(self, words):
        bar = self._view().navigation_bar
        for index, tab in enumerate(bar.destinations):
            if tab.label == words:
                self._session.apply_patch(bar._i, {"selected_index": index})
                await self._session.dispatch_event(bar._i, "change", index)
                await asyncio.sleep(REDRAW_WAIT)
                return
        raise AssertionError(f"There is nothing to click called {words!r}")

    def _visible_controls(self):
        view = self._view()
        yield from _walk(view.appbar)
        for control in view.controls:
            yield from _walk(control)
        for message in self.page._dialogs.controls:
            yield from _walk(message)

    def _view(self):
        """What fills the window: the two bars and the controls between them."""
        views = _contents(self.page.views)
        return _contents(views[0] if isinstance(views, list) else views)


def _encode(data):
    """Turn data into bytes and back, leaving what a real window would receive.

    This can't be skipped. Flet notes what it has sent as it makes the bytes, and
    uses that to work out what has changed next time.
    """
    data = msgpack.packb(
        data, default=configure_encode_object_for_msgpack(ft.BaseControl)
    )
    return msgpack.unpackb(data, ext_hook=decode_ext_from_msgpack, strict_map_key=False)


def _contents(control):
    """Give what a component describes. Anything else is already what it seems."""
    while isinstance(control, Component):
        control = control._b
    return control


def _walk(control):
    """Give a control and everything inside it, leaving out what is hidden."""
    control = _contents(control)
    if not control.visible:
        return
    yield control
    inside = [getattr(control, name, None) for name in ("title", "content")]
    inside += getattr(control, "controls", [])
    inside += getattr(control, "actions", [])
    for child in inside:
        if isinstance(child, (ft.Control, Component)):
            yield from _walk(child)


def _words_on(control):
    names = ("value", "content", "label", "error", "tooltip")
    return [getattr(control, name, None) for name in names]
