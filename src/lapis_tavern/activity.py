"""Read-only inference from the native Lapis light-strip activity."""
from contextlib import contextmanager
from threading import Event, Thread
from time import monotonic

from .animation import Beat, Phase, beat


_POLL = 0.30
_STALE = 2.0
_WAKE = 0.65
_COOLDOWN = 3.85
_FIRST_ARRIVAL = 48


def led_busy(properties):
    """Classify only the patterns verified during a real iPhone chat."""
    preset = properties.get("CurrentPreset")
    state = properties.get("PlaybackState")
    if preset == "L8" and state == "playing":
        return True
    if preset == "L3" and state in ("playing", "holding"):
        return False
    return None


class Activity:
    """Convert timestamped busy/idle transitions into scene beats."""

    def __init__(self):
        self.started = None
        self.ended = None
        self.sample_at = None

    def observe(self, now, busy):
        if busy is None:
            return
        if self.sample_at is not None and now - self.sample_at >= _STALE:
            self.started = self.ended = None
        self.sample_at = now
        if busy and (self.started is None or self.ended is not None):
            self.started, self.ended = now, None
        elif not busy and self.started is not None and self.ended is None:
            self.ended = now

    def frame(self, now):
        if self.started is None or now - self.sample_at >= _STALE:
            return beat(Phase.IDLE, 0)
        if self.ended is None:
            age = max(0, now-self.started)
            if age < _WAKE:
                return beat(Phase.PROMPT, age)
            active = beat(Phase.PROCESSING, age - _WAKE)
            return Beat(active.phase, active.age, max(_FIRST_ARRIVAL, active.chaos), live=True)
        age = self.ended-self.started-_WAKE
        cooldown = max(0, now-self.ended)
        peak = max(_FIRST_ARRIVAL, beat(Phase.PROCESSING, age).chaos)
        if age <= 0 or cooldown >= _COOLDOWN:
            return beat(Phase.IDLE, 0)
        decline = max(0, cooldown-1.85) * 42 if peak >= 87 else cooldown * 67
        return Beat(Phase.PROCESSING, age+cooldown, max(10, peak-int(decline)),
                    cooldown=cooldown, peak_chaos=peak, live=True)


@contextmanager
def watch_led(bus):
    """Poll the public properties off the render thread and retain one sample."""
    from gi.repository import Gio, GLib

    stop = Event()
    sample = None

    def poll():
        nonlocal sample
        args = GLib.Variant("(s)", ("ai.pamir.Lapis1.Led",))
        while not stop.is_set():
            try:
                reply = bus.call_sync(
                    "ai.pamir.Lapis1", "/ai/pamir/Lapis1/Led",
                    "org.freedesktop.DBus.Properties", "GetAll", args,
                    GLib.VariantType.new("(a{sv})"), Gio.DBusCallFlags.NONE, 350, None)
                sample = (monotonic(), led_busy(reply.unpack()[0]))
            except GLib.Error:
                sample = None
            stop.wait(_POLL)

    worker = Thread(target=poll, name="lapis-led-status", daemon=True)
    worker.start()
    try:
        yield lambda: sample
    finally:
        stop.set()
        worker.join()
