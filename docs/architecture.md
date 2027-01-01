# Prototype architecture

- `animation.py` defines normalized simulation phases, the demo timeline, and
  deterministic behavior selection. Inputs are elapsed seconds and a seed.
- `tavern.py` is the concrete theme. Static room geometry is cached as immutable
  rows. Furniture, creature shapes, gestures and particles are rendered in layers.
  The character designs share drawing primitives. Their silhouettes,
  accessories, behavior timing and activity zones are separate.
- `pixels.py` packs the scene into the device's black-and-white frame. Artwork
  uses a 200 × 107 logical canvas drawn with exact 2× pixels and sparse dithering.
  Rows 214–239 are reserved for native chrome. The current artwork is procedural;
  replaceable sprite sheets and declarative themes are follow-up milestones.
- `activity.py` polls the supported light-strip status off the render thread.
  A timestamped busy/idle transition drives the live scene. Unavailable or
  unrecognized samples expire to idle. It never reads chat text or changes LEDs.
- `display.py` is the hardware adapter. It uses monotonic time, waits for native
  frame requests, suspends scene time while hidden, and leaves Back and close to
  the system switcher. No simulation events issue system commands.
- `tools/preview.py` serves the same frames over loopback for the browser
  simulator and exports a GIF using desktop Pillow. No online assets are needed.

For recovery, switch to **Home** or close Tavern in **What's open**. From its
terminal, Ctrl+C ends a foreground preview. The optional user service starts
on demand. Native Home remains available through the system switcher.

Future work includes a wider cast, richer encounters, per-character previews,
sprite sheets, declarative theme data, an app menu and a dedicated native
agent event feed if one becomes available.
