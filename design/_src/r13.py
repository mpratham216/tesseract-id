# Round 13 (TES-19), "An Indian root": a tower seen from inside, looking up; layers through time narrowing to the sky,
# drawn as nested tesseract frames. Run: python design/_src/r13.py -> rewrites the r13-root block in logo-r13.html.
# Geometry and rhythm only: stacked storeys, alternating round and angular flutes, balcony rails, light from above.
# No script, calligraphy, religious text or film imagery; everything is constructed here.
import math
import os
import re

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STONE = ["#5e2219", "#7c3122", "#9a472d", "#b8653e", "#cf8a5a", "#e0ad7e", "#ecc99f"]  # deep sandstone below -> pale buff high up
EDGE, SHADE, SKY, GOLD, LAMP = "#2a110c", "#1c0b10", "#fff6e4", "#f6d08a", "#e8973a"


def f(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def mix(a, b, t):
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def pt(r, a, cx=0.0, cy=0.0):
    return f(cx + r * math.cos(a)), f(cy + r * math.sin(a))


def defs(uid):
    """Shared light: a blur for cast shadows and the glow that falls down the shaft from the sky."""
    return (f'<defs><filter id="{uid}b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>'
            f'<radialGradient id="{uid}sky"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="{SKY}"/><stop offset="1" stop-color="{GOLD}"/></radialGradient>'
            f'<radialGradient id="{uid}glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".75"/><stop offset=".45" stop-color="{LAMP}" stop-opacity=".22"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient></defs>')


def glow(uid, r, cx=0, cy=0):
    return f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{uid}glow)" style="mix-blend-mode:screen"/>'


def sky_cell(uid, s, cx=0, cy=0, turn=0):
    """The opening at the top, with a small tesseract in it: the future, already there."""
    h, q = s / 2, s / 4.2
    return (f'<g transform="translate({f(cx)} {f(cy)}) rotate({f(turn)})">'
            f'<rect x="{f(-h)}" y="{f(-h)}" width="{f(s)}" height="{f(s)}" fill="url(#{uid}sky)" stroke="{EDGE}" stroke-width=".8"/>'
            f'<rect x="{f(-q)}" y="{f(-q)}" width="{f(2 * q)}" height="{f(2 * q)}" fill="{LAMP}"/>'
            f'<path d="M{f(-h)} {f(-h)}L{f(-q)} {f(-q)}M{f(h)} {f(-h)}L{f(q)} {f(-q)}M{f(h)} {f(h)}L{f(q)} {f(q)}M{f(-h)} {f(h)}L{f(-q)} {f(q)}" stroke="{LAMP}" stroke-width=".7" opacity=".8"/></g>')


# ---------- round storeys on a star plan ----------
def fluted_ring(r, n, depth, twist):
    """Star plan: n flutes round the circle, round and angular taking turns, bulging out from radius r by about depth."""
    step = 2 * math.pi / n
    c = r * math.sin(step / 2)  # half chord
    rr = (c * c + depth * depth) / (2 * depth)  # arc radius whose bulge equals depth
    x, y = pt(r, twist)
    d = [f"M{x} {y}"]
    for i in range(n):
        a0 = twist + i * step
        a1 = a0 + step
        x1, y1 = pt(r, a1)
        if i % 2:
            px, py = pt(r + depth * 1.7, (a0 + a1) / 2)
            d.append(f"L{px} {py}L{x1} {y1}")
        else:
            d.append(f"A{f(rr)} {f(rr)} 0 0 1 {x1} {y1}")
    return "".join(d) + "Z"


def looking_up(uid):
    """Six fluted storeys from straight below, each narrower and turned half a flute, so the rhythm spirals to the sky."""
    radii, n = [58, 47, 37, 28.5, 21, 14.5], 24
    out = [defs(uid)]
    for i, r in enumerate(radii):
        tw = -math.pi / 2 + i * math.pi / n
        inner = radii[i + 1] if i + 1 < len(radii) else 9
        g = f"{uid}r{i}"
        out.append(f'<defs><radialGradient id="{g}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{f(r * 1.1)}">'
                   f'<stop offset="{f(inner / (r * 1.1))}" stop-color="{mix(STONE[i + 1], SKY, .18)}"/><stop offset="1" stop-color="{mix(STONE[i], SHADE, .25)}"/></radialGradient></defs>')
        if i:  # each storey's balcony casts a soft shadow on the wall below it
            out.append(f'<path d="{fluted_ring(r * 1.04, n, r * .055, tw)}" fill="{SHADE}" opacity=".55" filter="url(#{uid}b)"/>')
        out.append(f'<path d="{fluted_ring(r, n, r * .055, tw)}" fill="url(#{g})" stroke="{EDGE}" stroke-width=".7"/>')
        out.append(f'<path d="{fluted_ring(r * .9, n, r * .05, tw)}" fill="none" stroke="{SKY}" stroke-width=".8" stroke-dasharray=".8 1.6" opacity=".9"/>')
    out.append(f'<circle r="9" fill="url(#{uid}sky)" stroke="{EDGE}" stroke-width=".7"/>')
    out.append(sky_cell(uid, 8, turn=6 * 11.25))
    out.append(glow(uid, 34))
    return "".join(out)


# ---------- square storeys: the tesseract as a shaft ----------
def fluted_square(s, k, depth, cx=0.0, cy=0.0):
    """A square storey whose sides carry k flutes each, round and angular taking turns, bulging outward."""
    h = s / 2
    corners = [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]
    d = [f"M{f(cx - h)} {f(cy - h)}"]
    for c in range(4):
        (ax, ay), (bx, by) = corners[c], corners[(c + 1) % 4]
        nx, ny = (by - ay) / s, -(bx - ax) / s
        for j in range(k):
            t0, t1 = j / k, (j + 1) / k
            x1, y1 = ax + (bx - ax) * t1, ay + (by - ay) * t1
            if j % 2:
                tm = (t0 + t1) / 2
                d.append(f"L{f(ax + (bx - ax) * tm + nx * depth)} {f(ay + (by - ay) * tm + ny * depth)}L{f(x1)} {f(y1)}")
            else:
                rr = s / k * .64
                d.append(f"A{f(rr)} {f(rr)} 0 0 1 {f(x1)} {f(y1)}")
    return "".join(d) + "Z"


SIDE = {"top": .0, "right": .38, "bottom": .55, "left": .15}  # light falls from the sky; each wall faces it differently


def walls(uid, i, s0, c0, s1, c1, base):
    """The four walls between one storey's lip (s0 at c0) and the next storey up (s1 at c1), shaded by side and height."""
    (x0, y0), (x1, y1), h0, h1 = c0, c1, s0 / 2, s1 / 2
    o = [(x0 - h0, y0 - h0), (x0 + h0, y0 - h0), (x0 + h0, y0 + h0), (x0 - h0, y0 + h0)]
    n = [(x1 - h1, y1 - h1), (x1 + h1, y1 - h1), (x1 + h1, y1 + h1), (x1 - h1, y1 + h1)]
    out = []
    for k, side in enumerate(["top", "right", "bottom", "left"]):
        a, b = k, (k + 1) % 4
        mo = ((o[a][0] + o[b][0]) / 2, (o[a][1] + o[b][1]) / 2)
        mn = ((n[a][0] + n[b][0]) / 2, (n[a][1] + n[b][1]) / 2)
        g = f"{uid}w{i}{k}"
        dark = mix(base, SHADE, .35 + SIDE[side])
        lit = mix(base, SKY, .25 - SIDE[side] * .3)
        out.append(f'<defs><linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{f(mo[0])}" y1="{f(mo[1])}" x2="{f(mn[0])}" y2="{f(mn[1])}">'
                   f'<stop offset="0" stop-color="{dark}"/><stop offset="1" stop-color="{lit}"/></linearGradient></defs>')
        out.append(f'<path d="M{f(o[a][0])} {f(o[a][1])}L{f(o[b][0])} {f(o[b][1])}L{f(n[b][0])} {f(n[b][1])}L{f(n[a][0])} {f(n[a][1])}Z" fill="url(#{g})" stroke="{EDGE}" stroke-width=".5"/>')
    return "".join(out)


def shaft(uid, sizes, centres, ks, sky):
    out = [defs(uid)]
    for i, (s, c, k) in enumerate(zip(sizes, centres, ks)):
        lip = s * .86
        nxt_s, nxt_c = (sizes[i + 1], centres[i + 1]) if i + 1 < len(sizes) else (sky, c)
        if i:
            out.append(f'<path d="{fluted_square(s * 1.04, k, s / k * .4, *c)}" fill="{SHADE}" opacity=".5" filter="url(#{uid}b)"/>')
        out.append(f'<path d="{fluted_square(s, k, s / k * .4, *c)}" fill="{mix(STONE[i + 1], SKY, .1)}" stroke="{EDGE}" stroke-width=".7"/>')
        out.append(f'<rect x="{f(c[0] - lip / 2 - 1.6)}" y="{f(c[1] - lip / 2 - 1.6)}" width="{f(lip + 3.2)}" height="{f(lip + 3.2)}" fill="none" stroke="{SKY}" stroke-width=".9" stroke-dasharray=".9 1.9" opacity=".9"/>')
        out.append(walls(uid, i, lip, c, nxt_s, nxt_c, STONE[i]))
    cx, cy = centres[-1]
    out.append(sky_cell(uid, sky, cx, cy))
    out.append(glow(uid, 30, cx, cy))
    return "".join(out)


def storeys_in_time(uid):
    """Square storeys from straight below: the tesseract drawing and the tower are the same picture."""
    return shaft(uid, [108, 80, 58, 41, 28], [(0, 0)] * 5, [9, 7, 5, 5, 3], 13)


def at_an_angle(uid):
    """The same shaft seen off-axis: storeys drift up and to the right, near walls thick, far walls thin."""
    sizes = [110, 86, 66, 50, 37, 27]
    centres = [(-1, 1), (2.6, -2.6), (5.4, -5.4), (7.4, -7.4), (8.8, -8.8), (9.8, -9.8)]
    return shaft(uid, sizes, centres, [9, 7, 7, 5, 5, 3], 12)


# ---------- corbel tiers ----------
def cell_path(w, h):
    return f"M{f(-w / 2)} 0V{f(h * .45)}A{f(w / 2)} {f(w / 2 * 1.05)} 0 0 0 {f(w / 2)} {f(h * .45)}V0Z"


def reach_in(uid):
    """Under a balcony, tiers of small cells step inward; each tier a layer in time, one cell lit and within reach."""
    tiers = [(54, 28), (44, 22), (35, 17), (27, 13), (20, 9)]
    lit = (2, 3)
    out = [defs(uid), f'<circle r="61" fill="{mix(STONE[0], SHADE, .3)}"/>',
           f'<path d="{fluted_ring(57, 24, 3.2, -math.pi / 2)}" fill="{STONE[1]}" stroke="{EDGE}" stroke-width=".7"/>']
    for t, (r, n) in enumerate(tiers):
        g = f"{uid}c{t}"
        out.append(f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(STONE[t + 2], SHADE, .3)}"/>'
                   f'<stop offset="1" stop-color="{mix(STONE[t + 2], SKY, .3)}"/></linearGradient></defs>')
        out.append(f'<circle r="{f(r + 2.5)}" fill="{SHADE}" opacity=".5" filter="url(#{uid}b)"/>')
        out.append(f'<circle r="{f(r + 1)}" fill="{mix(STONE[t + 1], SHADE, .2)}" stroke="{EDGE}" stroke-width=".7"/>')
        w, h = 2 * math.pi * r / n * .8, 9
        for j in range(n):
            deg = (j + (t % 2) * .5) * 360 / n
            fill = "url(#" + uid + "lit)" if (t, j) == lit else f"url(#{g})"
            out.append(f'<path d="{cell_path(w, h)}" transform="rotate({f(deg)}) translate(0 {f(-r)})" fill="{fill}" stroke="{EDGE}" stroke-width=".6"/>')
    out.append(f'<defs><linearGradient id="{uid}lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LAMP}"/><stop offset="1" stop-color="{SKY}"/></linearGradient></defs>')
    deg = (lit[1] + (lit[0] % 2) * .5) * 360 / tiers[lit[0]][1]
    out.append(f'<circle r="12" fill="url(#{uid}glow)" transform="rotate({f(deg)}) translate(0 {f(-tiers[lit[0]][0] + 4)})" style="mix-blend-mode:screen"/>')
    out.append(f'<circle r="15" fill="{SHADE}" opacity=".5" filter="url(#{uid}b)"/>')
    out.append(f'<circle r="13.5" fill="url(#{uid}sky)" stroke="{EDGE}" stroke-width=".7"/>')
    out.append(sky_cell(uid, 10))
    out.append(glow(uid, 26))
    return "".join(out)


MARKS = [
    ("up", "Looking up", looking_up, False,
     "You stand inside the tower and look straight up: six fluted storeys, each narrower and turned half a flute, rise to a small tesseract in the sky. It's every layer between today and the change, already passed through.",
     "Motion: yes. Inside out can move the sky cell along the shaft; no storey changes."),
    ("time", "Storeys in time", storeys_in_time, True,
     "The tesseract drawing and the tower from below turn out to be the same picture. Nested frames are storeys, the walls are lit from the top, and the future is the bright cell where they end.",
     "Motion: yes, closest to round 5. The frames stay and the lit cell does Inside out."),
    ("angle", "At an angle", at_an_angle, False,
     "The same shaft, seen as you lean back: the storeys drift up and away, the near walls are deep and the far walls are thin. Confidence is solid where you stand and narrows to the edge you can't see.",
     "Motion: yes. The cell could do Inside out along the drift."),
    ("reach", "Reach in", reach_in, True,
     "Under a balcony, tiers of small cells step in towards the sky. Each tier is a layer in time, and one cell glows within reach: the change you can open and test before it is real.",
     "Motion: partly. The lit cell could do Inside out; the tiers stay still."),
]


def figure(key, name, fn, pick, story, motion):
    big = f'<svg viewBox="-64 -64 128 128" width="260" height="260" role="img" aria-label="Indian root mark, {name}">{fn(key)}</svg>'
    mid = f'<svg viewBox="-64 -64 128 128" width="64" height="64" aria-hidden="true">{fn(key + "m")}</svg>'
    small = f'<svg viewBox="-64 -64 128 128" width="32" height="32" aria-hidden="true">{fn(key + "s")}</svg>'
    tag = '<span class="fight">I\'d fight for this</span>' if pick else ""
    return (f'<figure class="root{" pick" if pick else ""}">\n<div class="marks">{big}<div class="sizes">{mid}{small}</div></div>\n'
            f'<figcaption><span class="n"><b>{name}</b>{tag}</span>\n<p>{story}</p>\n<span class="motion">{motion}</span></figcaption>\n</figure>')


if __name__ == "__main__":
    p = os.path.join(OUT, "logo-r13.html")
    html = open(p, encoding="utf-8").read()
    block = "\n".join(figure(*m) for m in MARKS)
    html, n = re.subn(r"<!-- r13-root -->.*?<!-- /r13-root -->", lambda _: f"<!-- r13-root -->\n{block}\n<!-- /r13-root -->", html, flags=re.S)
    assert n == 1, "markers missing"
    open(p, "w", encoding="utf-8", newline="\n").write(html)
    print("wrote", p)
