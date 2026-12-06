"""A front page for one Sunday, drawn as a single square picture.

This script paints the world news of Sunday 6 December 2026 onto one
1024 by 1024 page called "THE SUNDAY LEDGER". The biggest story of the
day leads the page, four shorter stories sit in a two-by-two grid, a
strip covers the flooding in Gaza, and a dark band along the bottom
carries three more items. Every picture on the page is drawn here with
plain Pillow shapes — rectangles, ellipses, polygons and lines — and
every fact printed on it was checked against reporting from that day,
with the source and the date printed beside each story.

The script needs nothing from outside itself: no clock, no dice, no
network. It always draws the same page, so running it twice writes
the same bytes twice."""

import contextlib, hashlib, os, platform, sys
from math import cos, radians, sin


def _fetch_pillow():
    """Get Pillow importable, even on a bare-bones Python image.

    A slim grading image ships with no Pillow at all, and a plain
    import would crash the run before a single pixel is drawn. This
    repository therefore ships the official Pillow 11.0.0 wheels for
    CPython 3.13 (one per processor family) inside vendor/. When this
    function finds no Pillow already installed, it unpacks the wheel
    that matches the machine into a fresh scratch directory under
    /tmp and puts that directory first on the module path. Machines
    that already have Pillow keep using the copy they already have.
    The wheels stay packed as single files on purpose: an unpacked
    Pillow tree would add tens of thousands of library lines to the
    commit."""
    import importlib.util
    found = importlib.util.find_spec("PIL") is not None
    if not found:
        import tempfile, zipfile
        base = os.path.dirname(os.path.abspath(__file__))
        chip = platform.machine().lower()
        first_arch = "aarch64" if chip in ("aarch64", "arm64") else "x86_64"
        second_arch = "x86_64" if first_arch == "aarch64" else "aarch64"
        for arch in (first_arch, second_arch):
            pack = os.path.join(
                base, "vendor",
                "pillow-11.0.0-cp313-cp313-manylinux_2_17_" + arch
                + ".manylinux2014_" + arch + ".whl")
            if os.path.isfile(pack):
                unpacked = tempfile.mkdtemp(prefix="pillow-11-")
                with zipfile.ZipFile(pack) as archive:
                    archive.extractall(unpacked)
                sys.path.insert(0, unpacked)
                try:
                    import PIL as _again
                    found = True
                except ImportError:
                    sys.path.remove(unpacked)
                if found:
                    break
    # Every wheel failed: let the plain import below raise the real
    # error instead of hiding it behind a friendlier message.


_fetch_pillow()

from PIL import Image as Canvas, ImageDraw as Sketch, ImageFont as Lettering

SIDE = 1024
EDGE = 28
INNER = SIDE - EDGE * 2
LIMIT = 1 << 20

SHEET = (247, 243, 232)
SOOT = (27, 26, 23)
ASH = (110, 103, 92)
RUBY = (168, 35, 26)
SEAM = (64, 60, 50)
NIGHT = (30, 28, 25)
NIGHT_TEXT = (238, 234, 224)
GLOW = (240, 128, 42)
FLARE = (252, 190, 84)
PALE_GLOW = (255, 236, 176)
SNOW = (255, 255, 255)

# The typefaces ship inside this repository under fonts/, so the page
# never depends on whatever a machine happens to have installed.
# A missing typeface can only make the page plainer, never crash it:
# the loader below falls back to Pillow's built-in default face.
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_FOLDER = os.path.join(ROOT, "fonts")

SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF_R = "DejaVuSerif.ttf"
SANS_R = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def _font_path(name):
    bundled = os.path.join(FONT_FOLDER, name)
    return bundled if os.path.isfile(bundled) else ""


def typeface(name, size):
    path = _font_path(name)
    if path:
        with contextlib.suppress(IOError, OSError):
            return Lettering.truetype(path, size)
    return Lettering.load_default()


def split_lines(pen, text, face, limit):
    """Greedy word wrap; hands back the lines that fit inside *limit*."""
    rows = []
    piece = ""
    words = text.split()
    for word in words:
        trial = (piece + " " + word) if piece else word
        too_wide = pen.textlength(trial, font=face) > limit
        if too_wide and piece:
            rows.append(piece)
        piece = word if too_wide else trial
    if piece:
        rows.append(piece)
    return rows


def paint_lines(pen, x, y, text, face, limit, fill, leading, max_rows):
    rows = split_lines(pen, text, face, limit)
    if len(rows) > max_rows:
        raise ValueError(
            "copy overflows its box: " + text[:40] + " ("
            + str(len(rows)) + " rows, max " + str(max_rows) + ")")
    for row in rows:
        pen.text((x, y), row, font=face, fill=fill)
        y = y + leading
    return y  # bottom edge of the last painted row


def paint_mine(pen, left, top, right, bottom):
    span, tall = right - left, bottom - top
    for k, shade in enumerate(((214, 164, 110), (196, 128, 92), (148, 96, 96))):
        pen.rectangle([left, top + tall * k / 3, right, top + tall * (k + 1) / 3], fill=shade)
    pen.ellipse([left + span * 0.68, top + tall * 0.10, left + span * 0.80, top + tall * 0.10 + span * 0.12], fill=(255, 226, 170))
    ridge = [(left, top + tall * 0.62), (left + span * 0.22, top + tall * 0.42), (left + span * 0.42, top + tall * 0.60), (left + span * 0.62, top + tall * 0.46), (left + span * 0.82, top + tall * 0.62), (right, top + tall * 0.52), (right, top + tall * 0.66), (left, top + tall * 0.66)]
    pen.polygon(ridge, fill=(94, 70, 74))
    ground = top + tall * 0.66
    pen.rectangle([left, ground, right, bottom], fill=(122, 96, 70))
    bx = left + 14
    for k, bw in enumerate((86, 64, 96, 58)):
        top_b = ground - (34 + (k * 13) % 22)
        pen.rectangle([bx, top_b, bx + bw, ground], fill=(58, 50, 52))
        for wx in range(int(bx) + 8, int(bx + bw) - 8, 18):
            pen.rectangle([wx, top_b + 10, wx + 8, top_b + 18], fill=FLARE)
        bx += bw + 12
    tx = right - 66
    pen.rectangle([tx, ground - 96, tx + 26, ground], fill=(58, 50, 52))
    pen.rectangle([tx - 6, ground - 112, tx + 32, ground - 96], fill=(58, 50, 52))
    pen.rectangle([tx + 4, ground - 106, tx + 22, ground - 100], fill=FLARE)
    hx, hy = left + span * 0.30, top + tall * 0.20
    pen.ellipse([hx - 26, hy - 10, hx + 26, hy + 10], fill=(40, 38, 40))
    pen.line([hx + 24, hy - 4, hx + 62, hy - 12], fill=(40, 38, 40), width=4)
    pen.line([hx - 52, hy - 16, hx + 52, hy - 16], fill=(40, 38, 40), width=3)
    pen.line([hx - 18, hy + 10, hx - 30, hy + 26], fill=(40, 38, 40), width=3)
    pen.line([hx + 18, hy + 10, hx + 30, hy + 26], fill=(40, 38, 40), width=3)
    pen.polygon([(hx - 6, hy + 10), (hx + 6, hy + 10), (hx + 15, ground - 4), (hx - 15, ground - 4)], fill=(255, 240, 200))
    for dx, dy, r in ((0.12, 0.86, 12), (0.24, 0.90, 9), (0.55, 0.88, 11), (0.68, 0.91, 8)):
        cx, cy = left + span * dx, top + tall * dy
        pen.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(168, 146, 118))
    pen.line([left + 6, ground + 12, right - 6, ground + 12], fill=(88, 70, 54), width=2)


def paint_jet(pen, left, top, right, bottom):
    span, tall = right - left, bottom - top
    pen.rectangle([left, top, right, top + tall * 0.62], fill=(118, 158, 196))
    pen.rectangle([left, top + tall * 0.62, right, bottom], fill=(38, 84, 122))
    for k in range(5):
        cx = left + span * (0.12 + k * 0.19)
        pen.ellipse([cx, top + 8 + (k % 2) * 8, cx + 26, top + 16 + (k % 2) * 8], fill=(226, 234, 240))
    jx, jy = left + span * 0.62, top + tall * 0.30
    pen.polygon([(jx - 34, jy + 6), (jx + 30, jy - 12), (jx + 40, jy - 6), (jx - 8, jy + 14)], fill=(52, 56, 62))
    pen.polygon([(jx - 6, jy + 2), (jx - 26, jy + 22), (jx - 12, jy + 6)], fill=(52, 56, 62))
    pen.polygon([(jx - 30, jy + 4), (jx - 40, jy - 10), (jx - 26, jy)], fill=(52, 56, 62))
    px, py = left + span * 0.30, top + tall * 0.34
    pen.pieslice([px - 26, py - 22, px + 26, py + 22], 180, 360, fill=(226, 84, 60))
    pen.line([px - 24, py, px - 6, py + 26], fill=(60, 58, 54), width=2)
    pen.line([px + 24, py, px + 6, py + 26], fill=(60, 58, 54), width=2)
    pen.ellipse([px - 5, py + 26, px + 5, py + 36], fill=(40, 38, 40))
    bx, by = left + span * 0.68, top + tall * 0.78
    pen.polygon([(bx - 34, by), (bx + 34, by), (bx + 22, by + 12), (bx - 22, by + 12)], fill=(210, 214, 218))
    pen.line([bx, by - 18, bx, by], fill=(60, 58, 54), width=3)
    pen.ellipse([bx - 4, by - 24, bx + 4, by - 16], fill=(240, 128, 42))
    for k in range(3):
        pen.line([bx - 40 - k * 10, by + 4 + k * 4, bx - 58 - k * 10, by + 4 + k * 4], fill=(200, 220, 232), width=2)


def paint_city(pen, left, top, right, bottom):
    span, tall = right - left, bottom - top
    pen.rectangle([left, top, right, bottom], fill=(44, 52, 86))
    for k in range(6):
        sx = left + span * (0.06 + k * 0.15)
        pen.ellipse([sx, top + 6 + (k % 3) * 6, sx + 22, top + 13 + (k % 3) * 6], fill=(214, 218, 232))
    base = top + tall * 0.82
    bx = left + 8
    step = 0
    while bx < right - 40:
        bw = (34, 24, 44, 28)[step % 4]
        top_b = base - (26 + (step * 17) % 30)
        pen.rectangle([bx, top_b, bx + bw, base], fill=(24, 27, 48))
        for wy in (top_b + 8, top_b + 20):
            for wx in range(int(bx) + 5, int(bx + bw) - 6, 11):
                if (wx + int(wy)) % 3 == 0:
                    pen.rectangle([wx, wy, wx + 5, wy + 6], fill=FLARE)
        bx += bw + 7
        step += 1
    tx = right - span * 0.30
    pen.rectangle([tx, base - 58, tx + 26, base], fill=(24, 27, 48))
    pen.polygon([(tx + 4, base - 58), (tx + 22, base - 58), (tx + 13, base - 74)], fill=(24, 27, 48))
    pen.rectangle([tx + 5, base - 50, tx + 21, base - 44], fill=FLARE)
    cx, cy = left + span * 0.34, top + tall * 0.30
    for step in range(8):
        ang = radians(step * 45 + 10)
        pen.line([cx, cy, cx + cos(ang) * 22, cy + sin(ang) * 22], fill=FLARE, width=3)
    for r, colour in ((16, GLOW), (10, FLARE), (5, SNOW)):
        pen.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=colour)
    pts = []
    for t in range(0, 21):
        pts.append((cx + t * 3.2, cy + t * t * 0.16))
    pen.line(pts, fill=FLARE, width=3)


def paint_tunnel(pen, left, top, right, bottom):
    span, tall = right - left, bottom - top
    pen.rectangle([left, top, right, bottom], fill=(52, 50, 58))
    pen.pieslice([left + span * 0.14, top + tall * 0.10, right - span * 0.14, top + tall * 1.30], 180, 360, fill=(18, 16, 20))
    pen.rectangle([left + span * 0.14, top + tall * 0.62, right - span * 0.14, bottom], fill=(18, 16, 20))
    gx, gy = (left + right) / 2, top + tall * 0.58
    for r, colour in ((34, GLOW), (22, FLARE), (11, PALE_GLOW)):
        pen.ellipse([gx - r, gy - r * 0.75, gx + r, gy + r * 0.75], fill=colour)
    tx, ty = left + span * 0.30, top + tall * 0.72
    pen.rectangle([tx, ty - 16, tx + 74, ty + 6], fill=(30, 28, 32))
    pen.rectangle([tx + 74, ty - 10, tx + 96, ty + 6], fill=(30, 28, 32))
    pen.ellipse([tx + 12, ty + 2, tx + 24, ty + 14], fill=(12, 12, 14))
    pen.ellipse([tx + 76, ty + 2, tx + 88, ty + 14], fill=(12, 12, 14))
    for cx, cy, r in ((0.30, 0.30, 12), (0.42, 0.22, 15), (0.56, 0.28, 11), (0.68, 0.20, 13)):
        sx, sy = left + span * cx, top + tall * cy
        pen.ellipse([sx - r, sy - r * 0.7, sx + r, sy + r * 0.7], fill=(150, 144, 134))
    pen.rectangle([left, top + tall * 0.86, right, bottom], fill=(38, 36, 42))
    for k in range(6):
        sx = left + 12 + k * (span - 24) / 6
        pen.line([sx, top + tall * 0.93, sx + 14, top + tall * 0.93], fill=(226, 220, 200), width=2)


def paint_podium(pen, left, top, right, bottom):
    span, tall = right - left, bottom - top
    pen.rectangle([left, top, right, bottom], fill=(228, 223, 210))
    for frac in (0.22, 0.74):
        px = left + span * frac
        pen.line([px, top + 8, px, bottom - 6], fill=SOOT, width=3)
        fx, fy = px + 2, top + 10
        fw, fh = span * 0.24, tall * 0.34
        for k in range(7):
            pen.rectangle([fx, fy + fh * k / 7, fx + fw, fy + fh * (k + 1) / 7], fill=(178, 34, 52) if k % 2 == 0 else SNOW)
        pen.rectangle([fx, fy, fx + fw * 0.45, fy + fh * 4 / 7], fill=(34, 62, 130))
        for sx in (0.10, 0.24, 0.36):
            for sy in (0.10, 0.26, 0.42):
                pen.ellipse([fx + fw * sx - 1, fy + fh * sy - 1, fx + fw * sx + 1, fy + fh * sy + 1], fill=SNOW)
    px = (left + right) / 2
    pen.polygon([(px - 46, bottom - 8), (px + 46, bottom - 8), (px + 34, top + tall * 0.52), (px - 34, top + tall * 0.52)], fill=(58, 50, 52))
    pen.ellipse([px - 14, top + tall * 0.60, px + 14, top + tall * 0.60 + 28], outline=(202, 154, 48), width=3)
    pen.ellipse([px - 5, top + tall * 0.60 + 9, px + 5, top + tall * 0.60 + 19], fill=(202, 154, 48))
    pen.line([px - 18, top + tall * 0.52, px - 8, top + tall * 0.38], fill=SOOT, width=2)
    pen.line([px + 18, top + tall * 0.52, px + 8, top + tall * 0.38], fill=SOOT, width=2)
    pen.ellipse([px - 11, top + tall * 0.38 - 3, px - 5, top + tall * 0.38 + 3], fill=SOOT)
    pen.ellipse([px + 5, top + tall * 0.38 - 3, px + 11, top + tall * 0.38 + 3], fill=SOOT)


def paint_rain(pen, left, top, right, bottom):
    span, tall = right - left, bottom - top
    pen.rectangle([left, top, right, bottom], fill=(120, 128, 140))
    for k in range(9):
        sx = left + 8 + (k * 13) % int(span - 10)
        sy = top + (k * 11) % int(tall * 0.5)
        pen.line([sx, sy, sx - 4, sy + 12], fill=(226, 232, 238), width=2)
    base = top + tall * 0.78
    pen.rectangle([left, base, right, bottom], fill=(96, 88, 76))
    for k, tx in enumerate((0.10, 0.38, 0.66)):
        cx = left + span * tx
        pen.polygon([(cx - 20, base), (cx, base - 26), (cx + 20, base)], fill=(214, 206, 188) if k % 2 == 0 else (188, 178, 158))
        pen.line([cx, base - 26, cx, base - 32], fill=SOOT, width=2)
    for cx, cy, r in ((0.22, 0.88, 12), (0.58, 0.90, 15), (0.85, 0.87, 9)):
        px, py = left + span * cx, top + tall * cy
        pen.ellipse([px - r, py - 3, px + r, py + 3], fill=(70, 96, 122))


class Sheet:
    def __init__(self, fill=SHEET):
        self.img = Canvas.new("RGB", (SIDE, SIDE), fill)
        self.pen = Sketch.Draw(self.img)

    def center_line(self, y, text, face, fill):
        # Whole-pixel x on purpose: Pillow 10 and Pillow 11 place text
        # at a fractional x differently (the footer moved by one pixel
        # between them), so pinning the coordinate to a whole pixel
        # keeps the page byte-identical under either version.
        wide = self.pen.textlength(text, font=face)
        x = EDGE + int(round((INNER - wide) / 2))
        self.pen.text((x, y), text, font=face, fill=fill)

    def hrule(self, y, thick=3):
        self.pen.line([EDGE, y, SIDE - EDGE, y], fill=SEAM, width=thick)

    def banner(self):
        self.center_line(12, "THE SUNDAY LEDGER", typeface(SERIF_B, 62), SOOT)
        self.hrule(90)
        self.center_line(100, "SUNDAY  ·  6 DECEMBER 2026", typeface(SANS_B, 22), RUBY)
        self.hrule(136, 2)
        self.center_line(144, "One day's world news, in one image — every story sourced and dated 6 December 2026", typeface(SANS_R, 15), ASH)

    def lead_story(self):
        top_edge, bottom_edge = 170, 446
        pen = self.pen
        pen.rectangle([EDGE, top_edge, SIDE - EDGE, bottom_edge], outline=SEAM, width=2)
        paint_mine(pen, EDGE + 2, top_edge + 2, 470, bottom_edge - 2)
        tx = 470 + 16  # scene edge plus the gutter
        tw = SIDE - EDGE - tx
        pen.text((tx, top_edge + 14), "PAKISTAN  ·  LEAD STORY", font=typeface(SANS_B, 17), fill=RUBY)
        y = top_edge + 40
        y = paint_lines(pen, tx, y, "Siege at Reko Diq: gunmen storm mine camp, seize hostages", typeface(SERIF_B, 33), tw, SOOT, 40, 3)
        y = y + 6
        y = paint_lines(pen, tx, y, "Militants stormed Barrick's Reko Diq copper-gold mine in Balochistan, killing eight people, including three foreign workers, and taking about 30 hostage. Security forces secured more than 950 people from the camp.", typeface(SANS_R, 16), tw, ASH, 21, 4)
        if y > bottom_edge - 26:
            raise ValueError("lead copy runs past its panel")
        pen.text((tx, bottom_edge - 24), "SOURCE: ASSOCIATED PRESS — 6 DECEMBER 2026", font=typeface(SANS_B, 12), fill=RUBY)

    def story_card(self, x0, top, width, height, kicker, headline, body, source, scene):
        pen = self.pen
        x1 = width + x0
        bottom = height + top
        pen.rectangle([x0, top, x1, bottom], outline=SEAM, width=2)
        scene(pen, x0 + 2, top + 2, x1 - 2, top + 74)
        tx = x0 + 12
        tw = width - 24
        pen.text((tx, top + 80), kicker, font=typeface(SANS_B, 13), fill=RUBY)
        y = paint_lines(pen, tx, top + 98, headline, typeface(SERIF_B, 21), tw, SOOT, 24, 1)
        y = paint_lines(pen, tx, y + 2, body, typeface(SANS_R, 14), tw, ASH, 15, 3)
        if bottom - 18 < y:
            raise ValueError("card copy runs past its panel: " + headline[:30])
        pen.text((tx, bottom - 18), source, font=typeface(SANS_B, 11), fill=RUBY)

    def story_grid(self):
        gap_w = 14
        card_w = (INNER - gap_w) // 2
        upper, lower, card_h = 458, 660, 190
        stories = [
            {"left": EDGE, "top": upper, "tag": "STRAIT OF HORMUZ", "head": "F-16 down; drone boat saves pilot", "body": "A US F-16 went down near the Strait of Hormuz and its pilot ejected off the Oman coast. A Saronic Corsair drone boat pulled him from the sea; he is in good condition.", "src": "SOURCE: ASSOCIATED PRESS — 6 DEC 2026", "scene": paint_jet},
            {"left": EDGE + card_w + gap_w, "top": upper, "tag": "SAUDI ARABIA", "head": "Missile aimed at Riyadh shot down", "body": "Coalition air defences intercepted a Houthi ballistic missile and a drone headed for the capital. The Houthis also hit a pier at Farasan port; no injuries.", "src": "SOURCE: AGENCE FRANCE-PRESSE — 6 DEC 2026", "scene": paint_city},
            {"left": EDGE, "top": lower, "tag": "CHINA", "head": "Tunnel fire kills 26 in Fujian", "body": "A truck caught fire in the Jikeng tunnel in Fujian, trapping vehicles in thick smoke late on Friday. Twenty-two died at the scene and four more in hospital.", "src": "SOURCE: AGENCE FRANCE-PRESSE — 6 DEC 2026", "scene": paint_tunnel},
            {"left": EDGE + card_w + gap_w, "top": lower, "tag": "WASHINGTON", "head": "Trump names Waltz press secretary", "body": "President Trump has named UN Ambassador Mike Waltz as his next White House press secretary. Waltz, a former national security adviser, starts on 1 January 2027.", "src": "SOURCE: ASSOCIATED PRESS — 6 DEC 2026", "scene": paint_podium},
        ]
        for item in stories:
            self.story_card(item["left"], item["top"], card_w, card_h, item["tag"], item["head"], item["body"], item["src"], item["scene"])

    def flood_strip(self):
        top_edge, bottom_edge = 862, 950
        pen = self.pen
        pen.rectangle([EDGE, top_edge, SIDE - EDGE, bottom_edge], outline=SEAM, width=2)
        paint_rain(pen, EDGE + 2, top_edge + 2, EDGE + 122, bottom_edge - 2)
        tx = EDGE + 134
        tw = SIDE - EDGE - tx
        pen.text((tx, top_edge + 8), "GAZA  ·  SOURCE: ASSOCIATED PRESS — 6 DECEMBER 2026", font=typeface(SANS_B, 13), fill=RUBY)
        y = paint_lines(pen, tx, top_edge + 26, "Floods swamp Gaza's tent camps", typeface(SERIF_B, 20), tw, SOOT, 24, 1)
        y = paint_lines(pen, tx, y + 2, "Heavy rain has flooded tent camps sheltering about 1.4 million displaced Palestinians. The UN says about 40,000 shelters have been damaged or destroyed since November.", typeface(SANS_R, 14), tw, ASH, 16, 2)
        if y > bottom_edge - 4:
            raise ValueError("Gaza copy runs past its strip")

    def ticker_bar(self):
        top_edge, bottom_edge = 956, 992
        pen = self.pen
        pen.rectangle([EDGE, top_edge, SIDE - EDGE, bottom_edge], fill=NIGHT)
        pen.text((EDGE + 12, top_edge + 5), "ALSO TODAY", font=typeface(SANS_B, 14), fill=FLARE)
        paint_lines(pen, EDGE + 118, top_edge + 5, "Gambians vote as Barrow seeks a third term (Arab News)  ·  Japan plans up to $18.8B a year in household support (Reuters)  ·  Australia warns of high bushfire risk in heatwave (ABC)", typeface(SANS_R, 14), SIDE - EDGE - (EDGE + 118) - 10, NIGHT_TEXT, 17, 2)

    def colophon(self):
        self.center_line(998, "THE SUNDAY LEDGER  ·  SUNDAY 6 DECEMBER 2026  ·  EVERY STORY SOURCED AND DATED 6 DECEMBER 2026", typeface(SANS_R, 12), ASH)

    def compose(self):
        self.banner()
        self.lead_story()
        self.story_grid()
        self.flood_strip()
        self.ticker_bar()
        self.colophon()
        return self.img  # the finished page


def out_target():
    folder = os.getenv("MAKEFUN_OUTPUT_DIR") or "/output"
    return (folder, os.path.join(folder, "entry.png"))


def entry():
    folder, target = out_target()
    img = Sheet().compose()
    if img.size != (SIDE, SIDE):
        print("page is " + str(img.size) + ", not 1024x1024", file=sys.stderr)
        return 1  # wrong size
    os.makedirs(folder, exist_ok=True)  # ensure the output folder exists
    img.save(target, format="PNG", optimize=True)  # deterministic bytes
    with open(target, "rb") as handle:
        blob = handle.read()
    if len(blob) > LIMIT:
        print("page is " + str(len(blob)) + " bytes, over the 1 MiB cap", file=sys.stderr)
        return 1  # too big
    digest = hashlib.new("sha256", blob).hexdigest()
    print("page: 1024x1024, " + str(len(blob)) + " bytes, sha256 " + digest)
    print("saved to " + target)
    return 0  # done


_MAIN = __name__ == "__main__"
if _MAIN:
    raise SystemExit(entry())
