#!/usr/bin/env python3
"""Build the AEIDE bookplate: an ex libris in one ink whose QR code opens the
unlisted listening page, https://wrath-sing-goddess.com/aeide (docs/aeide/,
built by tools/build_web.py). Ported from the Lucretius edition's AVDI plate.

Writes
    art/bookplate.svg                the plate, 3.2 x 4.5 in, black on white
    print-build/bookplate.pdf        the same at size, vector (headless Chrome)
    print-build/bookplate.png        600 dpi proof

and then checks that the code decodes (OpenCV), clean and blurred, before
it reports success. Requires segno (pip install segno) and Playwright.

The code is QR version 5 at error-correction level H (30%), the level that
lets a small emblem sit over its centre: the Shield of Achilles in little,
the sun at its boss inside the rim. The address is encoded in lower case,
as the site serves it (paths are case-sensitive), which is why it does not
fit the smaller version 4. The finder squares stay square and solid
(rounded ones defeat some decoders) and the white quiet zone (four modules)
is kept clear of ornament; those two things are what make a styled code
still scan. Print it no smaller than about 1.2 in across the code.

Usage:
    python tools/build_bookplate.py
"""
from __future__ import annotations
import math
from pathlib import Path

import segno

ROOT = Path(__file__).resolve().parent.parent
URL = "https://wrath-sing-goddess.com/aeide"
SVG_OUT = ROOT / "art" / "bookplate.svg"
BUILD = ROOT / "print-build"

# the plate, in hundredths of an inch
W, H = 320, 450
INK = "#000"
FONT = "'Palatino Linotype','Book Antiqua',Palatino,Georgia,serif"

# the code: centre, and size including its quiet zone
QX, QY, QSIZE, QUIET = 160, 180, 150, 4


def f(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


def shield(cx: float, cy: float, r: float) -> str:
    """The Shield of Achilles in little (18.478-608): the rim, one inner
    register, and the unwearied sun at the boss with eight rays."""
    rays = []
    for k in range(8):
        t = math.radians(-90 + 45 * k)
        rays.append(f"M{f(cx + r*.30*math.cos(t))} {f(cy + r*.30*math.sin(t))}"
                    f"L{f(cx + r*.50*math.cos(t))} {f(cy + r*.50*math.sin(t))}")
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="#fff" '
            f'stroke="{INK}" stroke-width="{f(r * .13)}"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .68)}" fill="none" '
            f'stroke="{INK}" stroke-width="{f(r * .07)}"/>'
            f'<path d="{"".join(rays)}" fill="none" stroke="{INK}" '
            f'stroke-width="{f(r * .09)}" stroke-linecap="round"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .19)}" fill="{INK}"/>')


def corner(cx: float, cy: float, r: float) -> str:
    """A small boss for each corner of the frame."""
    return (f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="#fff" '
            f'stroke="{INK}" stroke-width="{f(r * .22)}"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .38)}" fill="{INK}"/>')


def qr_group(dot: float = .46, clear: float = 3.7, emblem: bool = True) -> str:
    """The code as one-ink SVG: round data dots, square finders (rounded
    finders defeat some decoders), the shield over a cleared centre."""
    qr = segno.make(URL, error="h", micro=False)
    assert qr.version == 5, qr.version
    rows = [list(r) for r in qr.matrix]
    n = len(rows)
    m = QSIZE / (n + 2 * QUIET)                 # module size
    x0 = QX - QSIZE / 2 + QUIET * m
    y0 = QY - QSIZE / 2 + QUIET * m
    finders = [(0, 0), (0, n - 7), (n - 7, 0)]  # (row, col)

    def in_finder(r: int, c: int) -> bool:
        return any(fr <= r < fr + 7 and fc <= c < fc + 7 for fr, fc in finders)

    c0 = (n - 1) / 2
    out = [f'<rect x="{f(QX - QSIZE/2)}" y="{f(QY - QSIZE/2)}" width="{f(QSIZE)}" '
           f'height="{f(QSIZE)}" fill="#fff"/>']
    dots = []
    for r in range(n):
        for c in range(n):
            if not rows[r][c] or in_finder(r, c):
                continue
            if emblem and math.hypot(r - c0, c - c0) < clear:
                continue
            if dot >= .5:
                dots.append(f"M{f(x0 + c*m)} {f(y0 + r*m)}h{f(m)}v{f(m)}h-{f(m)}z")
                continue
            dots.append(f"M{f(x0 + (c + .5) * m)} {f(y0 + (r + .5) * m)}m-{f(dot*m)} 0"
                        f"a{f(dot*m)} {f(dot*m)} 0 1 0 {f(2*dot*m)} 0"
                        f"a{f(dot*m)} {f(dot*m)} 0 1 0 -{f(2*dot*m)} 0")
    out.append(f'<path d="{"".join(dots)}" fill="{INK}"/>')
    for fr, fc in finders:
        x, y = x0 + fc * m, y0 + fr * m
        out.append(f'<path fill-rule="evenodd" fill="{INK}" d="M{f(x)} {f(y)}h{f(7*m)}v{f(7*m)}h-{f(7*m)}z'
                   f'M{f(x+m)} {f(y+m)}h{f(5*m)}v{f(5*m)}h-{f(5*m)}z"/>'
                   f'<rect x="{f(x+2*m)}" y="{f(y+2*m)}" width="{f(3*m)}" height="{f(3*m)}" fill="{INK}"/>')
    # the emblem over the cleared centre
    ex, ey = x0 + (c0 + .5) * m, y0 + (c0 + .5) * m
    if emblem:
        out.append(shield(ex, ey, (clear - .55) * m))
    return "\n".join(out)


def laurel(side: int) -> str:
    """One branch of the wreath, from the knot at the foot up one side,
    kept clear of the code's quiet zone. side = -1 left, +1 right."""
    R = 120
    a0, a1 = 99, 214                 # degrees, measured for the left branch
    steps = 15
    stem, leaves, berries = [], [], []
    def pt(a: float, rr: float = R) -> tuple[float, float]:
        t = math.radians(a)
        x = QX + rr * math.cos(t)
        return (QX - (x - QX) if side > 0 else x), QY + rr * math.sin(t)
    sx, sy = pt(a0)
    ex, ey = pt(a1)
    sweep = 1 if side < 0 else 0
    stem = (f'<path d="M{f(sx)} {f(sy)} A{R} {R} 0 0 {sweep} {f(ex)} {f(ey)}" '
            f'fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>')
    for i in range(steps):
        u = i / (steps - 1)
        a = a0 + (a1 - a0) * (0.04 + 0.92 * u)
        x, y = pt(a)
        t = math.radians(a)
        tx, ty = -math.sin(t), math.cos(t)          # along the branch (left)
        if side > 0:
            tx = -tx
        L = 17 - 7 * u                               # leaves shrink to the tip
        Wd = L * .36
        for out_side in (1, -1):
            # outward normal for the left branch is (cos t, sin t)
            nx, ny = math.cos(t), math.sin(t)
            if side > 0:
                nx = -nx
            ang = math.radians(38)
            dx = tx * math.cos(ang) + out_side * nx * math.sin(ang)
            dy = ty * math.cos(ang) + out_side * ny * math.sin(ang)
            rot = math.degrees(math.atan2(dy, dx))
            # alternate: inner leaves sit half a step on
            if out_side < 0:
                if i == steps - 1:
                    continue
                a2 = a0 + (a1 - a0) * (0.04 + 0.92 * (i + .5) / (steps - 1))
                x2, y2 = pt(a2)
            else:
                x2, y2 = x, y
            leaves.append(
                f'<path transform="translate({f(x2)} {f(y2)}) rotate({f(rot)})" '
                f'd="M0 0Q{f(L*.45)} {f(-Wd)} {f(L)} 0Q{f(L*.45)} {f(Wd)} 0 0Z"/>')
        if i % 4 == 2:
            bx, by = pt(a + 3, R + 6)
            berries.append(f'<circle cx="{f(bx)}" cy="{f(by)}" r="1.9"/>')
    # a terminal leaf along the stem at the tip
    t = math.radians(a1)
    tx, ty = -math.sin(t), math.cos(t)
    if side > 0:
        tx = -tx
    rot = math.degrees(math.atan2(ty, tx))
    leaves.append(f'<path transform="translate({f(ex)} {f(ey)}) rotate({f(rot)})" '
                  f'd="M0 0Q4.5 -3.6 11 0Q4.5 3.6 0 0Z"/>')
    return (stem + f'<g fill="{INK}">' + "".join(leaves) + "".join(berries) + "</g>")


def ribbon() -> str:
    """The knot where the two branches cross, with two tails."""
    x, y = QX, QY + 120 * math.sin(math.radians(99)) + 2
    return (f'<g fill="{INK}">'
            f'<path d="M{f(x)} {f(y)}c-7 -7 -16 -7 -16 0s9 7 16 0z'
            f'M{f(x)} {f(y)}c7 -7 16 -7 16 0s-9 7 -16 0z"/>'
            f'<path d="M{f(x-1.5)} {f(y+1)}l-10 14 4 -1 2 4 7 -15z'
            f'M{f(x+1.5)} {f(y+1)}l10 14 -4 -1 -2 4 -7 -15z"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="3.2"/>'
            f'</g>'
            f'<path d="M{f(x-11)} {f(y)}c3 -2 5 -2 7 0M{f(x+11)} {f(y)}c-3 -2 -5 -2 -7 0" '
            f'fill="none" stroke="#fff" stroke-width=".8"/>')


def meander(y: float, flip: bool = False) -> str:
    """The Greek-key band of the cover (art/iliad-cover.svg), at half scale."""
    x0, x1, cell = 40, 280, 20
    n = (x1 - x0) // cell
    paths = [f"M{x0} {f(y+2.5)}H{x1}", f"M{x0} {f(y+17)}H{x1}"]
    for k in range(n):
        x = x0 + k * cell
        paths.append(f"M{f(x+14)} {f(y+17)}V{f(y+5.5)}H{f(x+5.5)}V{f(y+13)}H{f(x+9.5)}")
    g = f'<path d="{"".join(paths)}" fill="none" stroke="{INK}" stroke-width="1.8"/>'
    if flip:
        g = f'<g transform="rotate(180 160 {f(y+10)})">{g}</g>'
    return g


def build_svg() -> str:
    corners = "".join(corner(cx, cy, 6.2) for cx, cy in
                      [(13, 13), (W-13, 13), (13, H-13), (W-13, H-13)])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W/100}in" height="{H/100}in"
     role="img" aria-label="Bookplate: Ex libris, AEIDE, a laurel wreath around a QR code that opens wrath-sing-goddess.com/aeide">
  <!-- Built by tools/build_bookplate.py; do not edit by hand. One ink. -->
  <rect width="{W}" height="{H}" fill="#fff"/>
  <rect x="6" y="6" width="{W-12}" height="{H-12}" fill="none" stroke="{INK}" stroke-width="3"/>
  <rect x="13" y="13" width="{W-26}" height="{H-26}" fill="none" stroke="{INK}" stroke-width=".9"/>
  {corners}
  {meander(26)}
  <g font-family="{FONT}" fill="{INK}" text-anchor="middle">
    <text x="160" y="66" font-size="12.5" letter-spacing="5.5">EX&#8202;LIBRIS</text>
  </g>
  <line x1="96" y1="86" x2="224" y2="86" stroke="{INK}" stroke-width=".6"/>
  <circle cx="92" cy="86" r="1.3" fill="{INK}"/><circle cx="228" cy="86" r="1.3" fill="{INK}"/>
  {laurel(-1)}
  {laurel(1)}
  {ribbon()}
  {qr_group()}
  <g font-family="{FONT}" fill="{INK}" text-anchor="middle">
    <text x="163" y="350" font-size="34" letter-spacing="8">ΑΕΙΔΕ</text>
    <text x="160" y="370" font-size="10.5" font-style="italic">ἄειδε δ’ ἄρα κλέα ἀνδρῶν</text>
    <text x="160" y="390" font-size="7.2" letter-spacing="1.4">WRATH-SING-GODDESS.COM/AEIDE</text>
  </g>
  {meander(404, flip=True)}
</svg>
"""


def render_and_check(svg: str) -> None:
    import cv2
    import numpy as np
    from playwright.sync_api import sync_playwright
    BUILD.mkdir(exist_ok=True)
    html = ("<!doctype html><html><head><style>@page{size:3.2in 4.5in;margin:0}"
            "html,body{margin:0}svg{display:block}</style></head><body>"
            + svg + "</body></html>")
    tmp = BUILD / "bookplate.html"
    tmp.write_text(html, encoding="utf-8")
    png = BUILD / "bookplate.png"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 307, "height": 432},
                        device_scale_factor=600 / 96)
        pg.goto(tmp.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(png))
        pg.pdf(path=str(BUILD / "bookplate.pdf"), width="3.2in", height="4.5in",
               print_background=True)
        b.close()
    tmp.unlink()
    img = cv2.imread(str(png), cv2.IMREAD_GRAYSCALE)
    det = cv2.QRCodeDetector()
    trials = {"600 dpi": img,
              "150 dpi": cv2.resize(img, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA),
              "blurred": cv2.GaussianBlur(cv2.resize(img, None, fx=.33, fy=.33,
                                                     interpolation=cv2.INTER_AREA), (5, 5), 1.6),
              "smudged": cv2.erode(cv2.resize(img, None, fx=.33, fy=.33,
                                              interpolation=cv2.INTER_AREA),
                                   np.ones((2, 2), np.uint8))}
    bad = []
    for name, im in trials.items():
        data, *_ = det.detectAndDecode(im)
        print(f"  decode {name:8s} -> {data or 'FAILED'}")
        if data != URL:
            bad.append(name)
    if bad:
        raise SystemExit(f"bookplate does not scan: {', '.join(bad)}")


def main() -> None:
    svg = build_svg()
    SVG_OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {SVG_OUT.relative_to(ROOT)}")
    render_and_check(svg)
    print("wrote print-build/bookplate.pdf and bookplate.png; the code scans")


if __name__ == "__main__":
    main()
