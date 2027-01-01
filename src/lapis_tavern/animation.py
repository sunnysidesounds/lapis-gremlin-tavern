"""Agent-neutral scene state and a deterministic demo event source."""
from dataclasses import dataclass
from enum import StrEnum
from random import Random


class Phase(StrEnum):
    IDLE = "Poker"
    PROMPT = "Incoming"
    PROCESSING = "Processing"
    SUCCESS = "Success"
    ERROR = "Error"


DEMO = ((0, Phase.IDLE), (4, Phase.PROMPT), (5.4, Phase.PROCESSING),
        (16.3, Phase.SUCCESS), (19.3, Phase.IDLE))
DEMO_LENGTH = 23
PROCESSING_COOLDOWN = 6.25


@dataclass(frozen=True)
class Beat:
    phase: Phase
    age: float
    chaos: int
    cooldown: float | None = None
    peak_chaos: int | None = None
    live: bool = False


def beat(phase, age, chaos=None):
    age = max(0, age)
    levels = {Phase.IDLE: 10, Phase.PROMPT: 30, Phase.ERROR: 75,
              Phase.PROCESSING: min(96, 38 + int(age * 10)),
              Phase.SUCCESS: max(10, 86 - int(age * 21))}
    return Beat(phase, age, levels[phase] if chaos is None else min(100, max(0, chaos)))


def demo(seconds, chaos=None):
    elapsed = max(0, seconds) % DEMO_LENGTH
    start, phase = next(entry for entry in reversed(DEMO) if entry[0] <= elapsed)
    age = elapsed - start
    active = beat(phase, age, chaos)
    if phase == Phase.PROCESSING and age >= PROCESSING_COOLDOWN:
        cooldown = age - PROCESSING_COOLDOWN
        falling = max(10, active.chaos - int(max(0, cooldown - 1.85) * 34))
        return Beat(phase, age, falling, cooldown, active.chaos)
    if phase == Phase.SUCCESS and chaos is None:
        return beat(phase, age, 10)
    return active


def idle_action(seed, actor, time):
    # Each actor makes a weighted choice on a different clock.
    interval, offset = ((2.9, .4), (3.7, 1.2), (3.2, 2.1))[actor]
    moment = time + offset
    rng = Random(seed + actor * 1433 + int(moment / interval) * 1723)
    options = (("deal", "deal", "sip", "glare"), ("doze", "tap", "tap", "look"),
               ("wipe", "wipe", "pour", "look"))[actor]
    return rng.choice(options), moment % interval
