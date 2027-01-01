"""Loopback-only desktop simulator and optional Pillow GIF export."""
import argparse
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
import io
import math
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lapis_tavern.animation import DEMO_LENGTH, Phase, beat, demo
from lapis_tavern.pixels import png
from lapis_tavern.tavern import Tavern


def image_at(t, state="", chaos=None, seed=1986, reduced=False, now=None):
    active = beat(Phase[state], t, chaos) if state else demo(t, chaos)
    return png(Tavern(seed, reduced).render(t, active, now))


def export(path, fps, scale, seed):
    try:
        from PIL import Image
    except ImportError:
        raise SystemExit("GIF export requires Pillow on the desktop.")
    frames = []
    # Keep the demo export reproducible. Live previews use the local wall time.
    demo_clock = datetime(2000, 1, 1, 23, 8, 50)
    for index in range(DEMO_LENGTH * fps):
        t = index / fps
        frame = image_at(t, seed=seed, now=demo_clock + timedelta(seconds=t))
        with Image.open(io.BytesIO(frame)) as image:
            frames.append(image.resize((400 * scale, 240 * scale), Image.Resampling.NEAREST))
    # GIF delays are in centiseconds. Round cumulative times to preserve total duration.
    ticks = [round(index * 100 / fps) for index in range(len(frames) + 1)]
    delays = [(end - start) * 10 for start, end in zip(ticks, ticks[1:])]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=delays, loop=0)


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        if request.path == "/":
            self.respond("text/html; charset=utf-8", (ROOT / "tools" / "preview.html").read_bytes())
        elif request.path == "/frame.png":
            params = {key: values[0] for key, values in parse_qs(request.query).items()}
            try:
                t = float(params.get("t", 0))
                if not math.isfinite(t) or not 0 <= t <= 86400:
                    raise ValueError("invalid preview time")
                frame = image_at(t, params.get("phase", ""), int(params["chaos"]) if "chaos" in params else None,
                                 int(params.get("seed", 1986)), params.get("reduced") == "1")
            except (ValueError, KeyError):
                self.send_error(400, "Invalid preview parameters")
                return
            self.respond("image/png", frame)
        else:
            self.send_error(404)

    def respond(self, mime, body):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass

    def log_message(self, *_):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--gif", type=Path)
    parser.add_argument("--fps", type=int, choices=range(1, 21), default=8)
    parser.add_argument("--scale", type=int, choices=(1, 2, 3), default=2)
    parser.add_argument("--seed", type=int, default=1986)
    args = parser.parse_args()
    if args.gif:
        export(args.gif, args.fps, args.scale, args.seed)
    else:
        with HTTPServer(("127.0.0.1", args.port), Preview) as server:
            print(f"Gremlin Tavern simulator at http://127.0.0.1:{server.server_port}", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass


if __name__ == "__main__":
    main()
