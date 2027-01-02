"""Original Gremlin Tavern artwork and scene choreography."""
from datetime import datetime
from math import cos, pi, sin
from random import Random

from .animation import PROCESSING_COOLDOWN, Phase, idle_action
from .pixels import Surface


def lamp(c, x, length):
    c.line((x, 4), (x, length))
    c.poly([(x-9, length+6), (x-5, length), (x+5, length),
            (x+9, length+6)], 2, 1)
    c.rect(x-6, length+7, 13, 1)
    c.rect(x-2, length+8, 5, 1)


def bottle(c, x, y, height, wide):
    c.rect(x+1, y-height, 2, 4)
    c.poly([(x+1, y-height+3), (x+2, y-height+3), (x+wide-1, y-height+6),
            (x+wide-1, y), (x, y), (x, y-height+6)], 0, 1)
    c.rect(x+1, y-4, wide-2, 2, 2)


def mug(c, x, y):
    c.box(x+5, y+2, 4, 5)
    c.box(x, y, 6, 8, 2)
    c.rect(x, y, 6, 2)


def tabletop(c, x, y, width, depth):
    c.poly([(x+8, y), (x+width-7, y), (x+width, y+depth),
            (x, y+depth)], 3, 1)
    c.rect(x, y+depth, width, 3, 0)
    c.rect(x, y+depth+3, width, 1)


def room():
    c = Surface()
    c.rect(3, 5, 194, 2)
    c.rect(3, 7, 194, 1, 2)
    # Paneled walls and floorboards draw the eye toward the back counter.
    for x in range(6, 199, 12):
        c.rect(x, 8, 1, 55, 3)
    for y in (38, 65):
        c.rect(4, y, 192, 1, 3)
    for y in (72, 84, 97):
        c.rect(4, y, 192, 1, 3)
    for x in range(8, 199, 25):
        c.line((98+(x-98)//3, 63), (x, 100), 3)
    # Framed fire exit, bulletin board, and jukebox.
    c.box(10, 18, 23, 48)
    c.box(13, 23, 15, 38, 2)
    c.rect(15, 26, 11, 27, 0)
    c.rect(25, 43, 3, 1)
    c.rect(10, 15, 23, 2)
    c.box(40, 17, 29, 20)
    c.box(43, 19, 11, 11, 2)
    c.box(54, 22, 11, 12)
    c.rect(56, 25, 6, 1, 2)
    c.rect(56, 27, 5, 1, 2)
    c.poly([(38, 57), (38, 45), (41, 40), (46, 38), (51, 38),
            (56, 41), (59, 46), (59, 67), (38, 67)], 0, 1)
    c.box(41, 45, 15, 9, 2)
    for x in range(41, 57, 3):
        c.rect(x, 57, 1, 7, 2)
    # Back counter, bottle shelves, and handwritten sign.
    c.box(78, 11, 60, 40)
    c.rect(81, 27, 54, 2)
    c.rect(81, 44, 54, 2)
    rng = Random(911)
    for y in (26, 43):
        for x in range(83, 131, 6):
            bottle(c, x, y, rng.randint(7, 12), rng.randint(4, 5))
    c.box(147, 12, 44, 15)
    c.rect(148, 31, 42, 1, 2)
    for x in (151, 160, 169, 178):
        c.box(x, 36, 6, 12, 2)
        c.rect(x+1, 38, 4, 2)
    c.line((135, 8), (151, 10), 2)
    c.line((151, 10), (173, 8), 2)
    for x, y in ((138, 9), (147, 11), (155, 11), (163, 10), (172, 9), (179, 8), (187, 8)):
        c.rect(x, y, 2, 1)
    lamp(c, 55, 11)
    lamp(c, 120, 10)
    lamp(c, 181, 32)
    return tuple(c.rows)


ROOM = room()


_DIGITS = ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgecd", "abc", "abcdefg", "abfgcd")
_SEGMENTS = ((1, 0, 4, 1), (5, 1, 1, 3), (5, 5, 1, 3), (1, 8, 4, 1),
             (0, 5, 1, 3), (0, 1, 1, 3), (1, 4, 4, 1))


def wall_clock(c, now):
    digits = f"{now.hour:02}{now.minute:02}"
    for x, digit in zip((153, 161, 172, 180), digits, strict=True):
        for segment, (dx, dy, w, h) in zip("abcdefg", _SEGMENTS, strict=True):
            if segment in _DIGITS[int(digit)]:
                c.rect(x + dx, 15 + dy, w, h)
    c.rect(169, 17, 1, 1)
    c.rect(169, 21, 1, 1)


# New arrivals stay off set unless the CRT is processing.
_ARRIVALS = (48, 61, 74, 87, 91, 95)
_RESIDENTS = 4
_SWINGER = 3


def processing_arrivals(beat):
    if beat.phase != Phase.PROCESSING:
        return 0
    peak = beat.chaos if beat.peak_chaos is None else beat.peak_chaos
    if beat.cooldown is not None and peak < _ARRIVALS[_SWINGER]:
        # A short request winds down without triggering the lamp choreography.
        peak = max(beat.chaos, peak - int(beat.cooldown * 36))
    return sum(peak >= threshold for threshold in _ARRIVALS)


_SWING_AT = (_ARRIVALS[_SWINGER] - 38) / 10
_FALL_TIME = 0.57
# Indices match the arrival order. The lamp swinger has its own pose.
_CROWD_SEATS = ((0, 34, 60, 2), (1, 53, 66, 1), (2, 80, 66, 0),
                (4, 172, 61, 1), (5, 117, 57, 4))
_CORNER = (19, 73)
_LANDING_SPOT = (65, 66)
_WALK_CYCLE = 0.32
_SCRAMBLE_AT = _FALL_TIME + 0.36
_SCRAMBLE_END = 3.62
_DOOR = (18, 43)

# Paths start at the impact pose, cross different parts of the room, and end
# at either the original character's station or the entrance.
_RUNS = (
    (2, ((128, 51), (160, 55), (123, 60), (108, 43), (104, 43))),
    (0, ((98, 68), (111, 59), (147, 69), (102, 70), (66, 65))),
    (1, ((137, 65), (174, 66), (110, 69), (158, 60), (137, 67))),
    (4, (_CORNER, (47, 73), (31, 59), (54, 70), _CORNER)),
    (2, ((31, 60), (50, 59), (20, 67), (32, 57), _DOOR)),
    (1, ((42, 66), (82, 64), (110, 67), (39, 57), _DOOR)),
    (0, ((91, 66), (116, 65), (55, 68), (22, 60), _DOOR)),
    (3, (_LANDING_SPOT, (74, 55), (116, 68), (65, 65), _DOOR)),
    (1, ((172, 61), (171, 40), (148, 42), (71, 58), _DOOR)),
    (4, ((117, 57), (120, 39), (97, 42), (39, 66), _DOOR)),
)
_RUN_ENDS = (_SCRAMBLE_END, 3.53, _SCRAMBLE_END, _SCRAMBLE_END,
             2.46, 2.86, 3.13, 3.46, 3.35, 3.57)
_THROW_LEADUP = ((3.5, 4, "bottle", 48), (3.8, 2, "can", -45),
                 (4.05, 1, "popcorn", -38), (4.45, 3, "can", 56),
                 (4.74, 5, "bottle", 46), (5.16, 4, "popcorn", 38),
                 (5.42, 0, "bottle", 39), (5.78, 6, "popcorn", 47),
                 (5.89, 8, "bottle", -40), (6.06, 2, "can", -60))
_THROW_PERIOD = 2.25
_THROW_SCRAMBLE = ((0.09, 3, "can", 54), (0.17, 7, "popcorn", 47),
                   (0.34, 2, "bottle", -47), (0.46, 8, "can", -65),
                   (0.55, 4, "bottle", 58), (0.72, 1, "popcorn", -45),
                   (0.86, 7, "can", 44), (0.92, 6, "bottle", 39),
                   (1.04, 3, "popcorn", 52), (1.12, 0, "bottle", -45),
                   (1.28, 5, "popcorn", 55), (1.50, 9, "bottle", -48),
                   (1.63, 1, "can", -46), (1.76, 8, "popcorn", -50),
                   (1.94, 2, "bottle", -56), (2.08, 7, "can", -52))


def walking_stride(elapsed):
    """Opposite legs alternate between a planted and a lifted foot."""
    return round(5 * sin(elapsed * 6.283 / _WALK_CYCLE))


def looping_scramble(beat):
    """Long live requests reach the scramble before their busy signal ends."""
    busy_age = beat.age - (beat.cooldown or 0)
    return beat.live and busy_age >= PROCESSING_COOLDOWN


def release_age(beat):
    if looping_scramble(beat):
        return beat.age - PROCESSING_COOLDOWN
    return beat.cooldown


def scramble_time(beat):
    since_release = release_age(beat)
    if (since_release is not None and since_release >= _SCRAMBLE_AT
            and processing_arrivals(beat) > _SWINGER):
        return since_release - _SCRAMBLE_AT
    return None


def _route_position(route, progress):
    position = progress * (len(route) - 1)
    leg = min(len(route) - 2, int(position))
    fraction = position - leg
    x0, y0 = route[leg]
    x1, y1 = route[leg + 1]
    return (round(x0 + (x1 - x0) * fraction), round(y0 + (y1 - y0) * fraction))


def runner_position(actor, elapsed, reduced, *, repeat=False, ending=None):
    kind, route = _RUNS[actor]
    duration = _RUN_ENDS[actor] - _SCRAMBLE_AT
    if repeat:
        loop = (*route[:-1], route[0])
        running_time = elapsed if ending is None else min(elapsed, ending)
        period = 1.85 + (actor % 4) * 0.23
        x, y = _route_position(loop, (running_time % period) / period)
        if ending is not None and elapsed > ending:
            # Continue from the last running pose and head for the exit/station.
            route = ((x, y), route[-2], route[-1])
            elapsed -= ending
        else:
            bounce = 0 if reduced else abs(walking_stride(elapsed + actor/10))//2
            return (x, y-bounce, kind, True)

    if elapsed >= duration:
        if actor >= _RESIDENTS:
            return None
        return (*route[-1], kind, False)
    x, y = _route_position(route, max(0, elapsed / duration))
    bounce = 0 if reduced else abs(walking_stride(elapsed + actor/10))//2
    return (x, y-bounce, kind, True)


def scramble_throws(elapsed, repeat, ending):
    if not repeat:
        yield from _THROW_SCRAMBLE
        return
    cycle = elapsed // _THROW_PERIOD
    for round_number in range(max(0, int(cycle)-1), int(cycle)+1):
        for start, actor, prop, distance in _THROW_SCRAMBLE:
            release = round_number * _THROW_PERIOD + start
            if ending is None or release <= ending:
                yield (release, actor, prop, distance)


def scramble(c, elapsed, reduced, cast_size, *, repeat=False, ending=None):
    throws = tuple(scramble_throws(elapsed, repeat, ending)) if not reduced else ()
    runners = []
    for actor in range(cast_size):
        pose = runner_position(actor, elapsed, reduced, repeat=repeat, ending=ending)
        if pose is not None:
            runners.append((*pose, actor))
    for x, y, kind, moving, actor in sorted(runners, key=lambda pose: pose[1]):
        stride = walking_stride(elapsed + actor/10) if moving and not reduced else 0
        toss = next((1 if distance > 0 else -1 for start, thrower, _, distance in throws
                     if actor == thrower and -0.10 <= elapsed-start < 0.18), 0)
        critter(c, x, y, kind, "gasp" if moving else "", legs=stride, toss=toss)


def throw_props(c, beat, elapsed, reduced, *, repeat=False, ending=None):
    if reduced:
        return
    if elapsed is None:
        throws = _THROW_LEADUP
        timer = beat.age
    else:
        throws = scramble_throws(elapsed, repeat, ending)
        timer = elapsed
    cast_size = _RESIDENTS + processing_arrivals(beat)
    for start, actor, prop, distance in throws:
        travel = (timer - start) / 0.92
        if not 0 <= travel < 1:
            continue
        if actor >= cast_size:
            continue
        if elapsed is None:
            x, y = _RUNS[actor][1][0]
        else:
            x, y, _, _ = runner_position(actor, start, False, repeat=repeat, ending=ending)
        origin = x + (7 if distance > 0 else -7)
        px = round(origin + distance*travel)
        py = round(y - 5 - 96*travel*(1-travel))
        if prop == "bottle":
            draw_tossed_bottle(c, px, py, int(travel*8) % 4)
        elif prop == "can":
            draw_tossed_can(c, px, py, int(travel*11) % 4)
        else:
            c.poly([(px-4, py-3), (px+5, py-3), (px+3, py+4), (px-2, py+4)], 2, 1)
            for n in range(8):
                scatter = travel * (6 + n*2)
                kx = px + round((n-4)*scatter/4)
                ky = py - 4 - round(scatter*abs(sin(n*3.8+travel*2))) + round(9*travel**2)
                c.rect(kx, ky, 2, 2)


def draw_tossed_bottle(c, x, y, turn):
    directions = ((1, 0), (1, 1), (0, 1), (-1, 1))
    dx, dy = directions[turn]

    def point(u, v):
        return (x + u*dx - v*dy, y + u*dy + v*dx)

    c.poly([point(u, v) for u, v in
            ((-4,-2), (0,-2), (1,-1), (4,-1), (4,1), (1,1), (0,2), (-4,2))], 0, 1)
    c.line(point(-2, -2), point(-2, 2))


def draw_tossed_can(c, x, y, turn):
    dx, dy = ((1, 0), (1, 1), (0, 1), (-1, 1))[turn]

    def point(u, v):
        return (x + u*dx - v*dy, y + u*dy + v*dx)

    c.poly([point(u, v) for u, v in
            ((-3,-2), (2,-2), (3,-1), (3,1), (2,2), (-3,2), (-4,1), (-4,-1))], 0, 1)
    c.line(point(-2, -1), point(-2, 1))
    c.line(point(1, -1), point(1, 1), 2)


def whirl_strength(beat, elapsed):
    if elapsed is None:
        return 0
    strength = min(1, elapsed / 0.26) * max(0, (beat.chaos - 45) / 51)
    if beat.live and beat.cooldown is not None:
        strength *= max(0, 1 - beat.cooldown / 2.2)
    return strength


def draw_whirl(c, elapsed, strength, *, foreground):
    if strength <= 0:
        return
    # The rings narrow toward the floor, with props crossing in front of and behind the crowd.
    for tier, (radius, height, y) in enumerate(((61, 8, 39), (44, 6, 57), (24, 4, 79))):
        center = 103 + round(6 * sin(elapsed * 1.6 + tier * 0.72))
        for offset in (0, pi):
            angle = elapsed * (4.4 + tier * 0.48) + tier * 1.18 + offset
            if (sin(angle) >= 0) != foreground:
                continue
            tail = None
            for step in range(1 + round(strength * 10)):
                phase = angle - step * 0.13
                if (sin(phase) >= 0) != foreground:
                    break
                point = (center + round(radius * cos(phase)), y + round(height * sin(phase)))
                if tail is not None:
                    shade = 1 if foreground and step < 4 else 2 if step < 7 else 3
                    c.line(tail, point, shade)
                tail = point
            hx = center + round(radius * cos(angle))
            hy = y + round(height * sin(angle))
            turn = int(elapsed * 7 + tier) % 4
            if strength > 0.53 and tier == 0:
                draw_tossed_bottle(c, hx, hy, turn)
            elif strength > 0.42 and tier == 1:
                draw_tossed_can(c, hx, hy, turn)
            else:
                c.rect(hx, hy, 2, 2)
            for kernel in range(round(3 * strength)):
                phase = angle - 0.21 - kernel * 0.24
                if (sin(phase) >= 0) == foreground:
                    offset_x = (kernel % 2) * 5 - 2
                    px = center + round((radius + offset_x) * cos(phase))
                    py = y + round(height * sin(phase)) + (kernel - 1) * 3
                    c.rect(px, py, 2, 1 + kernel % 2)


def processing_crowd(c, beat, reduced):
    count = processing_arrivals(beat)
    elapsed = scramble_time(beat)
    if elapsed is not None:
        repeat = looping_scramble(beat)
        ending = max(0, elapsed-beat.cooldown) if repeat and beat.cooldown is not None else None
        strength = 0 if reduced else whirl_strength(beat, elapsed)
        draw_whirl(c, elapsed, strength, foreground=False)
        scramble(c, elapsed, reduced, _RESIDENTS + count, repeat=repeat, ending=ending)
        throw_props(c, beat, elapsed, reduced, repeat=repeat, ending=ending)
        draw_whirl(c, elapsed, strength, foreground=True)
        return

    peak = beat.chaos if beat.peak_chaos is None else beat.peak_chaos
    since_release = release_age(beat)
    landed = since_release is not None and since_release >= _FALL_TIME
    impact_age = since_release - _FALL_TIME if landed else 0
    recoil = max(0.0, 1 - impact_age/0.46) if landed and not reduced else 0
    separation = (-3, -11, 11, 0, 0, 0)
    for index, destination, floor, kind in _CROWD_SEATS:
        if index >= count:
            break
        entry_age = 0 if beat.live and index == 0 else (_ARRIVALS[index] - 38) / 10
        elapsed = max(0, beat.age - entry_age)
        # High manual chaos also calls in arrivals before the demo thresholds.
        entered = min(1, max(elapsed / 0.8, (peak - _ARRIVALS[index]) / 14))
        x = 18 + round((destination - 18) * entered)
        if landed:
            x += separation[index] + round((-4, -3, 5, 0, 2, -2)[index] * recoil)
        y = 44 + round((floor - 44) * entered)
        stride = walking_stride(elapsed + index/8) if entered < 1 and not reduced else 0
        critter(c, x, y, kind, "gasp", int(beat.age * 9 + index * 11) % 23 == 0,
                legs=stride)
        if index == 0:
            c.line((x+7, y+3), (x+13, y-1))
            c.box(x+12, y-5, 5, 8, 2)
        elif index == 1:
            c.poly([(x-7, y+6), (x-2, y+4), (x-1, y+9), (x-5, y+12)], 1, 0)

    if count > _SWINGER:
        x, y, hanging = lamp_pose(beat, reduced)
        if landed:
            # The crowd parts and the full-size front-facing pose takes the foreground.
            c.rect(x-13, y+29, 27, 1, 3)
            critter(c, x, y, 3, "gasp" if impact_age < 0.3 else "",
                    int(beat.age*9) % 29 == 0, legs=0)
        else:
            lamp_hanger(c, x, y, hanging)
        if landed and impact_age < 0.42 and not reduced:
            spread = 8 + round(impact_age * 42)
            for side in (-1, 1):
                c.line((x + side*spread, y+7), (x + side*(spread+4), y+5))
                c.rect(x + side*(spread+2), y+10, 2, 1)
    throw_props(c, beat, None, reduced)


_WORKING_LINES = (
    "Clack clack - back to work!",
    "Grease the gears!",
    "Feed the machine a chip!",
    "Easy on the keyboard!",
    "One more wire oughta do it",
    "Hack and snack!",
    "Shuffle those bytes!",
    "Who plugged in the jukebox?",
    "Wake up that old monitor!",
    "Tap tap - mind the sparks!",
    "I can smell the circuits",
    "Pop goes the power supply!",
    "Work now - poker later!",
    "The screen is making faces",
    "Pass me that loose cable",
    "More sparks - fewer questions!",
    "Keep the chips coming!",
    "Boot it up and boogie!",
    "This key tastes funny",
    "Punch those keys - la la la!",
)
_GOODBYE_LINE = "Goodbye - see ya next round!"


def visitors_have_left(beat):
    if beat.cooldown is None:
        return False
    count = processing_arrivals(beat)
    if not count:
        return True
    elapsed = scramble_time(beat)
    if elapsed is None:
        return False
    since_exit = min(elapsed, beat.cooldown) if looping_scramble(beat) else elapsed
    last_exit = max(_RUN_ENDS[_RESIDENTS:_RESIDENTS+count]) - _SCRAMBLE_AT
    return since_exit >= last_exit


def draw_subtitle(c, text):
    width = 4 * len(text)
    x = max(40, (200 - width) // 2)
    c.rect(x-2, 99, width+4, 8, 0)
    c.label(x, 101, text)


def _swing_position(age, reduced):
    elapsed = max(0, age - _SWING_AT)
    amplitude = 0.34 if reduced else 0.98
    angle = -amplitude * cos(elapsed * 3.2)
    return 55 + round(35 * sin(angle)), 19 + round(28 * cos(angle))


def lamp_pose(beat, reduced):
    """Swing in from the left, release at slowdown, then tumble into the crowd."""
    since_release = release_age(beat)
    if since_release is None:
        return (*_swing_position(beat.age, reduced), True)
    x, y = _swing_position(beat.age - since_release, reduced)
    progress = min(1, since_release / _FALL_TIME)
    landing_x, landing_y = _LANDING_SPOT
    return (round(x + (landing_x-x)*progress),
            round(y + (landing_y-y)*progress**2), False)


def lamp_hanger(c, x, y, hanging):
    if hanging:
        c.line((53, 19), (x-5, y+3))
        c.line((54, 19), (x-4, y+3))
    else:
        c.line((x-5, y+4), (x-12, y+2))
        c.rect(x-13, y+1, 3, 1)
    c.poly([(x-5,y+3), (x+3,y+3), (x+6,y+9), (x+1,y+12),
            (x-6,y+10)], 2, 1)
    c.line((x-4,y+9), (x-8,y+14))
    c.line((x-8,y+14), (x-6,y+16))
    c.line((x+2,y+10), (x+6,y+15))
    c.line((x+6,y+15), (x+9,y+14))
    c.line((x+4,y+6), (x+10,y+9))
    c.rect(x+10, y+8, 2, 1)
    c.poly([(x-13,y-7), (x-5,y-3), (x-2,y-7), (x+3,y-7), (x+7,y-4),
            (x+12,y-7), (x+9,y), (x+5,y+2), (x+2,y+6),
            (x-3,y+6), (x-7,y+2), (x-10,y-1)], 0, 1)
    c.rect(x-4, y-2, 3, 2)
    c.rect(x+2, y-2, 3, 2)
    c.rect(x-2, y+3, 1, 2)
    c.rect(x+1, y+3, 1, 2)


def critter(c, x, y, kind, gesture="", blink=False, legs=None, toss=0):
    """The original cast share proportions but have different ears, faces and clothing."""
    ears = (
        [(-15,-9), (-10,-8), (-5,-4), (6,-5), (13,-12), (19,-13),
         (15,-5), (10,0), (-9,2), (-13,-3)],
        [(-18,-7), (-11,-7), (-5,-4), (5,-5), (10,-10), (16,-11),
         (14,-4), (9,1), (-9,1), (-15,-2)],
        [(-13,-12), (-8,-10), (-4,-5), (5,-6), (10,-10), (16,-9),
         (11,-2), (7,1), (-8,1), (-13,-5)],
        [(-17,-11), (-11,-8), (-5,-4), (5,-4), (11,-8), (17,-11),
         (13,-3), (8,2), (-8,2), (-13,-3)],
        [(-18,-5),(-12,-7),(-6,-4),(6,-5),(15,-13),(18,-8),
         (12,-3),(8,1),(-7,2),(-13,1),(-17,-2)],
    )

    def poly(points, shade=0, line=1):
        c.poly([(x+px, y+py) for px, py in points], shade, line)

    def rect(px, py, w, h, shade=1):
        c.rect(x+px, y+py, w, h, shade)

    c.rect(x-11, y-11, 23, 24, 0)
    poly([(-11,15),(-10,9),(-7,6),(5,6),(10,9),(12,15)], 2)
    if legs is not None:
        for side in (-1, 1):
            step = side * legs
            foot = side*6 + step
            heel = 27 + min(step, 0)//2
            poly([(side*4-1, 14), (side*4+2, 15), (foot+1, heel),
                  (foot-2, heel), (side*6-1, 20)], 2)
            rect(foot-2, heel, 5, 2)
    if kind == 2:  # apron
        poly([(-5,8), (4,8), (6,15), (-7,15)], 1, 0)
        rect(-2, 11, 3, 2, 0)
    elif kind == 3:
        poly([(-6,8), (5,8), (7,14), (-8,14)], 1, 0)
        rect(-5, 10, 10, 1, 0)
        rect(-6, 12, 12, 1, 0)
    elif kind == 4:
        rect(-7, 10, 15, 2)
        rect(-5, 13, 12, 1, 0)
    poly(ears[kind], 0)
    c.line((x-13,y-7), (x-6,y-1), 2)
    c.line((x+8,y-2), (x+14,y-8), 2)
    poly([(-8,-2),(-6,-7),(-3,-9),(3,-9),(7,-6),(9,-1),(8,5),
          (5,8),(-4,8),(-8,4)], 2)
    if kind == 0:  # broken white crest
        poly([(-5,-8),(-5,-12),(-3,-11),(-1,-16),(1,-12),(5,-14),(5,-7)], 1, 0)
    elif kind == 3:  # the lamp swinger's pale brow and split ears
        c.line((x-6,y-6), (x-2,y-7))
        c.line((x+2,y-7), (x+6,y-6))
        c.line((x-14,y-9), (x-9,y-4))
        c.line((x+14,y-9), (x+9,y-4))
    elif kind == 2:  # ragged cap and a cheek scar
        poly([(-8,-7),(-5,-11),(3,-11),(7,-9),(8,-6),(-9,-6)], 1, 0)
        c.line((x+5,y+1), (x+6,y+4), 1)
    rect(-6, -3, 5, 3, 0)
    rect(1, -3, 6, 3, 0)
    rect(-5, -2, 4, 1 if blink else 2)
    rect(2, -2, 4, 1 if blink else 2)
    if not blink:
        rect(-3, -1, 1, 1, 0)
        rect(4, -1, 1, 1, 0)
    if kind == 1:  # split-lens goggles
        c.box(x-7, y-4, 7, 5)
        c.box(x+1, y-4, 7, 5)
        rect(-5, -2, 2, 1)
        rect(3, -2, 2, 1)
    rect(-1, 1, 2, 1)
    rect(-5, 3, 10, 3 if gesture in ("cheer", "gasp") else 2, 0)
    for tooth in (-4, -1, 2):
        rect(tooth, 3, 1, 2)
    if toss:
        c.line((x+toss*7, y+8), (x+toss*12, y+4))
        c.line((x+toss*12, y+4), (x+toss*14, y-3))
        rect(toss*14-1, -4, 3, 1)
    if gesture == "cheer":
        for side in (-1, 1):
            c.line((x+side*9,y+9), (x+side*15,y+1))
            c.line((x+side*15,y+1), (x+side*15,y-2))
            rect(side*15-1, -3, 3, 1)


def ambient(c, t):
    c.box(38, 68, 11, 3)
    c.line((40,71), (38,82))
    c.line((46,71), (48,81))
    c.box(114, 72, 12, 3)
    c.line((116,75), (114,87))
    c.line((123,75), (125,87))
    if int(t * 2) % 24 in (18, 19, 20, 21):
        x = 28 + int(t * 19) % 17
        c.rect(x, 91, 5, 2)
        c.rect(x+4, 90, 1, 1)
        c.line((x,92),(x-4,93),2)


def workstation(c, phase, amount, t):
    tabletop(c, 121, 75, 75, 9)
    c.line((124, 87), (122, 98))
    c.line((190, 87), (188, 97))
    c.poly([(154,58),(161,54),(187,54),(193,59),(193,75),(154,75)],0,1)
    c.box(154, 57, 34, 19, 3)
    c.box(157, 59, 24, 13)
    c.rect(183, 62, 2, 2)
    c.rect(183, 68, 2, 1)
    c.rect(160, 76, 23, 2, 0)
    if phase == Phase.ERROR:
        c.label(163, 63, "ERR")
    elif phase == Phase.PROMPT:
        c.label(163, 63, "IN")
    elif phase == Phase.SUCCESS:
        c.label(163, 63, "OK")
    elif phase == Phase.PROCESSING:
        tick = int(t*(3+amount/12))
        for row in range(4):
            c.rect(159,62+row*2, 4+(tick*7+row*13)%17, 1, 2 if row == 0 else 1)
    else:
        c.rect(160, 64, 3, 1)
        if int(t * 2) % 2:
            c.rect(165, 66, 3, 1)
    c.poly([(132,77),(152,77),(155,81),(129,81)],0,1)
    c.rect(134, 79, 17, 1, 2)
    c.line((186,82), (186,93))
    c.line((186,93), (177,95))
    c.line((177,95), (172,91))
    c.box(161, 89, 12, 8, 2)
    c.rect(163, 92, 2, 2)


def typing_lift(time, chaos, reduced):
    # abs(sin) repeats every pi radians. Stay below half the default 8 fps
    # so faster typing remains visible instead of sampling the same pose.
    strokes = 1 + chaos / 50
    amplitude = 1.2 if reduced else 2.4
    return int(amplitude * abs(sin(time * pi * strokes)))


class Tavern:
    def __init__(self, seed=1986, reduced=False):
        self.seed = seed
        self.reduced = reduced
        self.working_lines = list(_WORKING_LINES)
        Random(seed).shuffle(self.working_lines)

    def subtitle(self, time, beat):
        if beat.phase == Phase.SUCCESS and beat.age < 1.5:
            return _GOODBYE_LINE
        if beat.phase not in (Phase.PROMPT, Phase.PROCESSING):
            return None
        if visitors_have_left(beat):
            return _GOODBYE_LINE
        if beat.live and beat.cooldown is not None:
            return None
        return self.working_lines[int(time / 2.4) % len(self.working_lines)]

    def render(self, time, beat, now=None):
        phase, age, chaos = beat.phase, beat.age, beat.chaos
        t = int(time * 2) / 2 if self.reduced else time
        c = Surface(ROOM)
        wall_clock(c, datetime.now() if now is None else now)
        ambient(c,t)
        work = phase in (Phase.PROMPT, Phase.PROCESSING)
        cheer = phase == Phase.SUCCESS and age < 2.1
        running = scramble_time(beat) is not None
        stride = min(1, age / 1.75) if phase == Phase.PROCESSING else 0
        bartender, bt = idle_action(self.seed, 2, t)
        bx = 104 + int(24*stride)
        if not running:
            critter(c, bx, 43 + int(8*stride) + (int(sin(t*5)) if self.reduced else int(2*sin(t*4))),
                    2, "cheer" if cheer else "", int(t*7)%29 == 0)
        c.box(72, 52, 120, 7, 3)
        c.rect(72, 57, 120, 1)
        c.rect(76, 59, 112, 8, 0)
        c.rect(76, 64, 112, 1, 2)
        mug(c, (104 if running else bx)+10, 46 - (int(2*sin(t*5)) if bartender == "pour" else 0))
        if bartender == "wipe" and not work:
            c.rect(bx-9+int(4*sin(bt*8)), 53, 6, 2, 1)
        boss, elapsed = idle_action(self.seed, 0, t)
        boss_x = 66 + int(32*stride)
        boss_y = 65 + int(3*stride) - (int(3*abs(sin(t*8))) if cheer else 0)
        if not running:
            critter(c, boss_x, boss_y, 0, "cheer" if cheer else "gasp" if work else "",
                    int(t*7+4)%31 == 0)
        for x in (50, 99):
            c.line((x,88), (x-4,98))
        tabletop(c, 42, 76, 68, 10)
        mug(c, 91, 74)
        for x, y in ((63,80),(69,81),(66,82),(82,82),(85,81),(80,83)):
            c.rect(x,y,2,1)
        c.box(57 + (int(9*min(elapsed, 1)) if boss == "deal" and not work else 0),77,5,5)
        c.box(73, 78, 5, 6)
        if boss == "sip" and not work and not cheer:
            mug(c, 72, 64 + int(2*sin(t*6)))
        hacker, _ = idle_action(self.seed, 1, t)
        working = work or phase == Phase.ERROR or hacker == "tap"
        lift = typing_lift(t, chaos, self.reduced) if working else 0
        if not running:
            critter(c, 137, 67-lift, 1, "cheer" if cheer else "", int(t*6+9)%33 == 0)
        workstation(c, phase, chaos, t)
        if working and not running:
            c.line((133,74-lift), (141,79-lift))
            c.rect(140, 78-lift, 3, 1)
        if not running:
            corner_x, corner_y = _CORNER
            sip = not work and int(t*2) % 8 in (5, 6)
            critter(c, corner_x, corner_y, 4, "cheer" if cheer else "",
                    int(t*4) % 13 < 2, legs=0)
            mug(c, corner_x+9, corner_y+(3 if sip else 13))
        if phase == Phase.PROCESSING:
            processing_crowd(c, beat, self.reduced)
        if phase == Phase.ERROR or (phase == Phase.PROCESSING and chaos > 74):
            for n in range(3 if self.reduced else 8):
                rise = int(t*11+n*5)%23
                x, y = 188 + int(4*sin(rise/3+n)), 55-rise
                c.rect(x, y, 2, 1, 2)
                if n % 3 == 0:
                    c.rect(x-2, y-1, 2, 1)
        if cheer:
            for n in range(4 if self.reduced else 10):
                x = 102 + (n-5)*int(4+age*6)
                y = 53 - int(age*(14+n%4*6) - age*age*12) + n%3*5
                c.box(x,y,4,5) if n%3 == 0 else c.rect(x,y,2,1)
        subtitle = self.subtitle(time, beat)
        if subtitle:
            draw_subtitle(c, subtitle)
        return c.frame()
