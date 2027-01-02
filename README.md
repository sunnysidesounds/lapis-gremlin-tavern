# Lapis Gremlin Tavern

An animated monochrome dive bar for the PamirAI Lapis One. The Boss deals at the
poker table, the Bartender works the counter, the Hacker keeps the CRT alive,
and a fourth regular sips a drink in the bottom-left corner.

The wall clock shows local time in 24-hour format. As simulated processing
ramps up, five visitors walk in and another swings from a lamp. When the swinger
lands, all ten scramble through a spinning funnel of bottles, cans, and
popcorn. The visitors leave in stages and the four regulars return to their
usual spots.

![Animated Gremlin Tavern demo](docs/tavern-demo.gif)

## Desktop simulator

Run `python3 tools/preview.py` and open <http://127.0.0.1:8765>. Select a
simulated state or watch the demo, adjust chaos, change the integer scale and
animation speed, step frames, or save a PNG. The seed makes idle choices
repeatable. Reduced motion lowers motion frequency and particle count.

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m lapis_tavern --snapshot frame.png --time 8
python3 tools/preview.py --gif docs/tavern-demo.gif --scale 1
```

Use Python 3.11 or newer. The desktop simulator and on-device renderer use the
standard library. The GIF export additionally uses Pillow on the desktop.

## Installed alongside native Home

The optional user service starts Tavern as a regular window beside native
**Home**. To set it up, put this checkout at `~/git/lapis-gremlin-tavern` on the
device and run these commands as the Lapis user from that folder:

```sh
mkdir -p ~/.config/systemd/user ~/.local/bin
install -m 644 scripts/lapis-gremlin-tavern.service ~/.config/systemd/user/
install -m 755 scripts/tavern ~/.local/bin/
systemctl --user daemon-reload
~/.local/bin/tavern start
```

Open **What's open** to switch between **Home** and **Gremlin Tavern**. Tavern
starts on demand. Four gremlins stay on screen while chat is idle. As the
native light strip reports a longer busy period, the Hacker types faster and
more visitors arrive. After a short lamp swing, the full scramble continues
for as long as the light reports activity. The crowd winds down when the
light returns to idle. A single subtitle cycles through 20 original gremlin
lines during activity and says goodbye after the visitors leave.
This shared indicator reports device activity without providing per-chat
status or token speed.

The installed app follows the live activity signal. After a reboot or after
closing Tavern, run
`~/.local/bin/tavern start` from the Lapis Terminal. Use `tavern stop` or
`tavern status` when `~/.local/bin` is on your PATH.

To uninstall, stop Tavern, remove the two installed files
(`~/.config/systemd/user/lapis-gremlin-tavern.service` and
`~/.local/bin/tavern`), and run `systemctl --user daemon-reload`. The checkout
can be kept for desktop previews.

## Lapis One preview

Copy the checkout to a persistent user directory on the device. From that
directory, start the preview as the normal Lapis user:

```sh
PYTHONPATH=src /usr/bin/python3 -m lapis_tavern --seconds 23
```

Omit `--seconds` to keep the window open until you exit it. **A** cycles manual
simulation states, and pressing the fingerprint button resumes the automatic
demo. **B** opens the system app switcher. Choose **Home** there to return to the
native animation, or close **Gremlin Tavern** using the native switcher. The
window uses the existing system Python Gio bindings. No service is needed.

The deterministic simulation cycles through poker, incoming, processing,
celebration, and poker again. The CRT and character animations show the state
and chaos changes directly in the scene. Use `--live` for the native activity
indicator, `--idle` to stick to quiet scenes, or `--phase error` to preview a
malfunction. In live mode, elapsed busy time drives the animation. The Lapis
activity light exposes no token rate, tool details, or result status.

See [device discovery](docs/device-discovery.md) for the verified platform
interfaces and [architecture](docs/architecture.md) for the milestone scope.

## License

Gremlin Tavern is released under the [MIT License](LICENSE).
