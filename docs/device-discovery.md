# Lapis One device discovery

| Area | Observed on the connected device |
| --- | --- |
| Hardware and OS | PamirAI Lapis One DVT, AArch64, PamirAI Lapis One Debian 13.8, Linux 6.1.191 |
| Display | AppWindowManager reported 400 × 240 landscape, protocol v1, 50-byte stride, `MONO_1BPP_MSB_FIRST`, up to 40 fps, up to 24 external windows |
| Native window ownership | `ai.pamir.Lapis1.AppWindowManager` over system D-Bus. The client passes a local sequence-packet socket and follows visibility, frame request and presentation events. The normal user has `lapis-display-client` access. |
| Input | `GetInputCapabilities` returned 3, enabling Back reporting and focused input. The protocol exposes focused button and finger-sensor events. Native **What's open** owns Home, window switching and closing. |
| SDK | `/usr/share/lapis-hwserviced/app-window/` contains the installed protocol, icon catalogs and Rust SDK. System Python 3.13.5 can import Gio and GLib. Pillow and Tkinter are absent from system Python. |
| Storage | Root mounted read-only, `/home` mounted read/write. Device docs describe the home directory as persistent. The test ran from a temporary directory that was deleted. |
| Launcher | The separately maintained launcher in the laptop workspace supplied the manifest and window design references. On this device check, its user service was inactive and the prior checkout path was absent, so the standalone preview has no dependency on it. |

The native desktop session and hardware daemon own Home and its animation. The
published window manager supports creating, listing and inspecting windows, plus
display, input and icon capability queries. Its current interface offers no
method to register an alternate Home or retrieve the native character's activity.
Native Home can be selected from **What's open**, and a standalone window can be
closed through that same switcher. The native linking mechanism between chat and
Home animation remains unverified. No chat files, private service events, or
process logs were used as a substitute for agent lifecycle metadata.

A later iPhone chat test confirmed that the same system light used by native
Home is a useful busy indicator. Its documented read-only properties are
`ai.pamir.Lapis1.Led.CurrentPreset` and `PlaybackState`. We observed
`L3/holding` at rest, `L8/playing` while the phone streamed a response, and
`L3/playing` as the status returned from working. Tavern polled those two
values with no LED writes or chat access, while Tavern had the screen.
The firmware uses a shared light strip, so other software could use the same
preset; this is a proxy for activity, with no per-chat identity, token rate,
or outcome.

The public protocol also documents focus restrictions and a limit of one new
window per program. The prototype opens one window, yields focus to the native
switcher and stops drawing while hidden. The absolute cap is 20 fps, and the
default is 8 fps. It makes no native configuration changes.

- [Pamir Hardware API](https://docs.pamir.ai/hardware)
- [App window protocol](https://docs.pamir.ai/hardware/window-protocol)
- [Screen apps and the app switcher](https://docs.pamir.ai/device/custom-screen-app)
- [Persistent user files](https://docs.pamir.ai/terminal#your-files)

## Standalone preview measurement

The device reported an average of **8.80 ms** to render a frame across 160
offscreen demo frames. The separate timed 20-second screen run produced a
native presentation receipt, submitted **160 frames** at the 8 fps setting,
and used **26,968 KiB** peak resident memory, **7.07 s** user CPU and **0.13 s**
system CPU. Native **Home** was the active target after the preview closed.
The window was absent from the switcher afterward and the other registered
window remained present. This confirms frame submission and a first-frame
receipt, rather than measuring the panel's presentation rate.
