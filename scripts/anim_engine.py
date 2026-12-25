"""Draws our own exercise animations as small animated SVG files.

A stick figure is posed with joint angles or hand/foot targets, and the poses are
blended into frames. No photos, GIFs or third-party media are used.
Canvas is 200x200 with the floor at y=180. The side-view figure faces right.
Angles: 0 = straight down, 90 = forward (right), 180 = straight up.
"""
import math

TORSO, UPPER, FORE, THIGH, SHIN = 44, 23, 23, 31, 31
LIME, NEAR, FAR, GEAR, FRAME, BG = "#ccff00", "#e4e4e7", "#74747f", "#a5b4fc", "#3f3f4d", "#0d0d14"
GEAR_FAR = "#5b6390"


def polar(root, length, angle):
    a = math.radians(angle)
    return (root[0] + length * math.sin(a), root[1] + length * math.cos(a))


def bend_to(root, target, l1, l2, bend):
    """Two-bone reach. Returns the middle joint and the reachable end point."""
    vx, vy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(vx, vy) or 0.001
    reach = min(d, l1 + l2 - 0.2)
    ux, uy = vx / d, vy / d
    end = (root[0] + ux * reach, root[1] + uy * reach)
    along = (l1 * l1 - l2 * l2 + reach * reach) / (2 * reach)
    h = math.sqrt(max(0, l1 * l1 - along * along))
    return (root[0] + ux * along + bend * h * uy, root[1] + uy * along - bend * h * ux), end


def mix(a, b, t):
    if isinstance(a, tuple):
        return tuple(mix(x, y, t) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        return a + (b - a) * t
    return a


def limb(root, spec, l1, l2, mirror=1):
    kind = spec[0]
    if kind == "a":
        mid = polar(root, l1, spec[1] * mirror)
        return [root, mid, polar(mid, l2, spec[2] * mirror)]
    if kind == "s":  # offset from the joint
        target = (root[0] + spec[1] * mirror, root[1] + spec[2])
    else:  # "p": fixed point on the canvas
        target = (spec[1], spec[2])
    mid, end = bend_to(root, target, l1, l2, spec[3] * mirror)
    return [root, mid, end]


def side(hx, hy, lean, arm, leg, arm2=None, leg2=None, nod=0):
    return dict(view="S", hx=hx, hy=hy, lean=lean, arm=arm, leg=leg, arm2=arm2 or arm, leg2=leg2 or leg, nod=nod)


def front(hx, hy, arm, leg, arm2=None, leg2=None, lean=0, nod=0, turn=0, short=1):
    return dict(view="F", hx=hx, hy=hy, lean=lean, arm=arm, leg=leg, arm2=arm2 or arm, leg2=leg2 or leg, nod=nod, turn=turn, short=short)


def solve(p):
    """Pose -> joint positions."""
    a = math.radians(p["lean"])
    up, fwd = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
    hip = (p["hx"], p["hy"])
    at = lambda along, across: (hip[0] + up[0] * along + fwd[0] * across, hip[1] + up[1] * along + fwd[1] * across)
    n = a + math.radians(p["nod"])
    size = TORSO * p.get("short", 1)
    reach = 17 * max(0.35, p.get("short", 1))
    neck = at(size, 0)
    head = (neck[0] + reach * math.sin(n), neck[1] - reach * math.cos(n))
    j = dict(hip=hip, neck=neck, head=head, at=at, size=size)
    if p["view"] == "S":
        j["arm"] = limb(neck, p["arm"], UPPER, FORE)
        j["arm2"] = limb((neck[0] + 3, neck[1] - 1), p["arm2"], UPPER, FORE)
        j["leg"] = limb(hip, p["leg"], THIGH, SHIN)
        j["leg2"] = limb((hip[0] + 3, hip[1] - 1), p["leg2"], THIGH, SHIN)
    else:
        w = 14 * math.cos(math.radians(p.get("turn", 0)))
        j["arm"] = limb(at(size - 2, w), p["arm"], UPPER, FORE)
        j["arm2"] = limb(at(size - 2, -w), p["arm2"], UPPER, FORE, -1)
        j["leg"] = limb(at(0, 7), p["leg"], THIGH, SHIN)
        j["leg2"] = limb(at(0, -7), p["leg2"], THIGH, SHIN, -1)
    return j


def foot(leg, view, s=1):
    knee, ankle = leg[1], leg[2]
    if view == "F":
        return [ankle, (ankle[0] + 5 * s, ankle[1] + 3)]
    dx, dy = ankle[0] - knee[0], ankle[1] - knee[1]
    d = math.hypot(dx, dy) or 1
    if ankle[1] > 170:
        return [ankle, (ankle[0] + 11, 178)]
    return [ankle, (ankle[0] + 11 * dy / d, ankle[1] - 11 * dx / d)]


def same_kind(a, b):
    """When a limb is planted in one pose and free in the next, blend its angles instead."""
    a, b = dict(a), dict(b)
    for part in ("arm", "arm2", "leg", "leg2"):
        if a[part][0] == b[part][0]:
            continue
        sides = []
        for pose in (a, b):
            mirror = -1 if pose["view"] == "F" and part.endswith("2") else 1
            root, mid, end = solve(pose)[part]
            sides.append([math.degrees(math.atan2((q[0] - o[0]) * mirror, q[1] - o[1])) for o, q in ((root, mid), (mid, end))])
        second = [y + 360 * round((x - y) / 360) for x, y in zip(*sides)]
        a[part], b[part] = ("a", *sides[0]), ("a", *second)
    return a, b


def frames(keys, cycle):
    seq = list(keys) + ([keys[0]] if cycle else [])
    out = []
    steps = 6 if len(keys) < 4 else 4
    for a, b in zip(seq, seq[1:]):
        a, b = same_kind(a, b)
        for i in range(steps):
            t = i / steps
            t = t if cycle and len(keys) > 3 else (1 - math.cos(math.pi * t)) / 2
            out.append({k: mix(a[k], b[k], t) for k in a})
    out.append(seq[-1])
    if cycle:
        return out
    return out + [out[-1]] + out[-2::-1] + [out[0]]


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def pts(points):
    return " ".join(f"{num(x)},{num(y)}" for x, y in points)


class Svg:
    def __init__(self, dur, still):
        self.items, self.dur, self.still = [], dur, still

    def line(self, series, color, width):
        vals = [pts(p) for p in series]
        head = f'<polyline points="{vals[0]}" stroke="{color}" stroke-width="{width}"'
        if self.still or len(set(vals)) == 1:
            self.items.append(head + "/>")
        else:
            self.items.append(f'{head}><animate attributeName="points" dur="{self.dur}s" repeatCount="indefinite" values="{";".join(vals)}"/></polyline>')

    def disc(self, series, r, fill, stroke="none", sw=0):
        xs, ys = [num(p[0]) for p in series], [num(p[1]) for p in series]
        body = f'<circle cx="{xs[0]}" cy="{ys[0]}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
        anim = ""
        if not self.still:
            for name, v in (("cx", xs), ("cy", ys)):
                if len(set(v)) > 1:
                    anim += f'<animate attributeName="{name}" dur="{self.dur}s" repeatCount="indefinite" values="{";".join(v)}"/>'
        self.items.append(f"{body}>{anim}</circle>" if anim else body + "/>")


MUSCLE_SIDE = {"chest": (24, 40, 5), "abs": (4, 24, 5), "back": (14, 40, -5), "lowback": (0, 20, -5)}


RIGS = {"ez": "barbell", "smith": "barbell", "plate": "barbell", "rope": "cable"}


def hand(s, arms, equip, pattern, color):
    """A dumbbell or kettlebell in one hand, seen from the side."""
    spots = [a[2] for a in arms]
    if equip == "kettlebell":
        s.disc([(x, y + (-9 if pattern.get("bottoms_up") else 9)) for x, y in spots], 7, color)
    elif pattern.get("neutral"):  # palms facing each other: the handle points along the view
        ends = []
        for _, elbow, h in arms:
            d = math.hypot(h[0] - elbow[0], h[1] - elbow[1]) or 1
            ends.append((h, -(h[1] - elbow[1]) / d, (h[0] - elbow[0]) / d))
        s.line([[(h[0] - ux * 9, h[1] - uy * 9), (h[0] + ux * 9, h[1] + uy * 9)] for h, ux, uy in ends], color, 3)
        for k in (-9, 9):
            s.line([[(h[0] + ux * k + uy * 4, h[1] + uy * k - ux * 4), (h[0] + ux * k - uy * 4, h[1] + uy * k + ux * 4)] for h, ux, uy in ends], color, 6)
    else:
        s.disc(spots, 7, color)


def draw(pattern, equip, still=None):
    kind, equip = equip, RIGS.get(equip, equip)
    single = pattern.get("single")
    keys = pattern["keys"]
    hold = pattern.get("hold", {}).get(equip)
    if hold:
        keys = [{**k, "arm": hold, "arm2": hold} for k in keys]
    seq = [keys[still]] if still is not None else frames(keys, pattern.get("cycle"))
    J = [solve(p) for p in seq]
    s = Svg(pattern.get("dur", 3), still is not None)
    view, hl = keys[0]["view"], pattern["muscle"]
    col = lambda part, base=NEAR: LIME if hl == part else base

    if not pattern.get("top"):
        s.items.append(f'<path d="M12 183H188" stroke="{FRAME}" stroke-width="3"/>')
    for f in pattern.get("scene", []):
        s.items.append(f'<path d="{f}" stroke="{FRAME}" stroke-width="7"/>')
    if equip in ("cable", "band", "machine") and pattern.get("anchor"):
        ax, ay = pattern["anchor"]
        twin = pattern.get("twin") if view == "F" else None  # 1 = pulley on the same side, -1 = cables cross over
        if twin:
            ends = [("arm", 100 + 80 * twin)] + ([] if single else [("arm2", 100 - 80 * twin)])
            for arm, x in ends:
                if equip == "cable":
                    s.items.append(f'<path d="M{x} 183V14" stroke="{FRAME}" stroke-width="5"/><circle cx="{x}" cy="{ay}" r="4" fill="{GEAR}"/>')
                if equip != "machine":
                    s.line([[(x, ay), j[arm][2]] for j in J], GEAR, 2)
        elif pattern.get("leg_cable"):  # cuff on the working ankle
            if equip == "cable":
                s.items.append(f'<path d="M{ax} 183V14" stroke="{FRAME}" stroke-width="5"/><circle cx="{ax}" cy="{ay}" r="4" fill="{GEAR}"/>')
            s.line([[(ax, ay), j["leg"][2]] for j in J], GEAR, 2)
        elif equip == "cable":
            s.items.append(f'<path d="M{ax} 183V{min(ay, 20)}" stroke="{FRAME}" stroke-width="5"/>')
            s.items.append(f'<circle cx="{ax}" cy="{ay}" r="4" fill="{GEAR}"/>')
        if equip != "machine" and not twin and not pattern.get("leg_cable"):
            s.line([[(ax, ay), j["arm"][2]] for j in J], GEAR, 2 if equip == "cable" else 3)
            if view == "F" and not single:
                s.line([[(ax, ay), j["arm2"][2]] for j in J], GEAR, 2 if equip == "cable" else 3)

    far = NEAR if view == "F" else FAR
    for leg, sgn in (("leg2", -1),) + ((("leg", 1),) if view == "F" else ()):
        thigh = LIME if hl in ("quads", "hams", "inner") and view == "F" else far
        s.line([j[leg][:2] for j in J], thigh, 10)
        s.line([j[leg][1:] for j in J], LIME if hl == "calves" and view == "F" else far, 8)
        s.line([foot(j[leg], view, sgn) for j in J], far, 6)
    if kind == "smith":
        rx = sum((j["at"](*pattern["load"]) if isinstance(pattern.get("load"), tuple) else j["arm"][2])[0] for j in J) / len(J)
        for x in (rx,) if view == "S" else (44, 156):
            s.items.append(f'<path d="M{num(x)} 183V14" stroke="{FRAME}" stroke-width="4"/>')
    if view == "S":
        s.line([j["arm2"] for j in J], FAR, 7)
        if equip in ("dumbbell", "kettlebell") and not single and not isinstance(pattern.get("load"), tuple) and not pattern.get("shared") and not pattern.get("foot_load"):
            hand(s, [j["arm2"] for j in J], equip, pattern, GEAR_FAR)
        s.line([[j["hip"], j["neck"]] for j in J], NEAR, 18)
        if hl in MUSCLE_SIDE:
            a, b, off = MUSCLE_SIDE[hl]
            s.line([[j["at"](a, off), j["at"](b, off)] for j in J], LIME, 7)
        s.line([j["leg"][:2] for j in J], LIME if hl in ("quads", "hams") else NEAR, 11)
        s.line([j["leg"][1:] for j in J], col("calves"), 9)
        s.line([foot(j["leg"], view) for j in J], NEAR, 6)
        if hl == "glutes":
            s.disc([j["at"](0, -5) for j in J], 9, LIME)
    else:
        s.line([[j["at"](2, 6), j["at"](j["size"] - 4, 9), j["at"](j["size"] - 4, -9), j["at"](2, -6), j["at"](2, 6)] for j in J], NEAR, 13)
        s.line([[j["at"](j["size"] * 0.2, 0), j["at"](j["size"] * 0.8, 0)] for j in J], NEAR, 14)
        if hl in ("chest", "back"):
            s.line([[j["at"](j["size"] * 0.7, 9), j["at"](j["size"] * 0.7, -9)] for j in J], LIME, 10)
        elif hl == "abs":
            s.line([[j["at"](j["size"] * 0.1, 0), j["at"](j["size"] * 0.5, 0)] for j in J], LIME, 11)
        elif hl == "glutes":
            s.line([[j["at"](0, 7), j["at"](0, -7)] for j in J], LIME, 11)
        elif hl == "neck":
            s.line([[j["neck"], j["head"]] for j in J], LIME, 9)

    s.disc([j["head"] for j in J], 10, NEAR)

    def gear_over():
        load = pattern.get("load", "hand")
        spot = lambda j, a: j["leg"][2] if pattern.get("foot_load") else j["at"](*load) if isinstance(load, tuple) else j[a][2]
        near, other = [spot(j, "arm") for j in J], [spot(j, "arm2") for j in J]
        if pattern.get("heavy") and equip != "dumbbell":
            s.disc([(x + 6, y + 4) for x, y in near], 15, "#3b3b52", GEAR, 3)
        elif pattern.get("wheel"):
            s.disc(near, 9, "#3b3b52", GEAR, 4)
        elif pattern.get("landmine"):  # bar fixed to the floor at one end
            mids = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(near, other)]
            s.line([[(100, 178), m] for m in mids], GEAR, 4)
            s.disc(mids, 9, "none", GEAR, 5)
        elif kind == "plate" and view == "F":
            s.disc([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(near, near if single else other)], 12, "none", GEAR, 6)
        elif equip == "barbell" and view == "F" and single:
            s.line([[(x - 34, y), (x + 34, y)] for x, y in near], GEAR, 3)
            for k in (-34, 34):
                s.line([[(x + k, y - 11), (x + k, y + 11)] for x, y in near], GEAR, 6)
        elif equip == "barbell":
            if view == "S":
                s.disc(near, 10 if kind == "ez" else 14, "none", GEAR, 5)
                s.disc(near, 3, GEAR)
            else:
                ends = []
                for a, b in zip(near, other):
                    d = math.hypot(a[0] - b[0], a[1] - b[1]) or 1
                    ux, uy = (a[0] - b[0]) / d, (a[1] - b[1]) / d
                    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    ends.append((c, ux, uy, max(d / 2 + 14, 50)))
                s.line([[(c[0] - ux * L, c[1] - uy * L), (c[0] + ux * L, c[1] + uy * L)] for c, ux, uy, L in ends], GEAR, 3)
                for k in (-1, 1):
                    s.line([[(c[0] + k * ux * L - uy * 11, c[1] + k * uy * L + ux * 11), (c[0] + k * ux * L + uy * 11, c[1] + k * uy * L - ux * 11)] for c, ux, uy, L in ends], GEAR, 6)
        elif equip == "dumbbell":
            if view == "S":
                if isinstance(load, tuple) or pattern.get("foot_load"):
                    s.disc(near, 7, GEAR)
                else:
                    hand(s, [j["arm"] for j in J], equip, pattern, GEAR)
            for spots in ([] if view == "S" else [near] if single or pattern.get("shared") else [near, other]):
                if pattern.get("neutral"):
                    s.disc(spots, 6, GEAR)
                else:
                    s.line([[(x - 8, y), (x + 8, y)] for x, y in spots], GEAR, 3)
                    for k in (-8, 8):
                        s.line([[(x + k, y - 4), (x + k, y + 4)] for x, y in spots], GEAR, 5)
        elif equip == "kettlebell":
            for spots in [near] if view == "S" or single or pattern.get("shared") else [near, other]:
                s.disc([(x, y + (-9 if pattern.get("bottoms_up") else 9)) for x, y in spots], 7, GEAR)
        elif equip == "ball":
            s.disc([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(near, near if single else other)], 9, GEAR)
        elif equip in ("cable", "band") and pattern.get("anchor"):
            if pattern.get("leg_cable"):
                s.disc([j["leg"][2] for j in J], 5, GEAR)
                return
            for spots in [near] if view == "S" or single else [near, other]:
                s.disc(spots, 4, GEAR)
                if kind == "rope":
                    s.line([[(x - 4, y + 9), (x, y), (x + 4, y + 9)] for x, y in spots], GEAR, 3)
        elif equip == "band" and pattern.get("loop"):  # loop around the knees (1) or ankles (2)
            s.line([[j["leg"][pattern["loop"]], j["leg2"][pattern["loop"]]] for j in J], GEAR, 4)
        elif equip == "band":
            s.line([[a, b] for a, b in zip(near, other)] if view == "F" else [[a, (j["leg"][2][0], min(178, j["leg"][2][1]))] for a, j in zip(near, J)], GEAR, 3)
        elif equip == "machine" and not pattern.get("pad"):
            for spots in [near] if view == "S" or single else [near, other]:
                s.disc(spots, 5, GEAR)
    if view == "F":
        gear_over()
    for arm in ("arm",) + (("arm2",) if view == "F" else ()):
        s.line([j[arm][:2] for j in J], LIME if hl in ("biceps", "triceps") else NEAR, 8)
        s.line([j[arm][1:] for j in J], col("forearms"), 7)
        if hl == "shoulders":
            s.disc([j[arm][0] for j in J], 7, LIME)
    if view == "S":
        gear_over()
    if pattern.get("string"):  # weight on a cord, wound up and down
        wind = [(1 + math.cos(2 * math.pi * i / max(1, len(J) - 1))) / 2 for i in range(len(J))]
        ends = [(j["arm"][2][0], j["arm"][2][1] + 14 + 50 * w) for j, w in zip(J, wind)]
        s.line([[j["arm"][2], e] for j, e in zip(J, ends)], GEAR, 2)
        s.disc([j["arm"][2] for j in J], 4, GEAR)
        s.disc(ends, 9, GEAR)
    if pattern.get("hammer"):
        tips = []
        for j in J:
            _, e, h = j["arm"]
            d = math.hypot(h[0] - e[0], h[1] - e[1]) or 1
            tips.append((h, (h[0] - e[0]) / d, (h[1] - e[1]) / d))
        s.line([[h, (h[0] + ux * 30, h[1] + uy * 30)] for h, ux, uy in tips], GEAR, 3)
        s.line([[(h[0] + ux * 30 - uy * 8, h[1] + uy * 30 + ux * 8), (h[0] + ux * 30 + uy * 8, h[1] + uy * 30 - ux * 8)] for h, ux, uy in tips], GEAR, 9)
    if pattern.get("foot_ball"):
        s.disc([(j["leg"][2][0], min(162, j["leg"][2][1] + 20)) for j in J], 18, "#23233a", GEAR_FAR, 3)
    if pattern.get("skip_rope"):  # one turn of the rope per jump
        turns = []
        for i, j in enumerate(J):
            (ax, ay), (bx, by) = j["arm"][2], j["arm2"][2]
            swing = math.cos(2 * math.pi * i / max(1, len(J) - 1)) if len(J) > 1 else -1
            top = 22 if swing > 0 else 181
            y = (ay + by) / 2 + abs(swing) * (top - (ay + by) / 2)
            wide = 6 * (1 - abs(swing))
            turns.append([(ax, ay), (ax + 8 + wide, (ay + y) / 2), (ax - 14, y), (bx + 14, y), (bx - 8 - wide, (by + y) / 2), (bx, by)])
        s.line(turns, GEAR, 2)
    if pattern.get("pad"):  # moving machine pad on the shin or foot
        s.disc([j["leg"][2] for j in J], 6, GEAR)
    if pattern.get("sled") is not None:
        s.line([[(j["leg"][2][0] + 9, j["leg"][2][1] - 20), (j["leg"][2][0] + 9, j["leg"][2][1] + 16)] for j in J], GEAR, 6)
    for x, y, radius in pattern.get("balls", []):
        s.items.insert(1, f'<circle cx="{x}" cy="{y}" r="{radius}" fill="#23233a" stroke="{GEAR_FAR}" stroke-width="3"/>')
    return "".join(s.items)


ANGLES = {"incline": "M170 34L186 18M170 34H162", "decline": "M164 20L184 32M184 32V36", "flat": "M162 28H188M167 28V36M183 28V36", "ball": ""}


def extras(pattern):
    """Bench angle symbol and a short caption for details a side view cannot show."""
    out = ""
    angle = pattern.get("angle")
    if angle == "ball":
        out += f'<circle cx="175" cy="26" r="10" fill="#23233a" stroke="{GEAR}" stroke-width="3"/>'
    elif angle:
        out += f'<path d="{ANGLES[angle]}" stroke="{GEAR}" stroke-width="5"/>'
    note = " | ".join(t for t in (pattern.get("caption"), "seen from above" if pattern.get("top") else "") if t)
    if note:
        out += f'<text x="100" y="195" text-anchor="middle" font-family="sans-serif" font-size="{num(min(9.5, 390 / len(note)))}" font-weight="700" stroke="none" fill="#d4d4d8">{note}</text>'
    return out


def to_svg(pattern, equip):
    """Animated file, with a still version for people who turn motion off."""
    css = "<style>.b{display:none}@media(prefers-reduced-motion:reduce){.a{display:none}.b{display:inline}}</style>"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 200 200">'
        f'{css}<rect width="200" height="200" fill="{BG}"/>'
        '<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
        f'<g class="a">{draw(pattern, equip)}</g><g class="b">{draw(pattern, equip, still=1)}</g>{extras(pattern)}</g></svg>\n'
    )
