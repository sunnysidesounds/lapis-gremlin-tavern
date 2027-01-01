"""Run Gremlin Tavern on the Lapis One or render a desktop snapshot."""
import argparse
import math
from pathlib import Path
import time

from .animation import Phase, beat, demo
from .pixels import png
from .tavern import Tavern


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=1986)
    parser.add_argument("--fps", type=int, choices=range(1, 21), default=8,
                        metavar="1–20")
    parser.add_argument("--reduced-motion", action="store_true")
    parser.add_argument("--phase", choices=[p.name.lower() for p in Phase])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--idle", action="store_true",
                      help="keep the four regulars at rest until a manual phase is selected")
    mode.add_argument("--live", action="store_true",
                      help="react to the native Lapis activity light instead of looping the demo")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--snapshot", type=Path)
    parser.add_argument("--time", type=float, default=0)
    parser.add_argument("--seconds", type=float, help="close the device window after this long")
    output.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    if args.seconds is not None and not 0 < args.seconds <= 3600:
        parser.error("--seconds must be greater than zero and at most 3600")
    if not math.isfinite(args.time) or not 0 <= args.time <= 86400:
        parser.error("--time must be between 0 and 86400 seconds")
    if args.live and (args.snapshot or args.benchmark):
        parser.error("--live requires the on-device window")
    if args.live and args.phase:
        parser.error("--phase is available in standalone previews")
    scene = Tavern(args.seed, args.reduced_motion)
    phase = Phase[args.phase.upper()] if args.phase else None
    if args.snapshot:
        if phase is None and args.idle:
            phase = Phase.IDLE
        active = beat(phase, args.time) if phase else demo(args.time)
        args.snapshot.write_bytes(png(scene.render(args.time, active)))
    elif args.benchmark:
        start = time.perf_counter()
        for i in range(160):
            t = i/args.fps
            scene.render(t, demo(t))
        print(f"Average render: {(time.perf_counter() - start) * 1000 / 160:.2f} ms")
    else:
        from .display import run
        run(scene, args.fps, phase, args.seconds, idle=args.idle, live=args.live)


if __name__ == "__main__":
    main()
