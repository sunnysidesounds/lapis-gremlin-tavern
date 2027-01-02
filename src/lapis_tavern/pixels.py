"""Small integer raster. Drawing is at 2x logical resolution on the Lapis panel."""
import struct
import zlib

WIDTH, HEIGHT = 400, 240
W, H = WIDTH // 2, HEIGHT // 2
MASK = (1 << W) - 1
_DITHER = (int("10" * (W // 2), 2), int("01" * (W // 2), 2))
_SPARSE = int("1000" * (W // 4), 2)
_DOUBLE = [sum(3 << (2 * bit) for bit in range(8) if byte & (1 << bit))
           for byte in range(256)]


class Surface:
    def __init__(self, rows=None):
        self.rows = [0] * H if rows is None else list(rows)

    def span(self, x, y, end, shade=1):
        if not 0 <= y < H:
            return
        x, end = max(0, x), min(W, end)
        if x >= end:
            return
        mask = ((1 << (end - x)) - 1) << (W - end)
        patterns = (0, MASK, _DITHER[y % 2], (_SPARSE >> (y % 4)) if y % 2 == 0 else 0)
        ink = mask & patterns[shade]
        self.rows[y] = (self.rows[y] & ~mask) | ink

    def rect(self, x, y, w, h, shade=1):
        for row in range(max(0, y), min(H, y + h)):
            self.span(x, row, x + w, shade)

    def box(self, x, y, w, h, shade=0):
        self.rect(x, y, w, h)
        self.rect(x + 1, y + 1, w - 2, h - 2, shade)

    def line(self, a, b, shade=1):
        x, y = a
        x2, y2 = b
        dx, dy = abs(x2 - x), -abs(y2 - y)
        sx, sy = (1 if x < x2 else -1), (1 if y < y2 else -1)
        error = dx + dy
        while True:
            self.span(x, y, x + 1, shade)
            if (x, y) == (x2, y2):
                return
            twice = 2 * error
            if twice >= dy:
                error += dy
                x += sx
            if twice <= dx:
                error += dx
                y += sy

    def poly(self, points, shade=1, outline=None):
        edges = list(zip(points, points[1:] + points[:1]))
        for y in range(min(p[1] for p in points), max(p[1] for p in points) + 1):
            cross = sorted(ax + (y - ay) * (bx - ax) / (by - ay)
                           for (ax, ay), (bx, by) in edges
                           if min(ay, by) <= y < max(ay, by))
            for a, b in zip(cross[::2], cross[1::2]):
                self.span(round(a), y, round(b) + 1, shade)
        if outline is not None:
            for a, b in edges:
                self.line(a, b, outline)

    def label(self, x, y, text):
        for char in text.upper():
            for row, pattern in enumerate(FONT.get(char, FONT[" "])):
                for column, pixel in enumerate(pattern):
                    if pixel == "#":
                        self.span(x + column, y + row, x + column + 1)
            x += 4

    def frame(self):
        return b"".join(b"".join(_DOUBLE[b].to_bytes(2, "big")
                                 for b in row.to_bytes(W // 8, "big")) * 2
                        for row in self.rows)


def png(frame):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))
    scan = b"".join(b"\0" + frame[i:i + 50] for i in range(0, len(frame), 50))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 400, 240, 1, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(scan, 3)) + chunk(b"IEND", b""))


FONT = {char: value.split("/") for char, value in zip(
    " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-!/?",
    (".../.../.../.../...", ".#./#.#/###/#.#/#.#", "##./#.#/##./#.#/##.",
     ".##/#../#../#../.##", "##./#.#/#.#/#.#/##.", "###/#../##./#../###",
     "###/#../##./#../#..", ".##/#../#.#/#.#/.##", "#.#/#.#/###/#.#/#.#",
     "###/.#./.#./.#./###", "..#/..#/..#/#.#/.#.", "#.#/#.#/##./#.#/#.#",
     "#../#../#../#../###", "#.#/###/###/#.#/#.#", "#.#/###/###/###/#.#",
     ".#./#.#/#.#/#.#/.#.", "##./#.#/##./#../#..", ".#./#.#/#.#/.##/..#",
     "##./#.#/##./#.#/#.#", ".##/#../.#./..#/##.", "###/.#./.#./.#./.#.",
     "#.#/#.#/#.#/#.#/###", "#.#/#.#/#.#/#.#/.#.", "#.#/#.#/###/###/#.#",
     "#.#/#.#/.#./#.#/#.#", "#.#/#.#/.#./.#./.#.", "###/..#/.#./#../###",
     "###/#.#/#.#/#.#/###", ".#./##./.#./.#./###", "##./..#/.#./#../###",
     "##./..#/.#./..#/##.", "#.#/#.#/###/..#/..#", "###/#../##./..#/##.",
     ".##/#../###/#.#/###", "###/..#/.#./.#./.#.", "###/#.#/###/#.#/###",
     "###/#.#/###/..#/##.", ".../.../###/.../...", ".#./.#./.#./.../.#.",
     "..#/..#/.#./#../#..", "##./..#/.#./.../.#."), strict=True)}
