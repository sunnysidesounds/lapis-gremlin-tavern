"""Lapis AppWindowManager protocol v1. Imported only when running on the device."""
from contextlib import nullcontext
import select
import socket
import struct
import time

HEADER = struct.Struct("<4sHHHHIIIQQQII")
BUS = "ai.pamir.Lapis1"
OBJECT = "/ai/pamir/Lapis1/AppWindowManager"
INTERFACE = "ai.pamir.Lapis1.AppWindowManager"


def run(scene, fps, seed_phase, seconds=None, *, idle=False, live=False):
    from gi.repository import Gio, GLib
    from .activity import Activity, watch_led
    from .animation import Phase, beat, demo

    bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    client, server = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    activity = Activity()
    most_recent = None
    with client, server, (watch_led(bus) if live else nullcontext()) as read_led:
        client.setblocking(False)
        server.setblocking(False)
        fds = Gio.UnixFDList.new()
        handle = fds.append(server.fileno())
        result, _ = bus.call_with_unix_fd_list_sync(
            BUS, OBJECT, INTERFACE, "CreateWindow",
            GLib.Variant("(ssh)", ("Gremlin Tavern", "gamepad", handle)), None,
            Gio.DBusCallFlags.NONE, 5000, fds, None)
        del fds
        server.close()
        print("Window:", result.unpack()[0], flush=True)
        start = last = time.monotonic()
        visible, pending, sequence, receipt = False, False, 1, False
        identity, token, next_frame = (), 0, start
        elapsed = 0.0
        override, override_start = seed_phase, 0.0
        sent = 0

        while seconds is None or last - start < seconds:
            wait = max(0, next_frame-last) if visible and pending else 0.25
            if seconds is not None:
                wait = min(wait, max(0, start+seconds-last))
            readable, _, _ = select.select([client], [], [], wait)
            now = time.monotonic()
            elapsed += now-last if visible else 0
            last = now
            if read_led is not None:
                sample = read_led()
                if sample is not None and sample != most_recent:
                    most_recent = sample
                    activity.observe(*sample)
            if readable:
                packet = client.recv(65536)
                if not packet:
                    break
                magic, version, kind, _, flags, win, generation, visibility, _, frame_token, *_ = HEADER.unpack_from(packet)
                if magic != b"LPFW" or version != 1:
                    raise RuntimeError("Unsupported app-window packet")
                if kind == 2:
                    visible, pending, sequence = bool(flags & 1), False, 1
                    identity, token = (win, generation, visibility), frame_token
                    next_frame = now
                elif kind == 3:
                    pending = True
                elif kind == 4 and not receipt:
                    receipt = True
                    print("First frame presented", flush=True)
                elif kind == 6:
                    break
                elif kind == 8:
                    button = flags & 255
                    if button == 1 and not live:  # A cycles phases in standalone previews.
                        phases = tuple(Phase)
                        override = phases[(phases.index(override) + 1) % len(phases)] if override else Phase.IDLE
                        override_start = elapsed
                    elif button == 3:  # fingerprint click restores the configured mode
                        override = None
                    next_frame = now
            if visible and pending and now >= next_frame:
                if live:
                    active = activity.frame(now)
                elif override is not None:
                    active = beat(override, elapsed-override_start)
                elif idle:
                    active = beat(Phase.IDLE, elapsed)
                else:
                    active = demo(elapsed)
                frame = scene.render(elapsed, active)
                try:
                    client.send(HEADER.pack(b"LPFW", 1, 1, HEADER.size, 15, *identity,
                                            sequence, token, 0, len(frame), 0) + frame)
                except BlockingIOError:
                    next_frame = now + 0.01
                    continue
                sequence += 1
                sent += 1
                pending = False
                next_frame = now + 1/fps
        print(f"Submitted {sent} frames", flush=True)
        if not receipt:
            raise RuntimeError("The display did not confirm a presented frame")
