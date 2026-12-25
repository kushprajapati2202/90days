"""Turns an exercise name into its own movement: body position, sides, grip, gear and path."""
import re

from anim_engine import front as F, side as S
from anim_patterns import A, BAR_TOP, BENCH, FLEG, FSEAT, FSIT, HANG, INCL, O, P, PATTERNS, SEAT, SEATBACK, STAND, pat

has = lambda n, rx: re.search(rx, n) is not None


# ---------------------------------------------------------------- name -> details
def gear_of(n, equipment):
    e = equipment.lower()
    if has(n, r"(bench press|squats?|deadlift).*with bands") or has(n, r"axle|yoke|rickshaw"):
        return "barbell"
    if has(n, r"ski erg"):
        return "cable"
    if has(n, r"farmer"):
        return "dumbbell"
    if has(n, r"^swing 360"):
        return "kettlebell"
    for text in (n, e):
        for rx, g in ((r"dumbbell|\bdb\b", "dumbbell"), (r"kettlebell", "kettlebell"), (r"\bez\b|e-z", "ez"), (r"smith", "smith"), (r"cable.*\brope\b|\brope\b.*(cable|pulldown|crunch|pushdown|attachment)|pushdown - rope|with rope\b", "rope"),
                      (r"cable|pulley", "cable"), (r"barbell|olympic|trap bar", "barbell"), (r"medicine ball|slam", "ball"), (r"\bplate\b", "plate"), (r"lever|machine|sled", "machine"), (r"(?<!\bit )\bbands?\b", "band")):
            if re.search(rx, text):
                if g == "band" and text is n and has(n, r"with bands|reverse band"):
                    continue  # a barbell lift with bands added
                return g
    return "none"


CAPTIONS = [
    (r"reverse band", "bands pull from above"), (r"finger curl", "roll the weight to your fingertips"), (r"twist row", "turn your body as you pull"), (r"snatch (deadlift|pull|shrug)", "extra wide grip"), (r"straddle (maltese|planche)", "legs apart"),
    (r"below (the )?knees", "start below the knees"), (r"extended range", "extended range"), (r"open palm", "open palm"), (r"gripless|calf-machine", "pads on the shoulders"), (r"peroneals stretch", "turn the foot in"), (r"posterior tibialis", "turn the foot out"),
    (r"strap", "with a strap"), (r"with band$", "with a band"), (r"with (arm )?support|support head", "with support"), (r"rotation reverse fly", "rotate the arms"),
    (r"with chains|chain press", "with chains"), (r"with bands\b", "with bands"), (r"pronation", "turn the palms down"), (r"supination", "turn the palms up"), (r"(behind|back of) (the )?head", "behind the head"), (r"behind.{0,6}neck|\brear pull", "behind the neck"), (r"behind (the )?back|back wrist|smith back shrug", "behind the back"),
    (r"zottman", "palms up, then down"), (r"reverse.?grip|underhand|supinated|^reverse plate|^reverse (barbell|cable|plate) (preacher )?curl|(barbell|cable|dumbbell|preacher|curl).* reverse (?=.*(curl|press|row\b))|curl reverse|^reverse triceps|reverse (wrist|decline)|chin.?ups?\b|\bchin$|\bchins\b", "reverse grip"),
    (r"palms?.?down|pronat(ed|e\b)|overhand", "palms down"), (r"palms?.?up", "palms up"), (r"(?<!sledge)(?<!sledge )hammer|neutral|palms?.?in\b|palms facing|parallel (grip|close)|twin handle", "palms facing"), (r"palm rotational|twisting (bench|overhead|chest|press|seated row|curl)|twist(ed)? fl|fly.* twist|arnold", "rotate the palms"), (r"mixed grip", "mixed grip"),
    (r"close|narrow|diamond", "close"), (r"\bwide|pro lat", "wide"), (r"v-bar", "V-bar"), (r"rope|towel", None), (r"arm blaster", "arm blaster"), (r"low bar", "low bar"), (r"high bar", "high bar"), (r"deficit", "from a raised plate"), (r"\bpins?\b|rack pull", "from the rack pins"),
    (r"board press", "with a board"), (r"weighted", "added weight"), (r"assisted", "with assistance"), (r"isometric", "hold still and squeeze"), (r"speed", "fast up"), (r"negative", "slow on the way down"), (r"trap bar", "trap bar"), (r"axle", "thick axle bar"),
    (r"inner", "hands turned out"), (r"drag curl", "drag the bar up the body"), (r"bottoms.?up (clean|press)|bottoms-up clean", "bell upside down"), (r"tennis ball.*knees", "squeeze a ball between the knees"), (r"tennis ball.*ankles", "squeeze a ball between the ankles"), (r"side.?lying|on your side|\(side\)|lying side|side lying", "lying on the side"), (r"reverse calf|toe raise", "lift the toes"),
    (r"multiple response", "several quick reps"), (r"single response", "one powerful rep"), (r"3 point", "from a three-point stance"), (r"waiter", "hold one end of the dumbbell flat"), (r"stirrup", "single handles"), (r"alternat|see-?saw", "alternate sides"), (r"\b(one|single|1).?(arm|hand)", "one arm"), (r"\b(one|single).?leg", "one leg"),
]


def captions(n, gear):
    found = []
    for rx, text in CAPTIONS:
        if has(n, rx) and text and text not in found:
            found.append(text)
    if "reverse grip" in found and "palms down" in found:
        found.remove("palms down")
    if gear == "ez":
        found.insert(0, "EZ bar")
    if gear == "smith":
        found.insert(0, "Smith machine")
    if gear == "machine":
        found.insert(0, "machine")
    if gear == "rope":
        found.insert(0, "rope")
    if has(n, r"towel"):
        found.append("with a towel")
    return " | ".join(found[:3])


def sides(n):
    if has(n, r"alternat|see-?saw|hand over hand"):
        return "alt"
    if has(n, r"\b(one|single|1)[- ]?(arm|hand|handed)|single dumbbell|unilateral|one hand|archer|contralateral"):
        return "one"
    return "two"


# ---------------------------------------------------------------- body positions (side view)
BALL_MID, BALL_SEAT = (66, 158, 24), (82, 163, 18)
FAR_UP = A(62, 30)


class Pos:
    def __init__(self, hx, hy, lean, leg, scene="", leg2=None, rest=A(0, 6), balls=()):
        self.hx, self.hy, self.lean, self.leg, self.leg2, self.scene, self.rest, self.balls = hx, hy, lean, leg, leg2, scene, rest, balls

    def key(self, arm, arm2=None, **kw):
        return S(self.hx, self.hy, self.lean, arm, self.leg, arm2, self.leg2, **kw)


STANDING = Pos(92, 115, 0, STAND)
SEATED = Pos(82, 140, 0, P(110, 176), SEAT)
SEATED_BACK = Pos(82, 140, -6, P(110, 176), SEATBACK, rest=A(20, 60))
SEATED_BALL = Pos(82, 138, 0, P(110, 176), rest=A(10, 40), balls=[BALL_SEAT])
KNEELING = Pos(88, 146, 0, A(0, -88))
LYING = Pos(108, 122, -90, P(138, 174), BENCH, rest=A(78, 96))
FLOOR = Pos(104, 170, -90, P(138, 176), rest=A(84, 90))
ON_BALL = Pos(108, 132, -88, P(138, 176), rest=A(78, 96), balls=[BALL_MID])
INCLINE = Pos(108, 138, -48, P(134, 174), INCL, rest=A(30, 60))
INCLINE_BALL = Pos(104, 146, -48, P(134, 176), rest=A(30, 60), balls=[(74, 156, 26)])
DECLINE = Pos(118, 116, -112, P(150, 146), "M50 148L130 122M62 146V180M122 126V180M150 154V180", rest=A(70, 80))
PRONE_INCLINE = Pos(80, 134, 44, P(66, 176, 0.3), "M84 154L132 104M104 136V180", rest=A(0, 0))
PRONE_FLAT = Pos(88, 122, 90, A(-90, -90), "M34 135H146M50 135V180M130 135V180", rest=A(0, 0))
BENT = Pos(72, 120, 62, STAND, rest=A(8, -6))
BENT_SEATED = Pos(76, 142, 62, P(104, 176), SEAT, rest=A(4, -6))
SUPPORTED = Pos(70, 118, 74, P(62, 176), "M80 150H148M92 150V180M138 150V180", leg2=P(88, 146), rest=P(120, 142, -1))
SPLIT = Pos(94, 142, 4, P(118, 176), leg2=P(62, 172))


def with_leg_up(p):
    return Pos(p.hx, p.hy, p.lean, p.leg, p.scene, FAR_UP, p.rest, p.balls)


def position(n, default=STANDING):
    ball = has(n, r"exercise ball|stability ball|\bon ball|bosu|physioball")
    if has(n, r"prone.*incline|incline.*prone|spider|chest.?supported"):
        p = PRONE_INCLINE
    elif has(n, r"\bprone\b"):
        p = PRONE_FLAT
    elif has(n, r"decline"):
        p = DECLINE
    elif has(n, r"incline"):
        p = INCLINE_BALL if ball else INCLINE
    elif has(n, r"seated.*bent.?over|bent.?over.*seated"):
        p = BENT_SEATED
    elif has(n, r"bent.?over"):
        p = BENT
    elif has(n, r"on floor|floor"):
        p = FLOOR
    elif has(n, r"kneeling|on knees"):
        p = Pos(88, 146, 0, A(0, -88), balls=[(136, 160, 20)]) if ball else KNEELING
    elif has(n, r"\blying|supine"):
        p = ON_BALL if ball else LYING
    elif has(n, r"seated|sitting|on bench|\bbench\b"):
        p = SEATED_BALL if ball else SEATED
    elif has(n, r"standing"):
        p = STANDING
    elif ball:
        p = ON_BALL if default in (LYING, FLOOR) else SEATED_BALL
    else:
        p = default
    return with_leg_up(p) if has(n, r"leg raised|stork|one leg|single leg") and p.lean > -80 else p


def build(p, moves, muscle, n, rest=None, **kw):
    """Apply an arm path to a body position for two arms, one arm or alternating arms."""
    side_mode, rest = kw.pop("sides", None) or sides(n), rest or p.rest
    if side_mode == "one":
        keys = [p.key(m, rest) for m in moves]
        kw["single"] = True
    elif side_mode == "alt":
        a, b = moves[0], moves[-1]
        keys = [p.key(a, a), p.key(b, a), p.key(a, a), p.key(a, b)]
        kw.update(cycle=True, dur=4.5)
    else:
        keys = [p.key(m) for m in moves]
    return pat(muscle, keys, [p.scene] if p.scene else [], balls=list(p.balls), **kw)


# ---------------------------------------------------------------- body positions (front view)
def fpos(n, default="stand"):
    seated = has(n, r"seated|sitting|\bbench\b|on exercise ball|stability ball|lever|(?<!smith )machine")
    kneel = has(n, r"kneeling")
    mode = "kneel" if kneel else "seat" if seated and not has(n, r"standing") else default
    if mode == "seat":
        ball = has(n, r"exercise ball|stability ball")
        return dict(hx=100, hy=142, leg=FSIT, scene=[] if ball else [FSEAT], balls=[(100, 163, 18)] if ball else [])
    if mode == "kneel":
        return dict(hx=100, hy=146, leg=A(8, 184), scene=[], balls=[])
    return dict(hx=100, hy=116, leg=FLEG, scene=[], balls=[])


def fbuild(b, moves, muscle, n, rest=A(8, 6), **kw):
    mode = kw.pop("sides", None) or sides(n)
    pose = {k: kw.pop(k) for k in ("lean", "short", "nod") if k in kw}
    key = lambda a, a2=None: F(b["hx"], b["hy"], a, b["leg"], a2, **pose)
    if mode == "one":
        keys = [key(m, rest) for m in moves]
        kw["single"] = True
    elif mode == "alt":
        a, z = moves[0], moves[-1]
        keys = [key(a, a), key(z, a), key(a, a), key(a, z)]
        kw.update(cycle=True, dur=4.5)
    else:
        keys = [key(m) for m in moves]
    return pat(muscle, keys, b["scene"], balls=b["balls"], **kw)


def width(n):
    return -8 if has(n, r"close|narrow|v-bar") else -3 if has(n, r"neutral|parallel") else 14 if has(n, r"\bwide") else 0


def bench_symbol(n):
    if has(n, r"incline"):
        return "incline"
    if has(n, r"decline"):
        return "decline"
    if has(n, r"exercise ball|stability ball"):
        return "ball"
    return "flat" if has(n, r"lying|bench") else None


# ---------------------------------------------------------------- families
def press_flat(n, g):
    p = position(n, FLOOR if has(n, "floor") else LYING)
    p = LYING if p in (STANDING, SEATED) else p
    low = O(9, -14, -1) if p is FLOOR else O(4, -10, 1) if has(n, r"guillotine|neck press") else O(16, -9, -1) if has(n, r"close|jm") else O(12, -9, -1)
    high = O(4, -45, -1)
    if has(n, r"\bpins?\b|board"):
        low = O(9, -22, -1)
    return build(p, [high, low], "chest", n, anchor=(30, 178) if g == "band" else (172, 150), neutral=has(n, r"hammer|neutral|palms?.?(in|facing)"))


def press_incline(n, g):
    p = INCLINE_BALL if has(n, "ball") else INCLINE
    return build(p, [O(6, -45, -1), O(16, -4, -1)], "chest", n, anchor=(24, 170), neutral=has(n, r"hammer|neutral|palms?.?in"))


def press_decline(n, g):
    return build(DECLINE, [O(2, -45, -1), O(14, -8, -1)], "chest", n, anchor=(176, 170), neutral=has(n, r"hammer|neutral"))


def press_forward(n, g):
    seat = has(n, r"seated|lever|machine|leverage") and not has(n, r"standing")
    p = SEATED_BACK if seat else SPLIT if False else Pos(92, 116, 6, P(108, 176), leg2=P(66, 174), rest=O(12, 8, -1))
    return build(p, [O(14, 6, -1), O(45, 4, -1)], "chest", n, anchor=(28, 90))


def press_up(n, g):
    b = fpos(n)
    if has(n, r"dumbbell w-press"):
        return fbuild(b, [O(30, 0, 1), O(20, -40, 1)], "shoulders", n)
    w = width(n)
    start, end = O(14 + w, -4, 1), O(3 + w, -45, 1)
    if has(n, r"(?<!see-)saw|side press|to the side|w-press"):
        end = O(12, -44, 1)
    if g == "barbell" and sides(n) == "one":
        start, end = O(8, -6, 1), O(2, -45, 1)
    if has(n, r"behind"):
        start = O(20, -10, 1)
    if has(n, r"arnold"):
        return fbuild(b, [O(-6, 4, 1), O(26, -8, -1), O(3, -45, -1)], "shoulders", n)
    if has(n, r"bradford|rocky"):
        return fbuild(b, [O(18, 2, 1), O(12, -26, 1), O(22, -10, 1)], "shoulders", n)
    if has(n, r"push press|push.?press"):
        dip = lambda a: F(100, 124, a, P(108, 176, 1), None, P(92, 176, 1))
        if sides(n) == "two":
            return pat("shoulders", [F(100, 116, start, FLEG), dip(start), F(100, 116, end, FLEG)], dur=3)
        if sides(n) == "one":
            low = {**dip(start), "arm2": A(8, 6)}
            return pat("shoulders", [F(100, 116, start, FLEG, A(8, 6)), low, F(100, 116, end, FLEG, A(8, 6))], dur=3, single=True)
    return fbuild(b, [start, end], "shoulders", n, neutral=has(n, r"palms?.?in|parallel|hammer|neutral"), anchor=(100, 178))


def lateral(n, g):
    if has(n, r"incline|lying"):  # lying on one side, seen from the side
        p = Pos(108, 138, -48, P(134, 174), INCL, rest=A(20, 50)) if has(n, "incline") else Pos(104, 164, -90, A(80, 60), "", rest=A(-80, -80))
        return build(p, [A(48, 44), A(176, 180)] if has(n, "incline") else [A(84, 88), A(176, 180)], "shoulders", n, sides="one" if has(n, r"one|lying|single") else "two")
    top = A(88, 84)
    if has(n, r"bent arm"):
        return fbuild(fpos(n), [A(10, -30), A(88, 40)], "shoulders", n)
    if has(n, r"power partials"):
        top = A(48, 46)
    if has(n, r"scaption|full can"):
        top = A(74, 80)
    if has(n, "landmine"):
        return pat("shoulders", [F(100, 116, O(6, 46, -1), FLEG, O(-20, 46, -1)), F(100, 116, O(34, 4, -1), FLEG, O(-62 + 24, 6, -1))], landmine=True)
    return fbuild(fpos(n), [A(8, 6), top], "shoulders", n, anchor=(100, 176), twin=-1 if g == "cable" else None)


def front_raise(n, g):
    p = position(n)
    if has(n, r"pullover"):
        return build(LYING, [A(92, 92), A(180, 184), A(262, 272)], "shoulders", n)
    top = A(176, 180) if has(n, r"over ?head|above head") else A(90, 92)
    start = A(0, 2) if p.lean < -20 else A(6, 6)
    if has(n, r"car driver"):
        return pat("shoulders", [F(100, 116, O(-4, 6, 1), FLEG, O(-4, 6, 1), lean=0), F(100, 116, O(-20, -2, -1), FLEG, O(8, 14, 1))])
    if has(n, r"lateral.*front|side laterals to front|front lateral"):
        return fbuild(fpos(n), [A(8, 6), A(88, 86), O(-9, 6, -1)], "shoulders", n)
    return build(p, [start, top], "shoulders", n, anchor=(40, 172))


def rear_delt(n, g):
    muscle = "shoulders"
    if has(n, r"y-raise"):
        return fbuild(dict(hx=100, hy=116, leg=FLEG, scene=[], balls=[]), [A(6, 4), A(150, 152)], muscle, n, short=0.4, angle=bench_symbol(n))
    if has(n, r"lever|machine|cross.?over|supine|back flyes|band reverse|sled reverse"):
        b = fpos(n, "seat" if has(n, r"lever|machine") else "stand")
        return fbuild(b, [O(-10, 8, 1), A(90, 94)], muscle, n, anchor=(100, 60) if g == "cable" else None, twin=-1, top=has(n, "supine"), angle="flat" if has(n, "supine") else None)
    if has(n, r"row(s|_|\b)"):
        if has(n, r"cable|band"):
            p = position(n)
            return build(p, [A(88, 90), O(-4, -10, 1)], muscle, n, anchor=(172, 74))
        return build(BENT if not has(n, "lying") else PRONE_FLAT, [A(0, 0), O(-6, -4, -1)], muscle, n)
    base = dict(hx=100, hy=142 if has(n, "seated") else 118, leg=FSIT if has(n, "seated") else FLEG, scene=[FSEAT] if has(n, "seated") else [], balls=[])
    return fbuild(base, [A(4, 0), A(84, 88)], muscle, n, short=0.4, anchor=(100, 176), twin=-1, angle=bench_symbol(n))


def fly(n, g):
    if has(n, r"decline|incline|lying|flat bench|bench fly|dumbbell|floor|hyght|exercise ball"):
        scene = [] if has(n, "ball|floor") else ["M84 58H116V132H84Z"]
        b = dict(hx=100, hy=118, leg=A(14, 0), scene=scene, balls=[(100, 92, 34)] if has(n, "ball") else [])
        return fbuild(b, [A(92, 100), O(-9, 12, 1)], "chest", n, rest=A(12, 20), anchor=(100, 100), twin=1, top=True, angle=None if "floor" in n else bench_symbol(n) or "flat")
    if has(n, r"around the world|around world"):
        return pat("chest", [F(100, 116, A(a, a), FLEG) for a in (8, 60, 120, 172, 120, 60)], cycle=True, dur=4)
    if has(n, r"svend|squeeze"):
        if "svend" in n:
            return pat("chest", [S(92, 115, 0, O(12, 8, -1), STAND), S(92, 115, 0, A(88, 90), STAND)], shared=True)
        return pat("chest", [F(100, 116, O(-13, 8, 1), FLEG), F(100, 116, O(-13, 12, 1), FLEG)], dur=2)
    if has(n, "bodyweight"):
        return pat("chest", [S(92, 146, 68, P(138, 172, 1), P(34, 174, 0.05)), S(94, 161, 84, P(156, 172, 0.2), P(34, 174, 0.05))], dur=3.4)
    low = has(n, r"\blow\b|upper")
    start, end = (A(30, 34), O(-10, -2, 1)) if low else (A(118, 104), O(-9, 26, 1)) if not has(n, "middle") else (A(90, 92), O(-9, 10, 1))
    b = fpos(n, "seat" if has(n, r"lever|butterfly") else "stand")
    if has(n, r"butterfly|lever"):
        start, end = (A(90, 178), O(-6, -6, 1)) if has(n, "butterfly") else (A(94, 108), O(-10, 10, 1))
    return fbuild(b, [start, end], "chest", n, anchor=(100, 172 if low else 74 if "middle" in n else 22), twin=1)


def curl(n, g):
    m, neutral = "biceps", has(n, r"hammer|neutral")
    if has(n, r"cross.?body"):
        b = fpos(n)
        return fbuild(b, [A(6, 4), O(-24, 6, 1)], m, n, neutral=True, sides="one" if sides(n) != "alt" else "alt")
    if has(n, r"high cable|overhead (cable |biceps )?curl|high curl|cable seated overhead"):
        return fbuild(fpos(n), [A(94, 98), A(94, 224)], m, n, anchor=(100, 14))
    if has(n, r"lunge"):
        up, down = S(96, 117, 0, HANG, P(118, 176), None, P(72, 172)), S(94, 142, 4, A(6, 142), P(118, 176), None, P(62, 172))
        return pat(m, [up, down], neutral=neutral)
    if has(n, r"curl squat|biceps curl squat"):
        return pat(m, [S(92, 115, 0, A(6, 142), STAND), S(72, 146, 30, A(20, 20), STAND)])
    if has(n, r"squatting"):
        return build(Pos(72, 148, 26, STAND), [A(34, 40), A(34, 156)], m, n, anchor=(160, 174))
    if has(n, r"step up"):
        return pat(m, [S(78, 116, 8, HANG, P(116, 150), None, P(74, 176)), S(112, 92, 2, A(6, 142), P(114, 150), None, A(80, 10))], "M98 158H150V180H98Z")
    if has(n, r"v sit"):
        return build(Pos(88, 158, -30, A(120, 120), balls=[(90, 178, 14)]), [A(0, 6), A(4, 140)], m, n)
    if has(n, r"pulldown bicep"):
        return build(SEATED, [A(110, 112), A(110, 236)], m, n, anchor=(156, 24))
    if has(n, r"curl.*press\b|curl to shoulder press"):
        p = position(n)
        return build(p, [A(4, 8), A(8, 146), O(3, -45, 1)], m, n, dur=4, neutral=neutral)
    if has(n, r"concentration"):
        if has(n, r"extension"):
            return build(Pos(78, 142, 40, P(106, 176), SEAT, rest=A(20, 0)), [A(14, 130), A(14, 16)], "triceps", n, sides="one", anchor=(150, 170))
        p = Pos(76, 120, 62, STAND, rest=P(96, 144, -1)) if has(n, "standing") else Pos(78, 142, 36, P(106, 176), "" if has(n, "ball") else SEAT, rest=P(100, 136, -1), balls=[BALL_SEAT] if has(n, "ball") else [])
        return build(p, [A(10, 6), A(10, 128)], m, n, sides="two" if has(n, r"barbell|ez bar") else "one", anchor=(150, 174))
    if has(n, r"spider") or (has(n, "preacher|peacher|scott") and has(n, "lying")):
        return build(PRONE_INCLINE, [A(4, 2), A(4, 134)], m, n)
    if has(n, r"preacher|peacher|scott"):
        p = Pos(74, 116, 14, P(74, 176), "M96 78L124 112M116 104V180") if has(n, "standing") else Pos(74, 142, 12, P(102, 176), "M60 154H92M76 154V180M96 104L122 136M118 134V180")
        if has(n, "exercise ball"):
            p = Pos(70, 146, 26, A(0, -88), balls=[(108, 158, 22)])
        return build(p, [A(52, 56), A(52, 158)], m, n, rest=A(48, 40), anchor=(160, 172), neutral=neutral)
    if has(n, r"^lever") and not has(n, "standing"):
        return curl("preacher " + n, g)
    if has(n, "side lying"):
        return pat(m, [S(98, 166, -90, P(118, 152, 1), A(96, 80), None, A(110, 60)), S(98, 166, -84, O(34, -8, 1), A(96, 80), None, A(160, 60))])
    if has(n, r"over incline bench"):
        return build(Pos(80, 115, 10, P(80, 176), "M104 150L124 84M114 118V180", rest=A(-10, 20)), [A(46, 50), A(46, 160)], m, n)
    if has(n, r"drag"):
        return build(STANDING, [A(2, 8), A(-46, 118)], m, n, anchor=(150, 174))
    p = position(n)
    if p in (LYING, FLOOR, ON_BALL) or has(n, r"high bench"):
        p = PRONE_FLAT if has(n, "high bench") else p
        moves = [A(4, 2), A(4, 134)] if p is PRONE_FLAT else [A(70, 60), A(76, 206)]
        return build(p, moves, m, n, anchor=(174, 110) if "high pulley" not in n else (150, 20), neutral=neutral)
    low = A(0, 4) if abs(p.lean) > 20 else A(2, 8)
    if has(n, r"lying against"):
        p = INCLINE
    return build(p, [low, A(low[1] + 4, 142 if p.lean > -20 else 152)], m, n, anchor=(150, 174), neutral=neutral)


def wrist(n, g):
    m = "forearms"
    if has(n, r"behind (the )?back|back wrist"):
        return build(STANDING, [A(-10, -8), A(-10, 14)], m, n, dur=2, anchor=(40, 176))
    if has(n, r"roller"):
        return pat(m, [S(92, 115, 0, A(88, 86), STAND), S(92, 115, 0, A(88, 98), STAND)], dur=4, string=True)
    if has(n, r"pronation|supination|rotat"):
        return build(FLOOR if "floor" in n else position(n, SEATED), [A(20, 96), A(26, 104)] if not has(n, "lying") else [A(84, 170), A(84, 192)], m, n, dur=2, sides="one", neutral=True)
    if has(n, r"squeeze|pinch|gripper"):
        return build(STANDING if "gripper" not in n else SEATED, [A(4, 6), A(4, 9)], m, n, dur=2)
    if has(n, r"over (a )?bench|over bench"):
        p = Pos(64, 146, 24, A(0, -88), "M88 146H150M100 146V180M140 146V180", rest=P(104, 142, -1))
        return build(p, [P(116, 140, -1), P(114, 130, -1)], m, n, dur=2, neutral=has(n, "neutral"))
    p = Pos(78, 142, 26, P(108, 176), SEAT.replace("108", "94"), rest=P(108, 140, -1))
    return build(p, [P(116, 132, -1), P(114, 121, -1)], m, n, dur=2, neutral=has(n, "neutral"), anchor=(160, 174))


def triceps(n, g):
    m = "triceps"
    if has(n, r"push.?down|pressdown"):
        if has(n, "incline"):
            return build(INCLINE, [A(36, 150), A(36, 40)], m, n, anchor=(120, 14))
        if has(n, "straight arm"):
            return build(Pos(88, 116, 16, STAND), [A(128, 132), A(10, 14)], "back", n, anchor=(158, 26))
        return build(Pos(86, 115, 8, P(86, 176)), [A(6, 112), A(4, 6)], m, n, anchor=(128, 22))
    if has(n, r"kick.?back|bent.?over.*extension|rear drive"):
        p = BENT_SEATED if has(n, "seated") else BENT
        if has(n, "ball"):
            p = Pos(76, 144, 66, A(-40, -70), balls=[(102, 158, 22)], rest=A(4, 0))
        if has(n, "stork"):
            p = Pos(78, 118, 70, P(84, 176), leg2=A(-92, -92), rest=A(4, 0))
        return build(p, [A(-70, 6), A(-74, -78)], m, n, anchor=(160, 130))
    if has(n, r"body tricep|bodyweight kneeling triceps"):
        return pat(m, [S(76, 136, 40, P(128, 140, -1), A(-10, -80)), S(82, 148, 66, P(128, 140, -1), A(-10, -88))], "M116 146H156M136 146V180")
    if has(n, r"\btate|across face|elbow press"):
        return fbuild(dict(hx=100, hy=118, leg=A(14, 0), scene=["M84 58H116V132H84Z"], balls=[]), [O(3, -44, 1), O(-8, 4, 1)], m, n, angle="flat", top=True)
    if has(n, r"\blying|skull|jm press|decline|incline|supine|floor|bench to skull|dumbbell triceps extension \(on bench|reverse triceps bench"):
        p = position(n, LYING)
        p = LYING if p in (STANDING, SEATED) else ON_BALL if has(n, "exercise ball") else p
        if has(n, r"jm press|reverse triceps bench|press to chin|lying triceps press"):
            return build(p, [O(4, -45, -1), O(10, -16, -1)], m, n)
        if p is INCLINE:
            return build(p, [A(172, 180), A(176, 292)], m, n, anchor=(26, 150))
        return build(p, [A(186, 180), A(192, 288)], m, n, anchor=(16, 80))
    if has(n, r"cable alternate|side triceps|cable one arm tricep extension|chain handle"):
        return build(STANDING, [A(6, 112), A(4, 6)], m, n, anchor=(150, 22) if g != "band" else (150, 40), sides=sides(n) if sides(n) != "two" else "one")
    if has(n, r"lunge"):
        return build(SPLIT, [A(172, 312), A(174, 180)], m, n)
    p = position(n, SEATED if has(n, r"machine|lever|french press on") else STANDING)
    if has(n, r"high pulley|rope overhead|overhead extension with rope|speed band"):
        lean = Pos(86, 118, 34, P(104, 176), leg2=P(62, 174), rest=A(20, 60)) if p is STANDING else p
        return build(lean, [A(140, 268), A(132, 136)], m, n, anchor=(24, 44))
    return build(p, [A(172, 312), A(174, 180)], m, n, anchor=(34, 170), shared=g == "dumbbell" and sides(n) == "two", neutral=False, rest=A(4, 20))


def row(n, g):
    m = "back"
    if has(n, r"renegade"):
        k = lambda a, b: S(92, 146, 68, a, P(34, 174, 0.05), b)
        d, u = P(138, 176, 1), O(-10, 10, -1)
        return pat(m, [k(d, d), k(u, d), k(d, d), k(d, u)], cycle=True, dur=4.5)
    if has(n, r"rowing"):
        return pat(m, [S(110, 154, 22, A(82, 84), P(132, 164)), S(74, 154, 6, A(78, 80), P(132, 164)), S(68, 154, -18, O(14, 24, -1), P(132, 164))], "M40 170H146M138 150V176", anchor=(156, 128), dur=2.6)
    if has(n, r"squat row|squatting row"):
        return pat(m, [S(70, 148, 24, A(84, 88), P(92, 176)), S(92, 116, 0, O(14, 20, -1), P(92, 176))], anchor=(168, 104))
    if has(n, r"bench mid rows"):
        return build(Pos(72, 104, 62, P(92, 160)), [A(2, 2), O(-8, 14, -1)], m, n) | {"scene": ["M68 168H118M78 168V180M108 168V180"]}
    if has(n, r"inverted|suspended row|mid row|bodyweight.*row|towel row|bodyweight standing"):
        if has(n, "inverted|mid row"):
            leg = P(134, 176) if has(n, "bent knees") else P(150, 146, 0.1) if has(n, "on bench") else P(150, 174, 0.1)
            sc = ["M56 92V180M46 180H66"] + (["M136 152H172M154 152V180"] if has(n, "on bench") else [])
            return pat(m, [S(94, 148, -74, P(56, 92, -1), leg), S(94, 134, -66, P(56, 92, -1), leg)], sc)
        one = sides(n) == "one"
        rest = A(0, 6) if one else None
        return pat(m, [S(88, 128, -34, P(114, 78, -1), P(124, 176, 0.1), rest), S(100, 120, -12, P(116, 80, -1), P(124, 176, 0.1), rest)], "M116 78L150 40M150 24V180", single=one)
    if has(n, r"rear.?delt"):
        return rear_delt(n, g)
    if has(n, r"incline|lying|bench pull|cambered|chest.supported"):
        p = PRONE_INCLINE if has(n, r"incline|t-bar|supported") else PRONE_FLAT
        return build(p, [A(0, 0), O(-14, 12, -1)], m, n, anchor=(150, 170), rest=A(6, -4))
    if has(n, r"t.?bar|long bar|shotgun|landmine"):
        p = Pos(72, 122, 50, STAND, rest=A(10, -10))
        return build(p, [A(10, 14), O(6, 22, -1)], m, n, anchor=(150, 110), sides="one" if "shotgun" in n else None)
    if has(n, r"(one|single).?arm") and not has(n, r"cable|seated|pulley|lever|band|barbell|smith"):
        return build(SUPPORTED, [A(0, 0), O(-14, 12, -1)], m, n)
    if has(n, r"row to neck"):
        return build(Pos(72, 150, 4, P(128, 160), "M50 162H94M72 162V180M136 146V180"), [A(82, 86), O(8, 0, -1)], m, n, anchor=(156, 150))
    if has(n, r"row to neck|upper row|high row|high pulley|lateral high"):
        kneel, seat = has(n, "kneeling"), has(n, r"seated|lever|leverage|neck")
        p = Pos(70, 146, 0, A(0, -88)) if kneel else Pos(72, 140, 4, P(104, 176), SEAT.replace("108", "94")) if seat else Pos(80, 116, 0, P(80, 176))
        return build(p, [A(112, 114), O(12, 14, -1)], m, n, anchor=(164, 26))
    if has(n, r"standing|low row|twist row|cable squat") and has(n, r"cable|band"):
        return build(Pos(80, 118, 6, P(92, 176)), [A(76, 80), O(10, 26, -1)], m, n, anchor=(168, 118))
    if has(n, r"seated|elevated|low pulley|iso row|unilateral|vertical row|upright cable|kayak|palm rotational row|resistance band") and not has(n, "bent"):
        lever = has(n, r"lever|iso row|vertical|unilateral")
        if lever:
            return build(Pos(82, 140, 8, P(106, 176), SEAT + "M112 86V128"), [A(78, 84), O(4, 22, -1)], m, n, anchor=(168, 112), rest=A(60, 80))
        floor = has(n, "floor")
        p = Pos(72, 168 if floor else 150, 4, P(128, 172 if floor else 160), "" if floor else "M50 162H94M72 162V180M136 146V180", rest=A(60, 80))
        return build(p, [A(80, 86), O(12, 24, -1)], m, n, anchor=(156, 128), neutral=False)
    if has(n, r"cable") and sides(n) == "one":
        return build(BENT, [A(24, 26), O(-8, 14, -1)], m, n, anchor=(156, 170))
    deep = has(n, "pendlay")
    p = Pos(70, 124, 78, STAND, rest=A(8, -6)) if deep else BENT
    if has(n, r"sled row"):
        p = Pos(74, 130, 24, P(96, 176))
        return build(p, [A(78, 82), O(6, 24, -1)], m, n)
    return build(p, [A(2, 2), O(-8, 14, -1)], m, n, anchor=(156, 160), neutral=has(n, r"palms in"))


def pulldown(n, g):
    m = "back"
    if has(n, r"straight.?arm"):
        return build(Pos(88, 116, 16, STAND), [A(128, 132), A(10, 14)], m, n, anchor=(158, 26))
    b, w = fpos(n, "stand" if has(n, "standing") else "seat"), width(n)
    end = O(18 + w, -14 if has(n, "behind|rear") else -4, 1)
    if has(n, "full range"):
        end = O(20, 14, 1)
    return fbuild(b, [O(12 + w, -44, 1), end], m, n, anchor=(100, 14))


def pullup(n, g):
    m = "back"
    if has(n, r"muscle.?up"):
        return pat(m, [S(92, 163, 0, P(100, 72, 1), A(80, -80)), S(84, 126, -14, P(100, 72, -1), A(40, -60)), S(92, 98, 24, P(100, 72, -1), A(0, -20)), S(94, 74, 0, P(100, 72, -1), A(0, -6))], "M100 72h.1", dur=4)
    if has(n, r"front lever"):
        up = has(n, "reps")
        return pat(m, [S(104, 74, -90, P(62, 28, 1), A(90, 90)), S(104, 54 if up else 72, -90, P(62, 28, -1 if up else 1), A(90, 90))], "M40 24H84", dur=3 if up else 5)
    if has(n, r"back lever|skin the cat"):
        ks = [S(98, 74, 90, P(142, 28, 1), A(-90, -90)), S(98, 72, 90, P(142, 28, 1), A(-90, -90))]
        if "skin" in n:
            ks = [S(98, 114, 0, P(98, 27, 1), A(0, 0)), S(92, 70, -120, P(98, 27, 1), A(150, 140)), S(84, 84, -200, P(98, 27, 1), A(250, 262))]
        return pat(m, ks, BAR_TOP, dur=5)
    if has(n, r"rope climb|london bridge"):
        return pat(m, [S(92, 128, 4, P(108, 50, 1), P(108, 150), P(108, 66, 1), P(108, 154)), S(94, 108, 4, P(108, 66, 1), P(108, 150), P(108, 46, 1), P(108, 154))], "M108 10V180", dur=2.4)
    if has(n, r"l-pull"):
        return pat(m, [S(98, 114, 0, P(98, 27, 1), A(90, 90)), S(92, 84, -6, P(98, 27, -1), A(90, 90))], BAR_TOP)
    if has(n, r"bench pull-?ups"):
        return PATTERNS["inverted_row"]
    if has(n, r"gironda|sternum"):
        return pat(m, [S(98, 114, 0, P(98, 27, 1), A(0, -30)), S(98, 84, -48, P(98, 27, -1), A(30, -10))], BAR_TOP)
    if has(n, r"gorilla"):
        return pat(m, [S(98, 114, 0, P(98, 27, 1), A(60, -20)), S(94, 84, -20, P(98, 27, -1), A(130, 20))], BAR_TOP)
    if has(n, r"scapular"):
        return pat(m, [F(100, 116, P(122, 27, 1), A(8, -4), P(78, 27, 1)), F(100, 109, P(122, 27, 1), A(8, -4), P(78, 27, 1))], BAR_TOP, dur=2)
    w = 14 if has(n, r"close|narrow|v-bar|neutral|biceps|parallel") else 44 if has(n, r"wide") else 20 if has(n, "shoulder grip") else 28
    leg = A(6, -4)
    if has(n, "kneeling") or has(n, r"^assisted (pull|parallel)|lever assisted"):
        leg = A(4, -60)
    legs = lambda y: P(110, 176, 1) if has(n, "assisted standing") else leg
    if has(n, r"one arm|one hand"):
        return pat(m, [F(100, 114, P(108, 27, 1), leg, A(10, 8)), F(100, 82, P(108, 27, 1), leg, A(10, 8))], BAR_TOP, single=True)
    if has(n, r"side.to.side|archer"):
        return pat(m, [F(100, 112, P(142, 27, 1), leg, P(58, 27, 1)), F(120, 84, P(142, 27, 1), leg, P(58, 27, 1)), F(100, 112, P(142, 27, 1), leg, P(58, 27, 1)), F(80, 84, P(142, 27, 1), leg, P(58, 27, 1))], BAR_TOP, cycle=True, dur=5)
    low, high = 114, 82
    if has(n, r"rocky|rear pull|wide grip rear"):
        high = 86
    if has(n, "band"):
        return pat(m, [F(100, low, P(100 + w, 27, 1), leg, P(100 - w, 27, 1)), F(100, high, P(100 + w, 27, 1), leg, P(100 - w, 27, 1))], BAR_TOP, anchor=(100, 27), leg_cable=1)
    keys = [F(100, low, P(100 + w, 27, 1), leg, P(100 - w, 27, 1)), F(100, high, P(100 + w, 27, 1), leg, P(100 - w, 27, 1))]
    if has(n, "rocky"):
        keys.append(F(100, 92, P(100 + w, 27, 1), leg, P(100 - w, 27, 1), nod=0))
    return pat(m, keys, BAR_TOP)


def pullover(n, g):
    p = position(n, LYING)
    p = ON_BALL if has(n, "exercise ball") else LYING if p in (STANDING, SEATED) else p
    if has(n, "lever"):
        return build(SEATED_BACK, [A(160, 190), A(30, 40)], "back", n)
    if has(n, r"front raise"):
        return front_raise(n, g)
    bent = has(n, r"bent.arms?")
    back = A(240, 290) if bent else A(262, 272)
    top = A(168, 206) if bent else A(178, 182)
    moves = [top, back]
    if has(n, "to press"):
        moves = [A(262, 276), O(12, -9, -1), O(4, -45, -1)]
    return build(p, moves, "back", n, anchor=(18, 60), shared=sides(n) == "two" and g == "dumbbell")


def shrug(n, g):
    if has(n, r"incline"):
        p = PRONE_INCLINE
        return pat("back", [p.key(A(0, 0)), S(78, 136, 44, A(0, 0), p.leg)], p.scene)
    if has(n, r"decline"):
        return pat("back", [DECLINE.key(O(2, -45, -1)), S(118, 111, -112, O(2, -45, -1), DECLINE.leg)], DECLINE.scene)
    arm = A(-8, -6) if has(n, "behind") else A(2, 4)
    if has(n, r"middle back"):
        return build(BENT, [A(0, 0), A(-6, -2)], "back", n)
    lift = lambda y: S(92, y, 0, arm, P(92, y + 61))
    # Only the shoulders move: the hands and torso top rise together.
    return pat("back", [S(92, 115, 0, arm, STAND), S(92, 109, 0, arm, P(92, 176, 0.2))], anchor=(150, 176) if g == "cable" else (92, 178), dur=2)


def upright(n, g):
    return fbuild(fpos(n), [O(-6, 44, 1), O(-5 if not has(n, "wide") else 8, 6, -1)], "shoulders", n, anchor=(100, 176), elbows_up=True)


def dips(n, g):
    m = "chest" if has(n, r"chest") else "triceps"
    if has(n, r"three bench|between benches"):
        return pat(m, [S(84, 130, 0, P(70, 130, -1), P(146, 134, 0.1)), S(86, 156, 0, P(70, 130, -1), P(146, 134, 0.1))], "M36 136H74M50 136V180M134 144H176M156 144V180")
    if has(n, r"floor"):
        return pat(m, [S(92, 150, -20, P(62, 176, -1), P(136, 176)), S(92, 166, -16, P(62, 176, -1), P(136, 176))])
    if has(n, r"bench"):
        leg = P(118, 176) if has(n, "knees bent") else P(138, 176)
        return pat(m, [S(84, 130, 0, P(70, 130, -1), leg), S(86, 156, 0, P(70, 130, -1), leg)], "M36 136H74M50 136V180")
    if has(n, r"exercise ball"):
        return pat(m, [S(92, 128, 0, P(78, 134, -1), P(142, 176)), S(94, 150, 0, P(78, 134, -1), P(142, 176))], balls=[(72, 158, 22)])
    if has(n, r"machine|seated|lever"):
        return build(SEATED_BACK, [O(8, 18, -1), A(8, 10)], m, n)
    leg = A(8, -88) if has(n, "kneeling") else A(30, -60)
    if has(n, r"ring"):
        sc = "M96 14V118"
    elif has(n, r"straight bar|korean"):
        sc = "M96 118h.1M96 118V180"
    else:
        sc = "M70 122H126M98 122V180"
    if has(n, r"scapula"):
        return pat("back", [S(94, 116, 4, P(96, 118, -1), leg), S(94, 122, 4, P(96, 118, 0.1), leg)], sc, dur=2)
    if has(n, r"korean|reverse"):
        return pat(m, [S(104, 116, -4, P(96, 118, -1), leg), S(110, 136, -10, P(96, 118, -1), leg)], sc)
    lean = 34 if has(n, "chest") else 12
    if has(n, r"elbow"):
        return pat(m, [S(94, 118, 6, P(98, 118, -1), leg), S(86, 140, 16, A(20, 90), leg)], sc)
    if has(n, r"impossible"):
        return pat(m, [S(92, 122, 24, A(-6, 84), leg), S(94, 116, 8, P(96, 118, -1), leg)], sc)
    arm2 = A(-30, -10) if has(n, "one arm") else None
    return pat(m, [S(94, 116, lean / 3, P(96, 118, -1), leg, arm2), S(88 - lean / 6, 136, lean, P(96, 118, -1), leg, arm2)], sc)


def pushup(n, g):
    m = "triceps" if has(n, r"close|diamond|narrow|triceps") else "chest"
    TOE = P(34, 174, 0.05)
    up = lambda **k: S(92, 146, 68, P(138, 176, 1), TOE, **k)
    dn = lambda **k: S(90, 160, 84, P(138, 176, 1), P(32, 174, 0.05), **k)
    if has(n, r"wall"):
        return pat(m, [S(92, 120, 14, P(146, 92, 1), P(78, 176, 0.05)), S(106, 118, 26, P(146, 92, 1), P(78, 176, 0.05))], "M154 30V180")
    if has(n, r"handstand"):
        return PATTERNS["handstand_push_up"] if "push" in n else pat("shoulders", [S(100, 88, 180, P(100, 176, 1), A(180, 180)), S(101, 88, 179, P(100, 176, 1), A(180, 180))], dur=5)
    if has(n, r"planche") and not has(n, r"push"):
        leg = {"frog": A(60, -40), "straddle": A(-86, -90), "lean": P(26, 174, 0.05)}.get(next((k for k in ("frog", "straddle", "lean") if k in n), ""), A(-90, -90))
        hx, hy, ln = (88, 150, 72) if "lean" in n else (84, 128, 84)
        return pat("shoulders", [S(hx, hy, ln, P(116, 176, 1), leg), S(hx + 2, hy - 1, ln, P(116, 176, 1), leg)], dur=5)
    if has(n, r"planche"):
        return pat("shoulders", [S(84, 126, 86, P(118, 176, 1), A(-90, -90)), S(80, 150, 90, P(118, 176, 1), A(-90, -90))])
    if has(n, r"kneeling|on knees"):
        return pat(m, [S(88, 146, 62, P(136, 176, 1), A(-46, -100)), S(88, 160, 84, P(136, 176, 1), A(-66, -110))])
    if has(n, r"scapula"):
        return PATTERNS["scap_push"] if "incline" not in n else pat("back", [S(88, 140, 56, P(140, 146, 1), P(36, 174, 0.05)), S(88, 137, 54, P(140, 146, 1), P(36, 174, 0.05))], "M124 154H168M146 154V180", dur=2.6)
    if has(n, r"incline|bosu|medicine|on stability ball|\(on stability|off of a dumbbell|off dumbbell|on box") and not has(n, r"feet"):
        ball = has(n, r"stability ball")
        low = has(n, r"bosu|medicine|dumbbell")
        y = 166 if low else 146
        sc = [] if ball or low else [f"M124 {y + 8}H168M146 {y + 8}V180"]
        balls = [(140, 160, 20)] if ball else [(138, 176, 12)] if low else []
        y = 138 if ball else y
        keys = [S(88, 140 if y < 150 else 144, 56 if y < 150 else 64, P(140, y, 1), P(36, 174, 0.05)), S(90, 150 if y < 150 else 157, 68 if y < 150 else 78, P(140, y, 1), P(34, 174, 0.05))]
        if has(n, "depth"):
            keys = [S(92, 146, 68, P(138, 176, 1), TOE), dn(), S(88, 138, 56, P(140, 146, 1), P(36, 174, 0.05))]
        return pat(m, keys, sc, balls=balls)
    if has(n, r"narrow push-up on exercise ball|push-up on exercise ball"):
        return pat(m, [S(88, 140, 56, P(138, 138, 1), P(36, 174, 0.05)), S(90, 150, 68, P(138, 138, 1), P(34, 174, 0.05))], balls=[(140, 160, 20)])
    if has(n, r"decline|elevated|feet on"):
        ball = has(n, "ball")
        return pat(m, [S(92, 136, 84, P(138, 176, 1), P(34, 138, 0.05)), S(90, 152, 98, P(138, 176, 1), P(32, 140, 0.05))], [] if ball else ["M20 148H52M36 148V180"], balls=[(32, 158, 18)] if ball else [])
    if has(n, r"pike-to-cobra|hindu"):
        return pat(m, [S(88, 120, 122, P(142, 176, 0.05), P(44, 174, 0.05)), S(88, 158, 86, P(138, 176, 1), P(32, 174, 0.05)), S(98, 164, 42, P(134, 176, 1), P(38, 174, 0.05))], dur=4)
    if has(n, r"pike"):
        return pat("shoulders", [S(92, 138, 86, P(138, 176, 1), P(34, 140, 0.05)), S(104, 112, 128, P(136, 176, 1), P(58, 136, 0.05))], balls=[(46, 158, 18)])
    if has(n, "drop"):  # from raised blocks down to the floor and back
        return pat(m, [S(90, 138, 62, P(134, 160, 1), TOE), S(90, 160, 84, P(142, 176, 1), P(32, 174, 0.05)), S(90, 138, 62, P(134, 160, 1), TOE)], "M122 168H146V180H122Z", cycle=True, dur=2.6)
    if has(n, r"clap|plyo"):
        hands = "M124 176H134" if "kettlebell" in n else ""
        return pat(m, [dn(), S(92, 138, 62, O(14, 30, 1), TOE), up()], hands, cycle=True, dur=2)
    if has(n, r"body-up"):
        return pat("triceps", [S(92, 156, 82, A(0, 88), P(32, 174, 0.05)), S(92, 146, 68, P(138, 176, 1), TOE)])
    if has(n, r"lower arms"):
        return pat(m, [up(), S(92, 156, 82, A(0, 88), P(32, 174, 0.05))])
    if has(n, r"tap|raise single arm"):
        k = lambda a, b: S(92, 146, 68, a, TOE, b)
        d, t = P(138, 176, 1), (O(12, 4, 1) if "tap" in n else A(96, 98))
        return pat(m, [k(d, d), dn(), k(d, d), k(t, d), k(d, d), k(d, t)], cycle=True, dur=5)
    if has(n, r"leg kick"):
        leg = P(108, 172, 1) if "inside" in n else P(150, 172, 0.1)
        return pat(m, [up(), S(90, 160, 84, P(138, 176, 1), leg, None, P(32, 174, 0.05))])
    if has(n, r"to side plank"):
        return pat("abs", [up(), dn(), up(), S(92, 146, 66, P(138, 176, 1), TOE, A(180, 180))], cycle=True, dur=5)
    if has(n, r"superman"):
        return pat(m, [dn(), S(92, 138, 86, A(96, 96), A(-88, -90))], dur=2.4)
    if has(n, r"suspended"):
        return pat(m, [S(88, 140, 56, P(138, 146, 1), P(36, 174, 0.05)), S(90, 150, 68, P(138, 146, 1), P(34, 174, 0.05))], "M138 146L156 14")
    if has(n, r"plus"):
        return pat(m, [dn(), up(), S(92, 143, 66, P(138, 176, 1), TOE)], dur=4)
    if has(n, r"archer|clock|side push"):
        return pat(m, [up(), S(94, 160, 84, P(136, 176, 1), P(34, 174, 0.05), P(176, 176, 0.1))], single=True)
    if has(n, r"(one|single).?arm"):
        return pat(m, [S(92, 146, 68, P(138, 176, 1), TOE, A(-70, -80)), S(90, 160, 84, P(138, 176, 1), P(32, 174, 0.05), A(-80, -90))], single=True)
    if has(n, r"scapula"):
        return PATTERNS["scap_push"]
    if has(n, r"elbow lift|reverse push"):
        return pat("back", [S(98, 170, -90, P(66, 177, 1), P(136, 176)), S(98, 158, -80, P(76, 177, -1), P(136, 176))])
    depth = S(90, 164, 86, P(138, 176, 1), P(32, 174, 0.05)) if "deep" in n else dn()
    return pat(m, [up(), depth])


def squat(n, g):
    m, load, scene, arm = "quads", None, "", None
    ub, dbk = (92, 115, 3), (72, 148, 34)
    kw = {}
    front_hold, back_hold = O(15, 6, -1), O(-1, 5, -1)
    arm = {"barbell": back_hold, "ez": back_hold, "smith": back_hold, "dumbbell": A(4, 4), "kettlebell": O(15, 12, -1), "band": O(6, 6, -1), "machine": back_hold, "plate": O(20, 14, -1)}.get(g, O(42, 6, -1))
    if has(n, r"front|clean.?grip|frankenstein"):
        arm = front_hold if "frankenstein" not in n else A(90, 90)
        load = (42, 9) if g in ("barbell", "smith") else None
    if has(n, r"overhead squat|overhead kettlebell squat"):
        arm, dbk = A(178, 180), (74, 148, 20)
    if has(n, "zercher"):
        arm = O(14, 30, -1)
    if has(n, "goblet|supported squat|plate"):
        arm = O(15, 12, -1)
        kw["shared"] = True
    if has(n, r"two kettlebells"):
        arm = O(12, 4, -1)
    if load:
        kw["load"] = load
    if has(n, r"jefferson"):
        arm = A(2, 2)
    if has(n, r"hack") and g not in ("barbell", "smith"):
        return leg_press("hack squat", g)
    if has(n, r"hack") and g == "barbell":
        arm = A(-8, -4)
    if has(n, r"kneeling squat|on knees"):
        return pat("glutes", [S(74, 160, 30, arm, A(60, -88)), S(86, 146, 2, arm, A(0, -88))], **kw)
    if has(n, r"sissy"):
        return pat(m, [S(92, 116, 0, O(30, 20, -1), STAND), S(98, 146, -40, O(30, 20, -1), P(92, 172))])
    if has(n, r"wide|sumo|plie|squat to overhead reach|curtsey"):
        reach = has(n, "reach")
        fa = O(16, 2, 1) if g in ("barbell", "smith") else O(-13, 40, 1) if g == "dumbbell" else O(-10, 8, 1)
        if "curtsey" in n:
            return pat("glutes", [F(100, 116, O(-8, 24, 1), FLEG), F(96, 138, O(-8, 24, 1), P(74, 172, 1), None, P(94, 176, 1))])
        foot = (P(128, 176, 1), P(72, 176, 1)) if not reach else (P(116, 176, 1), P(84, 176, 1))
        hi, lo = F(100, 120, fa, foot[0], None, foot[1]), F(100, 146, fa, foot[0], None, foot[1])
        if reach:
            top = O(3, -45, 1)
            hi = F(100, 116, top, foot[0], top, foot[1])
            return pat(m, [lo, hi] + ([F(100, 116, O(-40, -8, -1), foot[0], O(6, 40, 1), foot[1])] if "twist" in n else []), dur=4)
        return pat(m, [hi, lo], shared=True)
    if has(n, r"(one|single).?leg|pistol|push-off"):
        if has(n, r"high box"):
            return pat(m, [S(92, 115, 3, O(42, 6, -1), STAND, None, A(40, 30)), S(66, 138, 30, O(42, 6, -1), STAND, None, A(70, 60))], "M30 150H70V180H30Z")
        if has(n, r"push-off"):
            return PATTERNS["step_up"]
        if has(n, r"dumbbell|barbell|one leg squat$"):
            return pat(m, [S(92, 115, 3, arm, STAND, None, P(56, 146)), S(80, 142, 26, arm, STAND, None, P(46, 150))], "M26 154H60M42 154V180", **kw)
        return pat(m, [S(92, 115, 3, O(42, 6, -1) if g == "none" else arm, STAND, None, A(30, 24)), S(72, 154, 40, O(42, 6, -1) if g == "none" else arm, STAND, None, A(88, 92))], **kw)
    if g == "smith" and "hack" in n:  # feet in front, back against the bar path
        return pat(m, [S(84, 116, -6, arm, P(112, 176)), S(76, 146, 4, arm, P(112, 176))])
    if has(n, r"box squat|bench squat|to a bench|bench front squat|chair squat|potty"):
        scene, dbk = "M34 162H76M44 162V180M66 162V180", (66, 146, 26)
    if has(n, r"lying"):
        return PATTERNS["leg_press"]
    if has(n, r"half|quads$"):
        dbk = (82, 132, 18)
    if has(n, r"plate movers|sandbag|load"):
        arm = A(10, 14)
        dbk = (74, 142, 50)
    foot = STAND
    kw.setdefault("anchor", (92, 178) if g == "band" else None)
    if has(n, "bosu"):
        kw["balls"] = [(96, 184, 16)]
        ub, dbk, foot = (92, 105, 3), (72, 138, 34), P(92, 166)
    return pat(m, [S(*ub, arm, foot), S(*dbk, arm, foot)], scene, dur=2 if has(n, "speed") else 3, **kw)


def leg_press(n, g):
    base = PATTERNS["leg_press"]
    if has(n, r"hack"):
        if g == "barbell":
            return pat("quads", [S(92, 115, 0, A(-8, -4), STAND), S(74, 146, 24, A(-14, -8), STAND)])
        scene = "M40 170L96 60"
        return pat("quads", [S(88, 116, -24, O(8, -4, -1), P(112, 170)), S(74, 142, -24, O(8, -4, -1), P(112, 170))], scene)
    if has(n, r"calf press"):
        one = P(104, 176) if has(n, "one leg") else None
        if has(n, "lying"):
            return pat("calves", [S(82, 146, -80, P(80, 150), P(138, 130), None, one), S(82, 146, -80, P(80, 150), P(144, 128), None, one)], "M20 160H98M60 160V180", sled=1, dur=2)
        return pat("calves", [S(70, 146, -48, P(76, 150), P(119, 110), None, one), S(70, 146, -48, P(76, 150), P(125, 104), None, one)], base["scene"], sled=1, dur=2)
    if has(n, "squat calf"):
        return pat("quads", [S(70, 146, -48, P(76, 150), P(98, 118)), S(70, 146, -48, P(76, 150), P(120, 110)), S(70, 146, -48, P(76, 150), P(126, 104))], base["scene"], sled=1, dur=4)
    if has(n, r"horizontal|smith|lying"):
        if has(n, "smith"):
            return pat("quads", [S(96, 164, -90, A(80, 84), P(100, 104, 1)), S(96, 164, -90, A(80, 84), P(100, 132, 1))], load="hand", sled=None, foot_load=True)
        up, dn = P(130, 140), P(108, 140)
        hip = (72, 144, -60)
    else:
        up, dn, hip = P(122, 108), P(98, 118), (70, 146, -48)
    if has(n, r"one leg"):
        return pat("quads", [S(*hip, P(76, 150), up, None, P(100, 176)), S(*hip, P(76, 150), dn, None, P(100, 176))], base["scene"], sled=1)
    if has(n, r"alternat"):
        return pat("quads", [S(*hip, P(76, 150), up, None, up), S(*hip, P(76, 150), dn, None, up), S(*hip, P(76, 150), up, None, up), S(*hip, P(76, 150), up, None, dn)], base["scene"], cycle=True, dur=4.5)
    return pat("quads", [S(*hip, P(76, 150), up), S(*hip, P(76, 150), dn)], base["scene"], sled=1)


def lunge(n, g):
    if "groiner" in n:
        toe = P(34, 174, 0.05)
        return pat("inner", [S(92, 146, 68, P(138, 176, 1), toe), S(80, 148, 58, P(138, 176, 1), P(120, 176))], dur=1.6)
    m = "quads"
    arm = {"barbell": O(-1, 5, -1), "smith": O(-1, 5, -1), "dumbbell": A(2, 4), "kettlebell": A(2, 4), "band": O(6, 6, -1)}.get(g, O(-4, 26, -1))
    if sides(n) == "one" and g == "dumbbell":
        arm2 = O(-4, 26, -1)
    else:
        arm2 = None
    if has(n, r"cossack|\blateral|side split|\bside\b"):
        fa = O(16, 2, 1) if g == "barbell" else O(-10, 14, 1)
        return pat("inner", [F(100, 122, fa, P(136, 176, 0.2), None, P(64, 176, 0.2)), F(76, 144, fa, P(136, 176, 0.05), None, P(62, 176, 1), lean=4)])
    down = S(94, 142, 4, arm, P(118, 176), arm2, P(62, 172))
    stand = S(92, 115, 0, arm, STAND, arm2)
    if has(n, r"walking"):
        knee = S(98, 114, 0, arm, A(96, 0) if "high knees" in n else A(50, -40), arm2, P(92, 176))
        return pat(m, [stand, S(94, 142, 4, arm, P(118, 176), arm2, P(62, 172)), knee if "high knees" in n else stand, S(94, 142, 4, arm, P(62, 172), arm2, P(118, 176))], cycle=True, dur=5)
    if has(n, r"rear lunge|back lunge|reverse lunge"):
        sc = "M96 180H130V174H96Z" if "elevated" in n else ""
        return pat("glutes", [stand, S(88, 142, 6, arm, STAND if False else P(108, 174 if sc else 176), arm2, P(54, 172))], sc)
    if has(n, r"(one|single).?leg.*split|bulgarian|suspended split|split squat with dumbbells"):
        sc = "M54 150V14" if "suspended" in n else "M26 154H62M44 154V180"
        return pat(m, [S(94, 118, 2, arm, P(112, 176), arm2, P(58, 148)), S(88, 142, 12, arm, P(112, 176), arm2, P(52, 148))], sc, single=arm2 is not None)
    if has(n, r"split"):
        return pat(m, [S(96, 119, 0, arm, P(118, 176), arm2, P(72, 172)), down], single=arm2 is not None)
    if has(n, r"twist"):
        return pat(m, [S(92, 115, 0, A(88, 90), STAND), S(94, 142, 4, A(88, 90), P(118, 176), A(60, 40), P(62, 172))])
    return pat(m, [stand, down], single=arm2 is not None)


def stepup(n, g):
    base = PATTERNS["step_up"]
    arm = {"barbell": O(-1, 5, -1), "dumbbell": A(2, 4), "band": O(6, 6, -1)}.get(g, O(20, 20, -1))
    end2 = A(96, 0) if has(n, r"knee raise") else A(40, -10)
    if has(n, r"posterior"):
        return pat("quads", [S(92, 115, 0, HANG, STAND), S(88, 126, 6, A(170, 178), P(108, 176), None, P(56, 172))])
    if has(n, r"ski step"):
        return pat("quads", [F(84, 124, A(30, 60), P(96, 176, 1), None, P(66, 172, 1)), F(116, 124, A(30, 60), P(134, 172, 1), None, P(104, 176, 1))], dur=1.6)
    if has(n, r"split squat"):
        return pat("quads", [S(80, 118, 6, arm, P(112, 150), None, P(66, 176)), S(86, 134, 14, arm, P(112, 150), None, P(58, 174))], base["scene"])
    return pat("quads", [S(78, 116, 8, arm, P(116, 150), None, P(74, 176)), S(112, 92, 2, arm, P(114, 150), None, end2)], base["scene"])


def deadlift(n, g):
    m = "back"
    if has(n, r"sumo"):
        fa = O(-8, 44, 1)
        return pat("glutes", [F(100, 146, fa, P(134, 176, 1), None, P(66, 176, 1), short=0.8), F(100, 120, fa, P(130, 176, 0.3), None, P(70, 176, 0.3))], anchor=(100, 178))
    if has(n, r"one.?arm.*side|side deadlift"):
        return pat(m, [S(76, 144, 32, A(6, 4), STAND, A(10, 40)), S(92, 115, 0, HANG, STAND, A(0, 6))], single=True)
    if has(n, r"trap bar|car deadlift|rickshaw"):
        return pat("quads", [S(76, 144, 34, A(0, 0), STAND), S(92, 115, 0, A(0, 2), STAND)])
    if has(n, r"rack pull"):
        return pat(m, [S(78, 122, 40, P(106, 140, -1), STAND), S(92, 115, 0, HANG, STAND)], "M108 152H132M120 152V180")
    lift = -8 if "deficit" in n else 0
    sc = "M76 180H112V172H76Z" if lift else ""
    foot = P(92, 176 + lift)
    return pat(m, [S(74, 138, 54 if not lift else 60, P(106, 164, -1), foot), S(92, 115 + lift, 0, HANG, foot)], sc, anchor=(100, 178))


def rdl(n, g):
    m = "hams"
    arm = lambda a: A(a, a + 3)
    if has(n, r"(one|single).?leg"):
        support = P(136, 128, -1) if "stepbox" in n else None
        return pat(m, [S(92, 115, 0, arm(6), STAND, support), S(82, 118, 76, arm(-2), STAND, support, A(-94, -96))], "M126 136H156V180H126Z" if support else "")
    sc, dy = ("M76 180H112V172H76Z", -8) if "deficit" in n else ("", 0)
    foot = P(92, 176 + dy)
    if has(n, r"wide stance"):
        return pat(m, [F(100, 118, O(-8, 44, 1), P(130, 176, 0.05), None, P(70, 176, 0.05)), F(100, 122, O(-8, 44, 1), P(130, 176, 0.05), None, P(70, 176, 0.05), short=0.35)])
    leg_bend = P(92, 176 + dy, 0.15) if has(n, r"stiff|straight") else foot
    return pat(m, [S(92, 115 + dy, 0, arm(6), leg_bend), S(74 if leg_bend is foot else 82, 119 + dy, 74, arm(-2), leg_bend)], sc, anchor=(98, 178))


def good_morning(n, g):
    hold = O(-3, 4, -1)
    if has(n, r"seated"):
        return pat("lowback", [S(80, 140, 2, hold, P(110, 176)), S(80, 140, 58, hold, P(110, 176))], SEAT)
    stiff = P(92, 176, 0.15) if "stiff" in n else STAND
    sc = "M128 118V180" if has(n, "pins") else "M120 14V96" if "hanging" in n else ""
    if "bent knee" in n:
        return pat("hams", [S(88, 118, 4, hold, STAND), S(68, 128, 62, hold, STAND)])
    return pat("hams", [S(92, 115, 0, hold, stiff), S(74, 119, 68, hold, stiff)], sc, anchor=(92, 178))


def calves(n, g):
    m = "calves"
    arm = {"barbell": O(-1, 5, -1), "smith": O(-1, 5, -1), "dumbbell": A(2, 4), "cable": A(20, 24), "band": O(8, 8, -1), "machine": O(8, 4, -1)}.get(g, O(38, 14, -1))
    one = A(20, -60) if has(n, r"(one|single).?leg|single leg") else None
    if has(n, r"donkey"):
        return pat(m, [S(84, 114, 74, P(134, 124, -1), P(92, 175), None, one), S(84, 106, 74, P(134, 122, -1), P(92, 166), None, one)], "M124 130H160M142 130V180M90 180H112", dur=2)
    if has(n, r"seated"):
        hold = P(100, 138, -1), P(100, 131, -1)
        one = P(118, 176) if one else None
        return pat(m, [S(78, 142, 0, hold[0], P(106, 174), None, one), S(78, 142, 0, hold[1], P(106, 164), None, one)], SEAT.replace("108", "92"), dur=2)
    if has(n, r"reverse|toe raise"):
        return pat(m, [S(92, 115, 0, arm, P(92, 176)), S(90, 115, -3, arm, P(92, 173))], dur=2, toes=True)
    if has(n, r"hack|sled|rotary"):
        return pat(m, [S(88, 114, -10, O(8, -4, -1), P(100, 174, 0.1), None, one), S(86, 106, -10, O(8, -4, -1), P(98, 166, 0.1), None, one)], "M56 176L84 50", dur=2)
    if has(n, r"calf press|seated calf press"):
        return leg_press("sled calf press", "machine")
    if has(n, r"on the wall"):
        return pat(m, [S(96, 114, 0, A(4, 6), P(96, 175)), S(96, 105, 0, A(4, 6), P(96, 166))], "M44 20V180", balls=[(66, 92, 18)], dur=2)
    if has(n, r"balance board"):
        return pat(m, [S(92, 106, 0, A(40, 50), P(92, 167)), S(94, 106, 3, A(60, 70), P(92, 167))], "M70 178L114 172")
    if has(n, r"rocking"):
        return pat(m, [S(88, 114, -2, arm, P(92, 175)), S(96, 105, 2, arm, P(92, 166))], dur=2)
    step = "M90 180H112" if not has(n, "floor") else ""
    return pat(m, [S(92, 114, 0, arm, P(92, 175), None, one), S(92, 105, 0, arm, P(92, 166), None, one)], step, dur=2, anchor=(150, 174) if g == "cable" else (92, 178))


def hip_bridge(n, g):
    one = A(120, 120) if has(n, r"(one|single).?leg|outstretched") else None
    if has(n, r"thrusts on knees"):
        return pat("glutes", [S(74, 160, 40, A(30, 40), A(60, -88)), S(88, 146, 0, A(10, 20), A(0, -88))])
    if has(n, r"march"):
        up = lambda a, b: S(100, 142, -118, P(100, 175), a, None, b)
        f = P(136, 176)
        return pat("glutes", [up(f, f), up(A(150, 60), f), up(f, f), up(f, A(150, 60))], cycle=True, dur=4)
    if has(n, r"legs on bench"):
        return pat("glutes", [S(92, 170, -90, P(94, 175), P(138, 142)), S(94, 146, -114, P(94, 175), P(140, 142))], "M128 152H174M150 152V180", load=(0, 13))
    if has(n, r"physioball|exercise ball"):
        return pat("glutes", [S(92, 170, -90, P(94, 175), P(142, 142)), S(94, 146, -114, P(94, 175), P(146, 142))], balls=[(148, 161, 18)])
    if has(n, r"pelvic tilt"):
        return pat("abs", [S(98, 170, -90, P(96, 175), P(136, 176)), S(100, 164 if "bridge" not in n else 142, -96 if "bridge" not in n else -118, P(100, 175), P(136, 176))], dur=3)
    if has(n, r"hip thrust"):
        return PATTERNS["hip_thrust"]
    end = S(100, 142, -118, P(100, 175), P(136, 176), None, one)
    if has(n, "low"):
        end = S(100, 154, -106, P(100, 175), P(136, 176))
    if has(n, "twist"):
        return pat("glutes", [S(98, 170, -90, P(96, 175), P(136, 176)), end, S(104, 146, -116, P(100, 175), P(130, 176))], dur=4)
    return pat("glutes", [S(98, 170, -90, P(96, 175), P(136, 176), None, one), end], load=(0, 13))


def crunch(n, g):
    m = "abs"
    hands = O(12, -8, -1) if has(n, r"overhead|arms straight") else O(16, -6, -1) if has(n, "weighted|chest") else O(-6, -8, -1)
    over = has(n, r"overhead")
    if over:
        hands = A(262, 268)
    if has(n, r"side crunch \(wall|oblique") and "decline" in n:
        return pat(m, [S(116, 120, -112, hands, P(150, 146)), S(116, 120, -70, O(20, 2, -1), P(150, 146), hands, nod=14)], DECLINE.scene)
    if has(n, r"side crunch \(wall|oblique"):
        return pat(m, [S(98, 170, -88, O(-6, -8, -1), P(134, 176)), S(98, 170, -58, O(20, 2, -1), P(134, 176), O(-6, -8, -1), nod=14)])
    if has(n, r"machine|lever"):
        return pat(m, [S(80, 140, -8, O(12, -10, 1), P(108, 172)), S(80, 140, 36, O(12, -10, 1), P(108, 172), nod=12)], SEATBACK)
    if has(n, r"legs on exercise ball"):
        return pat(m, [S(92, 170, -88, hands, P(136, 142)), S(92, 170, -60, hands, P(136, 142), nod=14)], balls=[(142, 162, 18)])
    if has(n, r"stability ball|exercise ball"):
        a2 = A(226, 230) if over or "straight" in n else hands
        return pat(m, [S(98, 142, -104, hands if not over else A(256, 262), P(136, 176)), S(98, 142, -62, a2, P(136, 176), nod=14)], balls=[(86, 162, 20)])
    if has(n, r"decline"):
        return pat(m, [S(116, 120, -112, hands, P(150, 146)), S(116, 120, -78, hands, P(150, 146), nod=14)], DECLINE.scene)
    if has(n, r"rope crunch"):
        return PATTERNS["kneeling_crunch"]
    if has(n, r"fallout"):
        return pat(m, [S(76, 134, 34, P(116, 118, -1), P(66, 174, 0.1)), S(94, 146, 66, P(160, 124, -1), P(48, 174, 0.05))], "M130 20L122 116")
    leg = {True: A(150, 60)}.get(has(n, r"groin"), P(134, 176))
    if has(n, "frog"):
        leg = A(110, 30)
    if has(n, r"knee touch"):
        hands = P(118, 146, -1)
    return pat(m, [S(98, 170, -88, hands, leg), S(98, 170, -58, hands if not over else A(232, 238), leg, nod=14)])


def situp(n, g):
    m = "abs"
    arm = O(16, -6, -1)
    if has(n, r"arms overhead|straight arm"):
        arm = None
    if has(n, r"barbell press|press sit|push sit"):
        return pat(m, [S(94, 170, -88, O(12, -9, -1), P(132, 176)), S(94, 170, -8, A(176, 180), P(132, 176))])
    if has(n, r"butt-?up"):
        return pat(m, [S(92, 156, 82, A(0, 88), P(32, 174, 0.05)), S(90, 138, 104, A(-14, 88), P(40, 174, 0.05))])
    if has(n, r"decline"):
        return pat(m, [S(116, 120, -112, arm, P(150, 146)), S(116, 120, -26, arm, P(150, 146), nod=10)], DECLINE.scene)
    leg = A(110, 30) if "frog" in n else A(88, 90) if has(n, r"flexion.*straight") else P(132, 176)
    top = {True: -46}.get(has(n, r"quarter"), -34 if has(n, "half") else -20 if "3/4" in n else -8)
    if has(n, r"otis"):
        arm = None
    a, b = (arm, arm) if arm else (A(262, 268), A(150, 160))
    return pat(m, [S(94, 170, -88, a, leg), S(94, 170, top, b, leg, nod=8)])


def leg_raise(n, g):
    m = "abs"
    if has(n, r"hanging|captain|vertical leg|parallel bars|pike"):
        bars = has(n, r"captain|parallel bars")
        base = (98, 114, 0) if not bars else (92, 112, 0)
        arm = P(98, 27, 1) if not bars else A(-6, 84)
        if has(n, "arm slingers"):
            arm = A(170, 96)
        sc = BAR_TOP if not bars else "M84 96H124M80 50V180"
        end = A(94, 88) if has(n, r"straight|pike|leg raise|slingers hanging straight|vertical") and not has(n, "knee") else A(100, 10)
        if has(n, "pike"):
            end = A(168, 170)
        rot = -26 if has(n, r"hip raise|leg-hip|knee/hip") else -8
        if has(n, "oblique|twisting"):
            return pat(m, [F(100, 114, P(118, 27, 1), A(4, 0), P(82, 27, 1)), F(100, 112, P(118, 27, 1), O(26, -6, 1) if "knee" in n else A(84, 86), P(82, 27, 1), O(-34, -4, 1) if "knee" in n else A(-62, -66), lean=-6)], BAR_TOP)
        keys = [S(*base, arm, A(0, -6)), S(base[0] - 2, base[1], rot, arm, end)]
        if has(n, "throw"):
            keys = [S(98, 114, 0, arm, A(94, 10)), S(98, 114, 0, arm, A(0, 0))]
        return pat(m, keys, sc, dur=1.8 if "throw" in n else 3)
    if has(n, r"flutter"):
        k = lambda a, b: S(94, 170, -90, P(92, 176), a, None, b)
        return pat(m, [k(A(98, 98), A(116, 116)), k(A(116, 116), A(98, 98))], dur=0.9)
    if has(n, r"incline"):
        return pat(m, [S(104, 140, -118 + 28 * 0, A(-150, -150), A(70, 74)), S(100, 134, -112, A(-150, -150), A(170, 172))], "M40 96L128 150M60 110V180M118 146V180")
    if has(n, r"decline"):
        return pat(m, [S(110, 120, -112, A(240, 262), A(96, 40)), S(104, 110, -104, A(240, 262), A(196, 130))], DECLINE.scene)
    bench = has(n, r"bench")
    y = 122 if bench else 170
    sc = BENCH if bench else ""
    if has(n, r"seated|sitted"):
        k = lambda a, b=None: S(80, 140, -22, O(-1, 5, -1) if g == "barbell" else P(66, 146, -1), a, None, b)
        if has(n, "alternat|sitted"):
            return pat(m, [k(A(70, 60), A(70, 60)), k(A(98, 98), A(70, 60)), k(A(70, 60), A(70, 60)), k(A(70, 60), A(98, 98))], SEAT, cycle=True, dur=4)
        return pat(m, [k(A(70, 66)), k(A(104, 70 if "crunch" in n else 104))], SEAT)
    if has(n, r"reverse crunch|bent.?knee|bottoms"):
        sus = has(n, "suspended")
        if sus:
            return pat(m, [S(92, 144, 68, P(138, 176, 1), P(40, 144, 0.05)), S(94, 140, 72, P(138, 176, 1), A(40, -60))], "M40 144V14")
        return pat(m, [S(98, y, -90, A(86, 90), A(170, 80)), S(94, y - 12, -104, A(86, 90), A(214, 130))], sc)
    if has(n, r"hip raise|leg-hip|smith hip"):
        return pat(m, [S(98, y, -90, A(86, 90), A(172, 176)), S(96, y - 16, -108, A(86, 90), A(178, 180))], sc, foot_load="smith" in n)
    if has(n, r"throw"):
        return pat(m, [S(94, 170, -90, A(230, 260), A(172, 176)), S(94, 170, -90, A(230, 260), A(98, 98))], dur=1.4)
    if has(n, r"leg lift") and not has(n, "lying"):
        return PATTERNS["leg_kickback"]
    if has(n, r"kneeling arm drill"):
        return pat("full", [S(88, 146, 0, A(-50, 50), A(0, -88), A(40, 130)), S(88, 146, 0, A(40, 130), A(0, -88), A(-50, 50))], dur=1)
    return pat(m, [S(94, y, -90, P(92, y + 6), A(86, 88)), S(94, y, -90, P(92, y + 6), A(172, 176))], sc)


def tuck(n, g):
    m = "abs"
    if has(n, r"ball pull|\(on stability ball\)"):
        return pat(m, [S(92, 136, 84, P(138, 176, 1), P(34, 140, 0.05)), S(96, 128, 92, P(138, 176, 1), A(34, -70))], foot_ball=1)
    if has(n, r"leg pull|leg tucks|flat bench|pull-in"):
        bench = has(n, "bench|seated")
        y, sc = (128, "M40 142H112M52 142V180M100 142V180") if bench else (170, "")
        return pat(m, [S(92, y, -44, P(74, y + 8, -1), A(86, 88)), S(92, y, -26, P(74, y + 8, -1), A(140, 40))], sc)
    if has(n, r"v-?sit"):
        return pat(m, [S(96, 168, -40, A(100, 104), A(128, 130)), S(96, 168, -36, A(100, 104), A(132, 134))], dur=5)
    if has(n, r"side jack"):
        return pat(m, [S(96, 168, -90, O(-6, -8, -1), A(86, 88)), S(96, 168, -62, O(20, -4, -1), A(118, 120))])
    if has(n, r"tuck crunch"):
        return pat(m, [S(98, 170, -88, O(-6, -8, -1), A(150, 60)), S(98, 170, -54, O(-6, -8, -1), A(160, 60), nod=12)])
    if has(n, r"alternat"):
        k = lambda l, r, a: S(98, 172, a, A(268, 270) if a < -80 else A(116, 120), l, None, r)
        return pat(m, [k(A(90, 90), A(90, 90), -90), k(A(142, 144), A(92, 92), -50), k(A(90, 90), A(90, 90), -90), k(A(92, 92), A(142, 144), -50)], cycle=True, dur=5)
    return PATTERNS["v_up"]


def cable_crunch(n, g):
    m = "abs"
    side_way = has(n, r"side crunch|twist|oblique")
    if has(n, r"reverse crunch"):
        return pat(m, [S(98, 170, -90, A(240, 262), A(150, 70)), S(94, 158, -104, A(240, 262), A(210, 130))], "M176 180V140")
    if has(n, r"seated"):
        return pat(m, [S(82, 140, -4, O(12, -8, 1), P(110, 176)), S(82, 140, 48, O(10, -10, 1), P(110, 176), nod=14)], SEAT, anchor=(40, 20))
    if has(n, r"standing"):
        if side_way:
            return pat(m, [F(100, 116, O(-8, -10, 1), FLEG, lean=-4), F(100, 118, O(-8, -10, 1), FLEG, lean=26)], anchor=(100, 8))
        return pat(m, [S(84, 115, 4, O(12, -8, 1), P(84, 176)), S(80, 117, 54, O(10, -10, 1), P(84, 176), nod=14)], anchor=(140, 20))
    if side_way:
        return pat(m, [F(100, 146, O(-8, -10, 1), A(8, 184)), F(100, 148, O(-8, -10, 1), A(8, 184), lean=30, short=0.8)], anchor=(100, 14))
    return PATTERNS["kneeling_crunch"]


def twist(n, g):
    m = "abs"
    if has(n, r"plank"):
        return pat(m, [S(92, 156, 82, A(0, 88), P(32, 174, 0.05)), S(92, 162, 80, A(0, 88), P(32, 176, 0.05)), S(92, 152, 82, A(0, 88), P(32, 174, 0.05))], dur=4)
    if has(n, r"lying twist|twisted leg raise|bent knee lying|lower body rotation"):
        return pat(m, [F(100, 116, A(88, 90), P(140, 140, -1), None, P(132, 150, 1)), F(100, 116, A(88, 90), P(68, 150, 1), None, P(60, 140, -1))], angle="ball" if "ball" in n else "flat", dur=4, top=True)
    if has(n, r"landmine|jammer") and not has(n, "linear"):
        return pat(m, [F(100, 118, O(24, 10, -1), FLEG, O(-52, 10, -1)), F(100, 116, O(-13, -20, 1), FLEG), F(100, 118, O(-52, 10, -1), FLEG, O(24, 10, -1))], dur=3, landmine=True)
    if has(n, r"linear jammer"):
        return press_up("standing one arm press" if "single" in n else "standing press", "barbell")
    if has(n, r"sit-up"):
        if "incline" in n:
            return pat(m, [S(116, 120, -112, O(-6, -8, -1), P(150, 146)), S(116, 120, -26, O(24, 10, -1), P(150, 146), O(-6, -8, -1))], DECLINE.scene)
        return pat(m, [S(94, 170, -88, O(-6, -8, -1), P(132, 176)), S(94, 170, -14, O(24, 10, -1), P(132, 176), O(-6, -8, -1))])
    if has(n, r"crab"):
        return pat(m, [S(92, 150, -36, P(60, 176, -1), P(134, 176)), S(92, 146, -28, P(60, 176, -1), P(134, 176), A(110, 112), A(118, 118))])
    bar = g in ("barbell",) and not has(n, "landmine")
    seated = has(n, r"seated|lever kneeling")
    if bar or has(n, r"standing twist|cable twist|cable seated|band seated|twisting pull|full twist|kneeling twist|weighted seated"):
        b = dict(hx=100, hy=142, leg=FSIT, scene=[] if "ball" in n else [FSEAT], balls=[(100, 163, 18)] if "ball" in n else []) if seated else dict(hx=100, hy=116, leg=FLEG, scene=[], balls=[])
        if bar:
            l, r = O(24, 2, 1), O(24, 2, 1)
            return pat(m, [F(b["hx"], b["hy"], l, b["leg"], r, turn=50), F(b["hx"], b["hy"], O(30, 0, 1), b["leg"], O(30, 0, 1), turn=0), F(b["hx"], b["hy"], l, b["leg"], r, turn=-50)], b["scene"], balls=b["balls"], dur=2.6)
        up = -18 if "up-down" in n else 14
        return pat(m, [F(b["hx"], b["hy"], O(26, up, -1), b["leg"], O(-50, up, -1), turn=25), F(b["hx"], b["hy"], O(-50, 14, -1), b["leg"], O(26, 14, -1), turn=25)], b["scene"], balls=b["balls"], anchor=(174, 74), dur=2.6)
    hy = 156
    if "prone twist" in n:
        return pat(m, [S(92, 136, 84, P(138, 176, 1), P(34, 140, 0.05)), S(94, 132, 88, P(138, 176, 1), A(20, -60))], foot_ball=1)
    leg = ("s", 10, 20, 1) if "legs up" not in n else O(12, 6, 1)
    ball = [(100, 180, 20)] if "ball)" in n else []
    return pat(m, [F(100, hy, O(-34, 26, -1), leg, O(12, 30, 1), turn=20), F(100, hy, O(12, 30, 1), leg, O(-34, 26, -1), turn=20)], dur=2.4, balls=ball, anchor=(174, 140))


def side_bend(n, g):
    if has(n, r"windmill"):
        up = A(178, 180)
        both = "double" in n
        return pat("abs", [F(100, 116, up, P(116, 176, 0.05), up if both else A(6, 4), P(80, 176, 0.05)), F(108, 120, A(178, 180), P(118, 176, 0.05), A(4, 2), P(76, 176, 0.05), lean=-62)], single=not both)
    if has(n, r"45"):
        return pat("abs", [S(92, 118, 100, O(-6, -8, -1), P(38, 152, 0.05)), S(92, 118, 58, O(-6, -8, -1), P(38, 152, 0.05))], "M76 128H100M90 128V180M40 160V180")
    bar = g == "barbell"
    arm = O(24, 2, 1) if bar else A(3, 3)
    arm2 = O(24, 2, 1) if bar else O(4, -12, 1)
    ball = [(100, 183, 16)] if has(n, "bosu") else []
    if has(n, "stability ball"):
        return pat("abs", [F(100, 142, arm, FSIT, arm2, lean=-4), F(100, 142, arm, FSIT, arm2, lean=26)], balls=[(100, 163, 18)], single=True)
    high = has(n, r"high-pulley|crunch")
    if high:
        arm = O(8, -14, 1)
    return pat("abs", [F(100, 116, arm, FLEG, arm2, lean=-4), F(100, 116, arm, FLEG, arm2, lean=26)], anchor=(150, 176) if not high else (160, 20), single=not bar, balls=ball)


def back_ext(n, g):
    ball = has(n, r"ball")
    arm = O(12, 6, -1)
    if has(n, r"arms extended|pullover"):
        arm = None
    if has(n, "hands behind"):
        arm = O(-4, -6, 1)
    if has(n, r"reverse hyper"):
        sc = [] if ball else ["M84 128H142M96 128V180M132 128V180"]
        return pat("glutes", [S(84, 116, 90, P(120, 128, -1), A(-6, -10)), S(84, 116, 90, P(120, 128, -1), A(-94, -96))], sc, balls=[(104, 152, 26)] if ball else [])
    if has(n, r"glute.?ham"):
        if has(n, "floor|natural"):
            return pat("hams", [S(74, 146, 0, O(14, 16, -1), A(0, -88)), S(94, 158, 66, O(22, 24, -1), A(-56, -88))], "M36 170h.1")
        return pat("hams", [S(94, 132, 84, O(12, 6, -1), P(38, 128, 0.3)), S(76, 104, 4, O(12, 14, -1), A(-14, -88))], "M70 136H88M80 136V180M34 122V180")
    if has(n, r"back extension$|lever") and not ball and "lever" in n:
        return pat("lowback", [S(82, 140, 46, O(14, 14, -1), P(110, 176)), S(82, 140, -20, O(14, 14, -1), P(110, 176))], SEAT)
    a1, a2 = (arm, arm) if arm else (P(136, 174, 1), A(100, 104))
    if ball:
        return pat("lowback", [S(88, 142, 112, a1, P(40, 174 if "off ground" not in n else 168, 0.1)), S(88, 138, 62, a2, P(40, 174 if "off ground" not in n else 168, 0.1))], balls=[(100, 162, 20)])
    if has(n, r"on bench|no hyperextension"):
        return pat("lowback", [S(92, 120, 140, a1, P(32, 122, 0.05)), S(92, 118, 90, a2, P(32, 122, 0.05))], "M26 132H98M40 132V180M88 132V180")
    return pat("lowback", [S(92, 118, 146, a1, P(38, 152, 0.05)), S(92, 118, 62, a2, P(38, 152, 0.05))], "M76 128H100M90 128V180M40 160V180")


def leg_curls(n, g):
    m = "hams"
    if g == "band" and "seated" in n:
        return {**PATTERNS["leg_curl_seated"], "pad": None, "anchor": (178, 150), "leg_cable": 1}
    if has(n, r"seated") and has(n, "band|lever|leg curl"):
        return PATTERNS["leg_curl_seated"]
    if has(n, r"standing"):
        return pat(m, [S(92, 115, 8, P(126, 104, -1), A(0, 0), None, P(92, 176)), S(92, 115, 8, P(126, 104, -1), A(0, -96), None, P(92, 176))], "M130 60V180", pad=1)
    if has(n, r"kneeling leg curl"):
        return pat(m, [S(84, 134, 60, P(122, 140, -1), A(0, -50), None, A(0, -88)), S(84, 134, 60, P(122, 140, -1), A(0, -160), None, A(0, -88))], "M104 146H142M124 146V180", pad=1)
    if has(n, r"inverse"):
        arm = P(120, 146, -1) if "bench" in n else P(140, 90, -1) if "cable" in n else O(20, 26, -1)
        sc = "M112 154H150M130 154V180" if "bench" in n else "M150 20V180" if "cable" in n else ""
        return pat(m, [S(74, 146, 0, O(14, 16, -1), A(0, -88)), S(92, 156, 62, arm, A(-52, -88))], sc)
    if has(n, r"ball|platform|slides"):
        one = A(130, 130) if has(n, "one") else None
        balls = [(142, 164, 16)] if "ball" in n else []
        y = 146 if balls else 174
        return pat(m, [S(90, 150, -112, P(92, 175), P(148, y, 0.2), None, one), S(92, 142, -118, P(92, 175), P(122, y), None, one)], balls=balls)
    alt = has(n, "two-one")
    p = PATTERNS["leg_curl"]
    if g == "dumbbell":
        return {**p, "pad": None, "foot_load": True}
    return p


def leg_ext(n, g):
    if "sissy" in n:
        return squat(n, g)
    p = PATTERNS["leg_extension"]
    if g == "band":
        return {**p, "pad": None, "anchor": (70, 172), "leg_cable": 1}
    if has(n, "single|one"):
        k = p["keys"]
        return {**p, "keys": [{**k[0]}, {**k[1], "leg2": k[0]["leg2"]}]}
    return p


def hip_side(n, g, inward):
    m = "inner" if inward else "glutes"
    if has(n, r"seated|thigh (ad|ab)ductor"):
        k = PATTERNS["hip_adduction"]
        return {**k, "muscle": m, "keys": k["keys"] if inward else k["keys"][::-1], "loop": 1}
    if has(n, r"side lying|side.?lying"):
        return pat(m, [S(96, 166, -90, O(-6, -8, -1), A(90, 90), None, A(120, 60)), S(96, 166, -90, O(-6, -8, -1), A(108, 108), None, A(120, 60))])
    out, home = A(40, 38), A(3, 1)
    ks = [F(100, 116, O(-6, 26, 1), home), F(97, 116, O(-6, 26, 1), out, None, A(4, 2))]
    if inward:
        ks = [F(97, 116, O(-6, 26, 1), out, None, A(4, 2)), F(100, 116, O(-6, 26, 1), A(-14, -14), None, A(6, 2))]
    return pat(m, ks, loop=2, anchor=(178 if inward else 22, 168) if g in ("cable", "band") else None, leg_cable=1)


def kick_back(n, g):
    if has(n, r"standing|cable|with bands"):
        return pat("glutes", [S(92, 115, 10, P(128, 100, -1), A(6, 0), None, P(92, 176)), S(92, 115, 16, P(128, 100, -1), A(-46, -50), None, P(92, 176))], [] if g == "cable" else "M132 60V180", anchor=(142, 170), leg_cable=1)
    if has(n, r"bent-over"):
        return pat("glutes", [S(84, 118, 74, A(6, 0), A(6, -10), None, P(92, 176)), S(84, 118, 74, A(6, 0), A(-90, -92), None, P(92, 176))])
    if has(n, r"bench hip|lever hip|prone leg raise"):
        ball = "ball" in n
        return pat("glutes", [S(84, 122, 90, P(122, 140, -1), A(-10, -14)), S(84, 122, 90, P(122, 140, -1), A(-92, -94))], [] if ball else ["M88 136H146M100 136V180M136 136V180"], balls=[(104, 156, 24)] if ball else [])
    return PATTERNS["leg_kickback"]


def olympic(n, g):
    m = "full"
    one = sides(n) == "one"
    rest = A(-20, -10) if one else None
    kb = g in ("kettlebell", "dumbbell")
    hang_start, floor_start = S(82, 122, 36, A(0, 0), STAND, rest), S(74, 138, 52, P(106, 164, -1), STAND, rest)
    block = has(n, "blocks")
    if block:
        floor_start = S(78, 128, 42, P(104, 148, -1), STAND, rest)
    first = hang_start if has(n, "hang") else floor_start
    pull = S(94, 113, 0, O(10, 24, 1), STAND, rest)
    rack_arm, over = O(13, 3, 1), O(2, -45, 1)
    rack_deep, rack = S(74, 146, 20, rack_arm, STAND, rest), S(92, 115, 0, rack_arm, STAND, rest)
    dip, top = S(86, 126, 4, rack_arm, STAND, rest), S(92, 115, 0, over, STAND, rest)
    split = lambda arm: S(94, 134, 0, arm, P(120, 176), rest, P(60, 172))
    snatch_deep = S(74, 146, 16, O(-2, -45, 1), STAND, rest)
    scene = "M92 180H128V164H92Z" if block else ""
    kw = dict(single=one, bottoms_up=has(n, r"bottoms.?up"))
    if has(n, r"stone|keg|circus|log|tire|sandbag|\bload\b") and not has(n, "clean"):
        if has(n, "tire"):
            return pat(m, [S(70, 142, 62, P(108, 164, -1), P(80, 176)), S(92, 124, 34, P(128, 118, -1), P(92, 176)), S(104, 118, 24, P(146, 90, -1), P(116, 176), None, P(84, 176))], "M100 174H172", dur=4, heavy=True)
        ks = [S(72, 144, 56, P(104, 162, -1), STAND), S(74, 146, 24, O(18, 22, -1), STAND), S(92, 115, -6, O(18, 20, -1), STAND)]
        if has(n, "log|circus"):
            ks.append(S(92, 115, 0, over, STAND, A(0, 6) if "circus" in n else None))
        return pat(m, ks, dur=4.5, heavy=True, single="circus" in n)
    if has(n, r"thruster"):
        return pat(m, [S(74, 146, 20, rack_arm, STAND), S(92, 115, 0, rack_arm, STAND), top], dur=3)
    if has(n, r"dip squat|jerk dip"):
        return pat(m, [rack, dip], dur=2)
    if has(n, r"balance"):
        return pat(m, [S(92, 115, 0, O(-2, 0, -1), STAND), S(86, 124, 4, O(-2, 0, -1), STAND), split(over) if "jerk" in n else snatch_deep, S(92, 115, 0, over, STAND)], dur=4)
    if has(n, r"snatch"):
        wide_pull = S(94, 111, -4, O(10, 14, 1), STAND, rest)
        if has(n, r"deadlift"):
            return pat("back", [first, S(92, 115, 0, HANG, STAND)], scene)
        if has(n, r"pull|shrug"):
            return pat("back", [first, S(94, 107, -4, A(4, 6) if "shrug" in n else O(12, 14, 1), P(94, 168), rest)], scene, dur=2.6)
        catch = split(O(0, -45, 1)) if "split" in n else S(86, 126, 6, O(0, -45, 1), STAND, rest) if has(n, "power|muscle|kettlebell") else snatch_deep
        ks = [first, wide_pull] + ([] if "muscle" in n else [catch]) + [top]
        return pat(m, ks, scene, dur=4, **kw)
    if has(n, r"clean"):
        if has(n, "deadlift"):
            return pat("back", [first, S(92, 115, 0, HANG, STAND)], scene)
        if has(n, r"clean pull|shrug"):
            return pat("back", [first, S(94, 107, -4, A(4, 6) if "shrug" in n else O(12, 16, 1), P(94, 168))], scene, dur=2.6)
        catch = split(rack_arm) if "split" in n else S(84, 126, 8, rack_arm, STAND, rest) if has(n, "power|kettlebell|dumbbell|smith") else rack_deep
        ks = [first, pull, catch, rack]
        if has(n, "jerk"):
            ks += [dip, split(over), top]
        elif has(n, "press"):
            ks += [top]
        if sides(n) == "alt":
            r = O(13, 3, 1)
            h = A(0, 0)
            return pat(m, [S(82, 122, 30, h, STAND, h), S(92, 115, 0, r, STAND, h), S(82, 122, 30, h, STAND, h), S(92, 115, 0, h, STAND, r)], cycle=True, dur=4.5)
        return pat(m, ks, scene, dur=5 if len(ks) > 4 else 4, **kw)
    if has(n, r"jerk"):
        catch = S(74, 146, 16, over, STAND, rest) if "squat" in n else split(over) if "split" in n or not (kb or "power" in n) else S(86, 126, 4, over, STAND, rest)
        return pat(m, [rack, dip, catch, top], dur=3.4, **kw)
    return PATTERNS["olympic"]


def swings(n, g):
    if has(n, r"pull.?through"):
        return pat("glutes", [S(72, 122, 62, A(-14, -30), STAND), S(92, 115, 0, A(4, 0), STAND)], anchor=(24, 164))
    if has(n, r"figure 8|between the legs"):
        return pat("full", [F(100, 134, O(18, 40, 1), P(130, 176, 1), O(4, 30, 1), P(70, 176, 1), short=0.6), F(100, 134, O(4, 30, 1), P(130, 176, 1), O(18, 40, 1), P(70, 176, 1), short=0.6)], dur=2, single=True)
    if has(n, r"kneeling step|lunge with swing"):
        return pat("glutes", [S(92, 115, 0, A(-20, -20), STAND), S(94, 142, 6, A(80, 84), P(118, 176), None, P(62, 172))], dur=2.4)
    top = A(176, 180) if has(n, "360") else A(88, 90)
    one = sides(n) == "one"
    r = A(-30, -20) if one else None
    return pat("glutes", [S(74, 124, 58, P(76, 148, -1), STAND, r), S(92, 115, -4, top, STAND, r)], dur=2, shared=True, single=one)


def throws(n, g):
    if has(n, r"boxing|hook"):
        return pat("full", [S(90, 118, 4, O(12, -4, 1), P(104, 176), O(12, -4, 1), P(70, 174)), S(94, 118, 10, A(92, 100), P(104, 176), O(12, -4, 1), P(70, 174))], dur=1.2)
    if has(n, r"supine"):
        two = [A(262, 276), A(150, 150)] if "overhead" in n else [O(8, -10, -1), O(2, -45, -1)]
        return build(FLOOR, two, "chest", n, dur=1.8)
    if has(n, r"lunge pass"):
        return pat("full", [S(94, 142, 8, A(40, 30), P(118, 176), None, P(62, 172)), S(94, 142, 8, A(10, -30), P(118, 176), None, P(62, 172))], dur=1.6)
    if has(n, r"leg raise"):
        return leg_raise(n, g)
    if has(n, r"scoop|backward"):
        back = A(200, 210) if "backward" in n else A(120, 124)
        return pat("full", [S(72, 144, 44, A(0, 6), STAND), S(92, 110, -10, back, P(92, 171))], dur=1.8)
    if has(n, r"overhead"):
        return pat("full", [S(86, 118, -8, A(196, 250), P(106, 176), None, P(66, 174)), S(94, 118, 16, A(112, 104), P(106, 176), None, P(66, 174))], dur=1.6)
    keys = [S(88, 118, 0, O(12, 6, -1), P(88, 176)), S(92, 116, 8, A(86, 90), P(88, 176))]
    if has(n, r"3 point"):
        keys = [S(74, 134, 64, P(116, 176, 1), P(100, 176), O(12, 6, -1), P(54, 172)), S(94, 118, 30, A(80, 86), P(112, 176), None, P(56, 172))]
    if has(n, r"run release"):
        keys.append(S(104, 112, 14, A(40, 130), A(58, -8), A(-50, 40), A(-26, -78)))
    return pat("chest", keys, dur=1.8)


def jumps(n, g):
    m = "quads"
    bar = {"barbell": O(-1, 5, -1), "dumbbell": A(2, 4)}.get(g)
    dip = lambda arm=A(-40, -30): S(74, 144, 34, bar or arm, STAND)
    fly_up = lambda leg=A(4, -4), arm=A(160, 170): S(92, 102, 0, bar or arm, leg)
    if has(n, r"lateral|side|skater|zigzag|diagonal|cone hop"):
        one = has(n, r"bound|skater|single|diagonal")
        L = F(70, 128, A(20, 40), P(76, 176, 1), None, P(108, 160, -1) if one else P(62, 176, 1))
        M = F(100, 104, A(60, 80), A(14, 6))
        R = F(130, 128, A(20, 40), P(92, 160, -1) if one else P(138, 176, 1), None, P(124, 176, 1))
        return pat(m, [L, M, R], dur=2.2)
    if has(n, r"tuck"):
        return pat(m, [dip(), S(92, 96, 6, A(80, 60), A(118, 10))], dur=1.6)
    if has(n, r"kneeling jump"):
        return pat(m, [S(76, 158, 30, bar or A(-30, -20), A(60, -88)), S(78, 138, 26, bar or A(60, 70), P(94, 168)), S(74, 146, 30, bar or A(60, 70), STAND)], dur=2.6)
    if has(n, r"split jump|scissor|lunge with jump|step rear lunge"):
        a = S(94, 142, 4, bar or A(-20, 40), P(118, 176), None, P(62, 172))
        b = S(94, 142, 4, bar or A(40, 60), P(62, 172), None, P(118, 176))
        air = S(94, 104, 0, bar or A(60, 80), A(20, 0), None, A(-20, -30))
        return pat(m, [a, air, b, air], cycle=True, dur=2.6)
    if has(n, r"stride|single-leg|bound|leap"):
        return pat(m, [S(74, 116, 14, A(-50, 20), P(74, 176), A(40, 90), A(20, -80)), S(110, 98, 10, A(50, 110), A(70, 20), A(-50, 0), A(-40, -60))], dur=1.6)
    if has(n, r"long jump|forward jump|backward jump|linear"):
        a, b, c = S(56, 144, 38, A(-50, -40), P(74, 176)), S(98, 102, 24, A(130, 140), A(30, -30)), S(134, 144, 34, A(50, 60), P(154, 176))
        return pat(m, [c, b, a] if "backward" in n else [a, b, c], dur=2.6)
    if has(n, r"semi"):
        return pat(m, [S(84, 130, 20, bar or A(-30, -20), STAND), fly_up()], dur=1.4)
    if has(n, r"drop"):
        return pat(m, [S(92, 115, 0, A(60, 70), STAND), S(74, 146, 34, A(-30, -20), STAND), fly_up()], dur=2.4)
    return pat(m, [dip(), fly_up()], dur=1.6)


def boxjump(n, g):
    m = "quads"
    BOX = "M112 154H164V180H112Z"
    if has(n, r"depth"):
        return pat(m, [S(52, 86, 6, A(10, 20), P(52, 147)), S(92, 140, 28, A(-30, -20), P(104, 176)), S(110, 96, 4, A(150, 160), A(4, -4))], "M26 154H72V180H26Z", dur=2.8)
    if has(n, r"jump down"):
        return pat(m, [S(52, 88, 6, A(10, 20), P(52, 147)), S(108, 134, 22, A(40, 50), P(120, 176), None, A(20, -60))], "M26 154H72V180H26Z", dur=2.4)
    if has(n, r"lateral"):
        return pat(m, [F(56, 142, A(20, 40), P(66, 176, 1), None, P(44, 176, 1)), F(94, 92, A(90, 110), A(20, 0)), F(136, 116, A(30, 50), P(146, 148, 1), None, P(126, 148, 1))], "M112 154H164V180H112Z", dur=2.4)
    if has(n, r"seated"):
        return pat(m, [S(46, 146, 20, A(4, 4), P(70, 176)), S(92, 88, 20, A(20, 30), A(80, -10)), S(130, 100, 14, A(4, 4), P(134, 146))], ["M26 156H60M42 156V180", BOX], dur=2.6)
    return pat(m, PATTERNS["box_jump"]["keys"], BOX, dur=2.6)


def rollouts(n, g):
    m = "abs"
    if has(n, r"standing"):
        return pat(m, [S(76, 118, 96, P(104, 168, -1), P(84, 176)), S(86, 144, 84, P(166, 170, -1), P(44, 174, 0.1))], balls=[], wheel=1)
    if has(n, r"body saw"):
        return pat(m, [S(94, 156, 80, A(-10, 88), P(34, 174, 0.05)), S(80, 157, 82, A(24, 88), P(20, 174, 0.05))])
    if has(n, r"reverse crunch"):
        return leg_raise("reverse crunch", "none")
    if has(n, "from bench"):
        return pat(m, [S(66, 122, 56, P(104, 168, -1), A(0, -88)), S(80, 124, 84, P(152, 166, -1), A(-20, -88))], "M36 154H82M46 154V180M74 154V180")
    return {**PATTERNS["rollout"], "wheel": g != "barbell"}


def rotators(n, g):
    m = "shoulders"
    if has(n, r"hip internal"):
        return pat("glutes", [F(100, 142, O(0, 30, 1), O(8, 34, 1)), F(100, 142, O(0, 30, 1), O(26, 26, 1), None, O(8, 34, 1))], FSEAT) if "seated" in n else pat("glutes", [S(96, 170, -90, A(86, 90), P(134, 176)), S(96, 170, -90, A(86, 90), P(134, 176), None, A(130, 90))])
    if has(n, r"cuban"):
        return pat(m, [F(100, 116, A(88, 0), FLEG), F(100, 116, A(88, 180), FLEG), F(100, 116, O(3, -45, 1), FLEG)], dur=4)
    if has(n, r"upright"):
        return fbuild(fpos(n), [A(88, 4), A(88, 178)], m, n)
    if has(n, r"lying"):
        return pat(m, [S(100, 166, -90, A(88, 96), A(84, 70)), S(100, 166, -90, A(88, 176), A(84, 70))], single=True)
    b = fpos(n)
    inn, out = O(-10, 24, 1), A(6, 92)
    moves = [out, inn] if has(n, "internal") else [inn, out]
    return fbuild(b, moves, m, n, sides="one", rest=A(8, 6), anchor=(176, 96) if has(n, "internal") else (24, 96))


def planks(n, g):
    m = "abs"
    if has(n, r"reverse plank"):
        return pat("glutes", [S(92, 146, -66, P(58, 176, -1), P(150, 174, 0.05)), S(92, 146, -66, P(58, 176, -1), P(150, 174, 0.05), None, A(120, 122))])
    if has(n, r"l-sit"):
        return pat(m, [S(92, 152, -4, P(94, 176, -1), A(90, 92)), S(92, 150, -4, P(94, 176, -1), A(92, 94))], dur=5)
    if has(n, r"maltese"):
        leg = A(-90, -90)
        return pat("shoulders", [S(88, 156, 88, P(150, 176, 1), leg), S(88, 154, 88, P(150, 176, 1), leg)], dur=5)
    if n == "flag":
        return pat(m, [S(98, 96, -90, P(38, 60, 1), A(90, 90), P(38, 130, 1)), S(98, 94, -90, P(38, 60, 1), A(90, 90), P(38, 130, 1))], "M34 14V180", dur=5)
    if has(n, r"side bridge|side plank|side hip"):
        top = A(180, 180)
        if has(n, r"rear fly"):
            return pat(m, [S(94, 154, 78, A(0, 88), P(34, 174, 0.05), O(12, 14, -1)), S(94, 154, 78, A(0, 88), P(34, 174, 0.05), top)])
        if "adduction" in n:  # top foot stays planted, bottom leg lifts
            return pat(m, [S(94, 154, 78, A(0, 88), P(34, 174, 0.05), top), S(94, 154, 78, A(0, 88), A(-84, -86), top, P(34, 174, 0.05))])
        if has(n, r"abduction"):
            return pat(m, [S(94, 154, 78, A(0, 88), P(34, 174, 0.05), top), S(94, 154, 78, A(0, 88), P(34, 174, 0.05), top, A(-116, -116))])
        if has(n, "incline"):
            return pat(m, [S(90, 152, 54, A(0, 88), P(36, 174, 0.05), top), S(90, 140, 62, A(0, 88), P(36, 174, 0.05), top)], "M104 148H150M128 148V180")
        if has(n, "parallel bars"):
            return pat(m, [F(100, 112, A(10, 0), A(4, 0)), F(104, 106, A(10, 0), O(34, 50, 1), None, O(-24, 54, 1), lean=-10)], "M60 116V180M140 116V180")
        return PATTERNS["side_plank"]
    if has(n, r"shoulder tap|tap shoulder"):
        kn = has(n, "kneeling")
        toe = A(-50, -100) if kn else P(34, 174, 0.05)
        k = lambda a, b: S(90, 146, 66, a, toe, b)
        d, t = P(138, 176, 1), O(12, 4, 1)
        return pat(m, [k(d, d), k(t, d), k(d, d), k(d, t)], cycle=True, dur=4)
    if has(n, r"fallout"):
        return crunch("suspended fallout", g)
    if has(n, r"power point"):
        return pat(m, [S(92, 156, 82, A(0, 88), P(32, 174, 0.05)), S(92, 152, 80, A(60, 88), P(32, 174, 0.05))], dur=4)
    if has(n, "twist"):
        return twist(n, g)
    return PATTERNS["plank"]


def runs(n, g):
    base = PATTERNS["run"]
    if has(n, r"butt kick"):
        one = "single" in n
        a, b = S(98, 114, 4, A(-30, 50), A(0, -150), A(30, 110), A(0, 0)), S(98, 114, 4, A(30, 110), A(0, 0), A(-30, 50), A(0, -150))
        return pat("hams", [S(98, 114, 4, A(10, 60), A(0, 0)), S(98, 102, 4, A(10, 60), A(0, -150))] if "double" in n else [a, S(98, 114, 4, A(-30, 50), A(0, 0), A(30, 110), A(0, 0))] if one else [a, b], dur=1)
    if has(n, r"lunge"):
        bar = O(-1, 5, -1) if g == "smith" else None
        return pat("quads", [S(94, 138, 12, bar or A(-40, 50), P(120, 176), bar or A(40, 130), P(56, 172)), S(98, 112, 6, bar or A(40, 130), P(98, 173), bar or A(-40, 50), A(96, 4))], dur=1.8)
    if has(n, r"treadmill|equipment|wheel run"):
        return {**base, "scene": ["M40 180H156M156 176L166 84M166 84H150"]}
    if has(n, r"start technique|push to run"):
        return pat("quads", [S(74, 130, 74, P(124, 176, 1), P(96, 176), None, P(48, 172)), S(92, 122, 44, A(-50, 20), A(76, -10), A(40, 120), P(48, 172)), base["keys"][0]], dur=2)
    if has(n, r"hurdle|cone hop"):
        return pat("quads", [S(66, 138, 26, A(-30, 10), P(78, 176)), S(100, 92, 14, A(60, 80), A(110, 0)), S(138, 138, 26, A(10, 40), P(150, 176))], "M100 180V152", dur=1.8)
    if has(n, r"carioca"):
        return pat("quads", [F(84, 120, A(80, 90), P(104, 176, 1), None, P(64, 176, 1)), F(100, 118, A(80, 90), P(88, 176, 0.3), None, P(112, 174, -0.3), turn=30), F(116, 120, A(80, 90), P(136, 176, 1), None, P(96, 176, 1))], dur=1.6)
    if has(n, r"skating|carioca|side hop|shuffle"):
        sc = "M80 180V168H120V180" if "box" in n else ""
        return pat("quads", [F(80, 130, A(30, 70), P(90, 172 if not sc else 160, 1), A(20, -30), P(58, 176, 1)), F(120, 130, A(20, -30), P(142, 176, 1), A(30, 70), P(110, 172 if not sc else 160, 1))], sc, dur=1.4)
    if has(n, r"bench sprint"):
        a, b = P(112, 150), P(76, 176)
        return pat("quads", [S(86, 110, 8, A(-40, 50), a, A(40, 130), b), S(90, 100, 8, A(40, 130), b, A(-40, 50), a)], "M98 158H150V180H98Z", dur=1)
    if has(n, r"quick feet|back and forth"):
        return pat("quads", [S(96, 122, 14, A(10, 90), P(108, 176), None, P(92, 166)), S(96, 122, 14, A(10, 90), P(92, 166), None, P(108, 176))], dur=0.6)
    return {**base, "dur": 0.7 if has(n, "sprint") else 0.9 if "trail" not in n else 1.1}


def carries(n, g):
    base = PATTERNS["carry"]
    arm = O(-1, 5, -1) if "yoke" in n else A(178, 180) if "overhead" in n else O(18, 24, -1) if "conan" in n else A(2, 4)
    one = "single arm" in n
    ks = [{**k, "arm": arm, "arm2": A(0, 6) if one else arm} for k in base["keys"]]
    if "monster" in n:
        return pat("glutes", [F(88, 122, O(-8, 24, 1), P(116, 176, 1), None, P(68, 176, 1)), F(108, 122, O(-8, 24, 1), P(134, 176, 1), None, P(96, 176, 1))], dur=1.8, loop=2)
    return {**base, "keys": ks, "single": one}


def misc(name):
    return lambda n, g: PATTERNS[name]


def held(name, **extra):
    return lambda n, g: {**PATTERNS[name], **extra}


# ---------------------------------------------------------------- positions corrected against written descriptions
FLOOR_SIT = dict(hx=100, hy=160, leg=O(-2, 12, -1), scene=[], balls=[])   # cross-legged, front view
CROSS = O(-2, 12, -1)
LEGS_BACK = A(-90, -90)


def swap(pose, **kw):
    """The same movement with a few settings changed."""
    return lambda n, g: {**pose(n, g), **kw}


CHECKED = [
    (r"^adductor/groin", "butterfly", lambda n, g: pat("inner", [F(100, 160, A(40, 40), A(142, 146), short=0.45), F(100, 160, A(40, 40), A(122, 126), short=0.45)], dur=4.5, pose="back", note="legs up, partner holds the feet")),
    (r"^barbell ab rollout$", "ab_pike", lambda n, g: pat("abs", [S(92, 146, 68, P(136, 165, 1), P(34, 174, 0.05)), S(84, 120, 106, P(124, 165, 1), P(50, 174, 0.05))], dur=3.4)),
    (r"behind head chest", "chest_stretch", lambda n, g: pat("chest", [F(100, 160, O(-6, -8, 1), CROSS), F(100, 160, O(4, -10, 1), CROSS)], dur=4, note="behind the head | partner helps", pose="sit")),
    (r"^cable chest press$", "chest_press", lambda n, g: build(SEATED_BACK, [O(14, 6, -1), O(45, 4, -1)], "chest", n, anchor=(28, 90))),
    (r"^cable internal rotation$", "rotator", lambda n, g: fbuild(FLOOR_SIT, [A(6, 92), O(-10, 24, 1)], "shoulders", n, sides="one", anchor=(176, 140), pose="sit")),
    (r"^cable reverse crunch", "leg_raise", lambda n, g: {**cable_crunch(n, g), "anchor": (174, 160), "leg_cable": 1}),
    (r"cable rope rear-delt rows", "rear_fly", lambda n, g: build(SEATED, [A(88, 90), O(-4, -10, 1)], "shoulders", n, anchor=(172, 98))),
    (r"chest push \((multiple|single)", "kneel_throw", lambda n, g: pat("chest", [S(88, 146, 0, O(12, 6, -1), A(0, -88)), S(94, 146, 16, A(90, 92), A(12, -88))], dur=1.8)),
    (r"^chest stretch on stability ball", "chest_stretch", lambda n, g: pat("chest", [S(72, 146, 58, A(78, 150), A(4, -88), P(120, 176, 1)), S(68, 146, 74, A(98, 160), A(8, -88), P(120, 176, 1))], balls=[(136, 160, 20)], dur=5, pose="all4")),
    (r"^low cable triceps", "lying_triceps", lambda n, g: build(LYING, [A(180, 262), A(180, 180)], "triceps", n, anchor=(14, 150))),
    (r"^kneeling cable triceps", "lying_triceps", lambda n, g: pat("triceps", [S(70, 146, 62, A(96, 214), A(6, -88)), S(70, 146, 62, A(94, 92), A(6, -88))], "M100 140H140M106 140V180M134 140V180", anchor=(22, 20), pose="kneel", note="upper arms rest on the bench")),
    (r"^flutter kicks", "flutter", lambda n, g: pat("glutes", [S(84, 126, 90, O(20, 12, 1), A(-80, -82), None, A(-102, -104)), S(84, 126, 90, O(20, 12, 1), A(-102, -104), None, A(-80, -82))], "M80 139H150M92 139V180M138 139V180", dur=1)),
    (r"hurdle hops", "jump", runs),
    (r"intermediate groin", "butterfly", lambda n, g: pat("inner", [F(100, 116, A(16, 10), A(6, 2), None, A(4, 0)), F(100, 116, A(60, 70), A(74, 76), A(16, 10), A(4, 0))], top=True, dur=4.5, pose="back", note="strap around the foot")),
    (r"intermediate hip flexor", "quad_stretch", lambda n, g: pat("quads", [S(92, 170, 90, A(90, 90), LEGS_BACK), S(92, 168, 82, A(150, 200), A(-96, -205), P(130, 176, -1), LEGS_BACK)], dur=4.5, pose="prone", note="pull with a strap on the foot")),
    (r"iron crosses \(stretch", "prone_cross", held("lying_twist", top=True, note="face down", dur=3)),
    (r"kneeling arm drill", "arm_drill", leg_raise),
    (r"^leg lift$", "leg_kickback", lambda n, g: pat("hams", [S(92, 115, 4, P(130, 100, -1), A(-4, -8), None, STAND), S(92, 115, 6, P(130, 100, -1), A(-12, -95), None, STAND)], "M134 96V180")),
    (r"^machine bench press", "chest_press", lambda n, g: press_forward("seated machine chest press", g)),
    (r"^machine bicep", "preacher_curl", lambda n, g: curl("machine preacher curl", g)),
    (r"^overhead (lat|triceps)$", "triceps_stretch", lambda n, g: pat("back" if "lat" in n else "triceps", [F(100, 160, A(170, 180), CROSS, A(20, 30)), F(100, 160, O(-12, -8, 1), CROSS, A(20, 30))], dur=4.5, pose="sit", note="partner holds the elbow")),
    (r"^wrist roller", "wrist_roller", wrist),
    (r"stalder", "stalder", lambda n, g: pat("shoulders", [S(92, 146, 30, P(112, 176, 1), A(80, 82)), S(98, 116, 120, P(110, 176, 1), A(140, 140)), S(100, 88, 180, P(100, 176, 1), A(180, 180))], dur=4)),
    (r"dumbbell decline shrug", "shrug", lambda n, g: {**shrug("dumbbell incline shrug", g), "note": "chest rests on the bench"}),
    (r"pullover hip extension", "ball_pullover", lambda n, g: pat("glutes", [S(108, 156, -60, A(262, 272), P(138, 176)), S(108, 132, -88, A(180, 184), P(138, 176))], balls=[BALL_MID], shared=True)),
    (r"elbow lift", "elbow_lift", pushup),
    (r"^straight leg outer", "hip_abduction", lambda n, g: hip_side("side lying hip abduction", g, False)),
    (r"alternating arm ups", "arm_ups", None),
    (r"spell caster", "spell", lambda n, g: pat("abs", [F(100, 118, O(16, 38, 1), FLEG, O(-34, 34, -1), turn=20), F(100, 118, O(-34, 34, -1), FLEG, O(16, 38, 1), turn=-20)], dur=2.2)),
    (r"march sit", "wall_march", None),
    (r"weighted kneeling step", "kneel_swing", lambda n, g: pat("shoulders", [S(88, 146, 4, A(-24, -20), A(0, -88)), S(92, 144, 2, A(90, 94), P(122, 176), None, A(-4, -88))], dur=2.6)),
    (r"ankle circles", "ankle", lambda n, g: pat("calves", [S(92, 115, 0, P(130, 98, -1), A(22, 0), None, STAND), S(92, 115, 0, P(130, 98, -1), A(22, 24), None, STAND)], "M134 94V180", dur=1.8)),
    (r"^around the worlds", "bench_fly", lambda n, g: pat("chest", [F(100, 118, A(a, a), A(14, 0)) for a in (10, 60, 120, 168, 120, 60)], "M84 58H116V132H84Z", cycle=True, dur=5, top=True, angle="flat")),
    (r"^alternating deltoid raise", "front_side_raise", lambda n, g: pat("shoulders", [F(100, 116, A(8, 6), FLEG), F(100, 116, O(-2, 8, -1), FLEG), F(100, 116, A(8, 6), FLEG), F(100, 116, A(88, 88), FLEG)], cycle=True, dur=5, note="front, then side")),
    (r"band good morning \(pull through", "good_morning", lambda n, g: pat("hams", [S(92, 115, 0, O(8, -2, -1), STAND), S(72, 120, 74, O(8, 4, -1), STAND)], anchor=(22, 168))),
    (r"bosu ball cable crunch", "crunch", lambda n, g: pat("abs", [S(104, 146, -76, A(96, 98), P(142, 176)), S(104, 146, -40, A(84, 86), P(142, 176))], balls=[(88, 166, 14)], anchor=(18, 168), note="then bend to each side")),
    (r"^cable russian twists$", "ball_twist", lambda n, g: pat("abs", [F(100, 118, O(-13, 2, 0.4), A(14, 0)), F(100, 118, O(30, 6, 1), A(14, 0), O(-42, 8, -1), turn=30)], balls=[(100, 88, 30)], top=True, anchor=(24, 74))),
    (r"^cable rear delt fly", "rear_fly", lambda n, g: fbuild(fpos("standing"), [O(-24, -4, 1), A(92, 96)], "shoulders", n, anchor=(100, 34), twin=-1)),
    (r"^cable one arm tricep ext", "pushdown", triceps),
    (r"chain handle", "lying_triceps", lambda n, g: {**build(LYING, [A(186, 180), A(192, 288)], "triceps", n), "note": "with chains"}),
    (r"chair lower back", "side_reach", lambda n, g: pat("lowback", [F(100, 142, A(172, 176), FSIT, A(16, 10)), F(100, 142, A(176, 200), FSIT, A(16, 10), lean=-28)], FSEAT, dur=4.5)),
    (r"^dumbbell raise$", "upright_row", lambda n, g: fbuild(fpos("standing"), [A(8, 6), A(100, -4)], "shoulders", n)),
    (r"double leg butt kick", "butt_kick", runs),
    (r"single leg butt kick", "butt_kick", lambda n, g: pat("quads", [S(92, 118, 6, A(-30, 40), STAND, A(40, 110), A(92, 8)), S(92, 96, 0, A(40, 110), A(-8, -160), A(-30, 40), A(92, 8))], dur=1.4)),
    (r"^lying one-arm lateral", "rear_fly", lambda n, g: rear_delt("lying one arm rear lateral raise", g)),
    (r"middle back stretch", "twist", lambda n, g: pat("back", [F(100, 116, O(6, 40, 1), FLEG, turn=0), F(100, 116, O(6, 40, 1), FLEG, turn=55)], dur=4.5)),
    (r"monster walk", "band_walk", carries),
    (r"^quick leap", "box_jump", lambda n, g: pat("quads", [S(52, 144, 34, A(-40, -30), P(66, 176)), S(126, 124, 30, A(40, 60), P(134, 156)), S(132, 92, 0, A(140, 160), A(0, -6))], "M112 164H164V180H112Z", dur=2.6)),
    (r"^return push", "throw", lambda n, g: throws("chest push", g)),
    (r"spinal stretch", "twist", lambda n, g: pat("back", [F(100, 142, O(8, -12, 1), FSIT, turn=0), F(100, 142, O(8, -12, 1), FSIT, turn=60)], FSEAT, dur=4.5, note="hands behind the head")),
    (r"standing gastrocnemius", "calf_step", lambda n, g: pat("calves", [S(88, 115, 4, A(20, 30), P(134, 150, 0.1), None, P(88, 176)), S(84, 118, 58, P(142, 146, -1), P(134, 150, 0.1), None, P(88, 176))], "M120 160H154M138 160V180", dur=4.5)),
    (r"standing pelvic tilt", "pelvic_tilt", None), (r"balance board", "balance", calves),
    (r"^rack delivery", "rack", lambda n, g: pat("shoulders", [F(100, 116, A(88, 4), FLEG), F(100, 116, O(6, 0, 1), FLEG)], dur=2.4)),
    (r"^straight raises on incline", "front_raise", lambda n, g: build(PRONE_INCLINE, [A(0, 0), A(118, 120)], "shoulders", n)),
    (r"incline shoulder raises?$", "lying_shrug", lambda n, g: pat("shoulders", [S(108, 138, -50, A(180, 180), P(134, 174)), S(108, 138, -40, A(180, 180), P(134, 174))], INCL, note=" | ".join(filter(None, ["Smith machine" if "smith" in n else "", "arms stay straight"])))),
    (r"flexor depresor", "roller_shoulder", lambda n, g: pat("shoulders", [S(92, 166, -10, P(64, 166, -1), P(150, 175, 0.1), None, A(120, 122) if "single leg" in n else None), S(92, 166, -30, P(40, 166, -1), P(150, 175, 0.1), None, A(120, 122) if "single leg" in n else None)], balls=[(54, 173, 7)], dur=3.4)),
    (r"roller reverse crunch", "roller_crunch", lambda n, g: pat("abs", [S(100, 157, -104, A(82, 92), A(176, 92)), S(100, 154, -112, A(82, 92), A(218, 130))], balls=[(98, 172, 8)])),
    (r"^elevator$", "hinge", lambda n, g: pat("lowback", [S(92, 115, 0, O(12, 14, -1), STAND), S(74, 120, 80, O(12, 14, -1), STAND)])),
    (r"barbell skier", "skier", lambda n, g: pat("shoulders", [S(72, 122, 52, A(4, 4), STAND), S(92, 113, 0, O(20, 4, 1), STAND)], dur=2)),
    (r"bodyweight kneeling triceps", "forearm_press", lambda n, g: pat("triceps", [S(76, 144, 66, P(136, 175, 1), A(-6, -88)), S(78, 148, 92, P(144, 175, -1), A(-2, -88))])),
    (r"close.?grip (dumbbell|ez-bar) press|dumbbell close.?grip press", "bench_press", lambda n, g: press_flat("lying " + n, g)),
    (r"dumbbell tricep extension -pron|one arm (pronated|supinated) dumbbell tri", "lying_triceps", lambda n, g: triceps("lying " + n, g)),
    (r"^(barbell|dumbbell) shoulder press$|^smith machine overhead shoulder", "shoulder_press", lambda n, g: press_up("seated " + n, g)),
    (r"kettlebell arnold", "overhead_press", press_up),
    (r"^kettlebell seated press", "shoulder_press", lambda n, g: fbuild(dict(hx=100, hy=162, leg=A(74, 82), scene=[], balls=[]), [O(14, -4, 1), O(3, -45, 1)], "shoulders", n, sides="one", rest=A(24, 20), note="sit on the floor, legs apart")),
    (r"^external rotation$", "rotator", lambda n, g: {**rotators("lying external rotation", g), "pose": "side", "note": "lying on the side"}),
    (r"^hamstring stretch$", "hamstring_stretch", lambda n, g: pat("hams", [S(92, 170, -90, A(88, 100), A(120, 100), None, A(90, 90)), S(92, 170, -90, O(38, -24, -1), A(176, 176), None, A(90, 90))], dur=4.5, note="use a strap around the foot")),
    (r"^quad stretch$", "quad_stretch", lambda n, g: pat("quads", [S(98, 166, -90, A(80, 90), A(90, 90)), S(98, 166, -90, A(88, 100), A(84, 232))], dur=4.5, pose="side", note="lying on the side, strap on the foot")),
    (r"^toe touchers", "toe_reach", lambda n, g: pat("abs", [S(98, 170, -90, A(88, 90), A(180, 180)), S(98, 170, -58, A(128, 126), A(180, 180))])),
    (r"^upright cable row", "upright_row", upright),
    (r"^wind sprints", "wind_sprint", lambda n, g: pat("abs", [S(98, 114, 0, P(98, 27, 1), A(0, -6)), S(98, 114, 0, P(98, 27, 1), A(98, 10), None, A(0, -6)), S(98, 114, 0, P(98, 27, 1), A(0, -6)), S(98, 114, 0, P(98, 27, 1), A(0, -6), None, A(98, 10))], BAR_TOP, cycle=True, dur=1.6)),
    (r"^weighted ball side bend", "ball_side", lambda n, g: pat("abs", [F(100, 130, O(-10, -4, 1), A(-46, -48), None, A(52, 54), lean=98), F(100, 130, O(-10, -4, 1), A(-46, -48), None, A(52, 54), lean=56)], balls=[(112, 158, 22)], shared=True, note="lie sideways on the ball")),
    (r"tricep side stretch", "cross_body", misc("cross_body")),
    (r"^upper back stretch", "upper_back", lambda n, g: pat("back", [S(92, 115, 0, A(70, 74), STAND), S(92, 116, 14, A(86, 88), STAND, nod=30)], dur=4.5)),
    (r"^dancer", "seated_twist", lambda n, g: pat("lowback", [S(76, 168, 0, A(10, 30), A(90, 90), None, P(112, 174, 1)), S(76, 168, -4, P(108, 150, -1), A(90, 90), P(52, 176, -1), P(112, 174, 1))], dur=4.5, note="turn towards the bent knee")),
    (r"^wrist circles", "wrist", lambda n, g: pat("forearms", [F(100, 116, A(90, 84), FLEG), F(100, 116, A(90, 98), FLEG)], dur=1.6)),
    (r"lever kneeling twist", "twist", lambda n, g: {**twist(n, g), "scene": [], "keys": [{**k, "hy": 146, "leg": A(8, 184), "leg2": A(8, 184)} for k in twist(n, g)["keys"]]}),
    (r"^torso rotation", "twist", lambda n, g: pat("abs", [F(100, 116, O(22, 4, 1), FLEG, O(-44, 4, -1), turn=30), F(100, 116, O(-44, 4, -1), FLEG, O(22, 4, 1), turn=-30)], gear="ball", shared=True, dur=2.8)),
    (r"^weighted sit-ups - with bands", "sit_up", lambda n, g: situp("decline sit-up", g)),
]


# ---------------------------------------------------------------- one-off movements
_quad = lambda *a: P(124, 176, -1)
CUSTOM = [
    # rule, coaching text, movement
    (r"crab twist", "lying_twist", lambda n, g: twist("crab", g)),
    (r"speed band overhead", "overhead_triceps", triceps),
    (r"concentration extension", "kickback", lambda n, g: curl(n, g)),
    (r"pass through", "lunge", throws), (r"hook|heavy bag", "punch", lambda n, g: pat("full", [F(100, 118, O(-4, -4, 1), A(10, 4), O(-4, -4, 1)), F(100, 118, O(-4, -4, 1), A(10, 4), A(84, 100), turn=20), F(100, 118, O(-4, -4, 1), A(10, 4), O(-34, 0, 1), turn=-20, lean=4)], dur=1.6) if "hook" in n else pat("chest", [S(88, 122, 8, O(14, 4, -1), P(106, 176), A(0, 6), P(64, 174)), S(98, 118, 16, A(88, 92), P(110, 176), A(0, 6), P(64, 174))], "M150 40V130", dur=1.8, single=True)),
    (r"rack delivery", "olympic", lambda n, g: olympic("muscle clean from blocks", g)),
    (r"sumo high pull", "high_pull", lambda n, g: pat("back", [F(100, 146, O(-13, 46, 1), P(130, 176, 1), None, P(70, 176, 1), short=0.75), F(100, 117, O(-10, 8, -1), P(126, 176, 0.3), None, P(74, 176, 0.3))], elbows_up=True, shared=True, dur=2.4)),
    (r"stone|keg|circus|tire flip|sandbag load|log lift", "strongman", olympic),
    (r"prone lower body rotation", "leg_kickback", lambda n, g: pat("abs", [S(92, 138, 84, P(138, 176, 1), P(34, 144, 0.05), None, A(-94, -96)), S(92, 138, 84, P(138, 176, 1), P(34, 144, 0.05), None, A(-40, -70))], balls=[(36, 162, 17)])),
    (r"kick out sit", "kick_out", lambda n, g: pat("full", [S(84, 142, 66, P(126, 176, -1), P(98, 176), None, P(60, 174)), S(92, 156, -10, P(70, 176, -1), A(88, 90), O(20, 0, 1), P(118, 176))], dur=2)),
    (r"one handed hang", "hang", lambda n, g: pat("back", [F(100, 114, P(106, 27, 1), A(6, 2), A(10, 8)), F(100, 114, P(106, 27, 1), A(4, 4), A(12, 10))], BAR_TOP, dur=4, single=True)),
    (r"turkish.*lunge", "get_up", held("get_up", single=True)),
    (r"turkish", "get_up", lambda n, g: pat("full", [S(94, 170, -88, A(180, 180), P(130, 176), A(-60, -70), P(150, 174, 0.05)), S(94, 168, -28, A(180, 180), P(130, 176), P(50, 176, -1), P(122, 176)), S(78, 154, 14, A(180, 180), P(100, 176), A(40, 60), P(94, 176)), S(92, 115, 0, A(180, 180), STAND)], dur=6, single=True)),
    (r"jack burpee", "burpee", lambda n, g: {**PATTERNS["burpee"], "note": "finish with a jumping jack"}),
    (r"reverse flyes with external|rotation reverse fly", "rear_fly", lambda n, g: pat("shoulders", [F(100, 118, A(4, 0), FLEG, short=0.4), F(100, 118, A(84, 88), FLEG, short=0.4), F(100, 118, A(84, 176), FLEG, short=0.4)], dur=4)),
    (r"rocket jump", "jump", lambda n, g: pat("quads", [S(78, 136, 24, A(-10, 10), STAND), S(92, 92, 0, A(176, 180), A(0, -4))], dur=1.5)),
    (r"frog hops", "jump", lambda n, g: pat("quads", [S(56, 154, 38, A(30, 20), P(74, 176)), S(98, 126, 30, A(60, 70), A(60, -50)), S(136, 154, 38, A(30, 20), P(154, 176))], dur=2)),
    (r"clasped circular", "toe_touch", lambda n, g: pat("hams", [F(100, 116, O(-13, -42, 0.3), P(122, 176, 0.05), None, P(78, 176, 0.05)), F(100, 120, O(10, 44, 1), P(122, 176, 0.05), O(-34, 44, -1), P(78, 176, 0.05), short=0.5), F(100, 116, O(-13, -42, 0.3), P(122, 176, 0.05), None, P(78, 176, 0.05)), F(100, 120, O(-34, 44, -1), P(122, 176, 0.05), O(10, 44, 1), P(78, 176, 0.05), short=0.5)], cycle=True, dur=5)),
    (r"arms apart circular", "toe_touch", lambda n, g: pat("hams", [F(100, 116, A(88, 90), P(122, 176, 0.05), None, P(78, 176, 0.05)), F(100, 120, O(-44, 40, -1), P(122, 176, 0.05), A(150, 150), P(78, 176, 0.05), short=0.5), F(100, 116, A(88, 90), P(122, 176, 0.05), None, P(78, 176, 0.05)), F(100, 120, A(150, 150), P(122, 176, 0.05), O(-44, 40, -1), P(78, 176, 0.05), short=0.5)], cycle=True, dur=5)),
    (r"clock push", "push_up", lambda n, g: pat("chest", [S(92, 146, 68, P(138, 176, 1), P(34, 174, 0.05)), S(90, 160, 84, P(138, 176, 1), P(32, 174, 0.05)), S(98, 146, 68, P(150, 176, 1), P(38, 174, 0.05), P(122, 176, 1)), S(94, 160, 84, P(150, 176, 1), P(36, 174, 0.05), P(122, 176, 1))], cycle=True, dur=5)),
    (r"side push-?up", "push_up", lambda n, g: pat("triceps", [S(100, 164, -86, P(62, 176, -1), A(80, 60), O(16, 4, -1)), S(100, 162, -58, P(56, 176, -1), A(80, 60), O(16, 4, -1))], single=True)),
    (r"halo with overhead extension", "overhead_triceps", lambda n, g: pat("triceps", [F(100, 116, O(-13, 4, 1), FLEG), F(100, 116, O(10, -22, 1), FLEG, O(-36, -22, 1)), F(100, 116, O(-13, -44, 1), FLEG)], dur=4, shared=True)),
    (r"halo", "halo", lambda n, g: pat("shoulders", [F(100, 116, O(-13, 4, 1), FLEG), F(100, 116, O(6, -22, 1), FLEG, O(-34, -22, 1)), F(100, 116, O(-13, -30, 1), FLEG), F(100, 116, O(-34, -22, 1), FLEG, O(6, -22, 1))], cycle=True, dur=4, shared=True)),
    (r"iron cross$|crucifix", "iron_cross", lambda n, g: pat("shoulders", [F(100, 116, A(90, 90), FLEG), F(100, 116, A(88, 90), FLEG)], dur=5) if "crucifix" in n else pat("shoulders", [F(100, 116, A(90, 90), FLEG), F(100, 116, O(-10, 10, 1), FLEG)], anchor=(100, 60), twin=1)),
    (r"pallof press with rotation|judo flip|twisting pull|spell caster", "woodchop", lambda n, g: pat("abs", [F(100, 116, O(24, 4 if "spell" not in n else -10, 1), FLEG, O(-40, 8, -1)), F(100, 120, O(-44, 20, -1), FLEG, O(20, 34, 1))], anchor=(174, 74 if "judo" not in n else 26), dur=2.6)),
    (r"vertical pallof", "pallof", lambda n, g: pat("abs", [S(92, 115, 0, O(14, 8, -1), STAND), S(92, 115, 0, A(174, 180), STAND)], anchor=(30, 90))),
    (r"pallof", "pallof", lambda n, g: pat("abs", [F(100, 116, O(-13, 8, 1), FLEG), F(100, 116, O(-13, 1, 0.4), FLEG)], anchor=(174, 74), pressout=True)),
    (r"cable standing lift|standing cable lift", "woodchop", lambda n, g: pat("abs", [F(100, 120, O(24, 38, 1), FLEG, O(-12, 44, -1)), F(100, 116, O(-40, -20, -1), FLEG, O(20, -36, 1))], anchor=(174, 172), dur=2.6)),
    (r"bent press|side press\b.*bent", "bent_press", lambda n, g: pat("shoulders", [F(100, 116, O(10, 0, 1), P(116, 176, 0.05), A(6, 4), P(82, 176, 0.05)), F(106, 120, A(150, 150), P(118, 176, 0.05), A(-40, -40), P(78, 176, 0.05), lean=-50), F(100, 116, A(176, 180), P(116, 176, 0.05), A(6, 4), P(82, 176, 0.05))], single=True, dur=4.5)),
    (r"anti.?gravity", "overhead_press", lambda n, g: build(PRONE_INCLINE, [O(10, 4, 1), A(132, 134)], "shoulders", n)),
    (r"barbell skier", "front_raise", lambda n, g: build(BENT, [A(-4, -4), A(-60, -62)], "shoulders", n)),
    (r"pirate ship", "side_bend", lambda n, g: pat("shoulders", [F(100, 116, O(-34, 40, -1), FLEG, O(6, 44, 1)), F(100, 116, O(6, 44, 1), FLEG, O(-34, 40, -1))], dur=2, shared=True)),
    (r"pirate supper", "squat", lambda n, g: pat("full", [S(92, 115, 0, O(14, 10, -1), A(96, 4), None, STAND), S(92, 115, 0, O(14, 10, -1), STAND, None, A(96, 4))], dur=2.6)),
    (r"weighted round arm|standing around world", "arm_circles", lambda n, g: pat("shoulders", [F(100, 116, A(a, a), FLEG) for a in (8, 60, 120, 172, 120, 60)], cycle=True, dur=4)),
    (r"forward drag with press", "push_sled", lambda n, g: pat("full", [S(86, 122, 36, A(-60, -70), A(60, -10), None, A(-30, -44)), S(96, 118, 16, A(86, 90), A(-30, -44), None, A(50, -6))], dur=2)),
    (r"single-arm linear jammer|landmine linear jammer", "overhead_press", lambda n, g: build(Pos(92, 118, 10, P(108, 176), leg2=P(66, 174), rest=A(-10, 20)), [O(14, 2, -1), A(128, 130)], "shoulders", n)),
    (r"return push|stalder press", "overhead_press", lambda n, g: pat("shoulders", [S(92, 146, 30, P(112, 176, 1), A(80, 82)), S(98, 116, 120, P(110, 176, 1), A(140, 140)), S(100, 88, 180, P(100, 176, 1), A(180, 180))], dur=4) if "stalder" in n else throws("chest push", g)),
    (r"heavy bag thrust#", "throw", lambda n, g: pat("chest", [S(88, 122, 8, O(14, 4, -1), P(106, 176), A(0, 6), P(64, 174)), S(98, 118, 16, A(88, 92), P(110, 176), A(0, 6), P(64, 174))], "M150 40V130", dur=1.8, single=True)),
    (r"isometric wipers", "push_up", lambda n, g: pat("chest", [S(84, 150, 76, P(138, 176, 1), P(28, 174, 0.05)), S(94, 158, 84, P(138, 176, 1), P(36, 174, 0.05))], dur=2.6)),
    (r"leg-over floor press", "bench_press", lambda n, g: pat("chest", [S(104, 170, -90, O(4, -45, -1), P(138, 176), A(84, 90), A(120, 40)), S(104, 170, -90, O(9, -14, -1), P(138, 176), A(84, 90), A(120, 40))], single=True)),
    (r"drop push", "push_up", pushup),
    (r"lateral bent-over", "rear_fly", lambda n, g: rear_delt("bent over one arm rear lateral cable", g)),
    (r"rear drive", "kickback", triceps), (r"lying one arm deltoid rear", "rear_fly", lambda n, g: rear_delt("lying one arm rear lateral raise", g)),
    (r"standing archer", "pull_apart", lambda n, g: pat("back", [F(100, 116, A(88, 90), FLEG, O(-14, 2, -1)), F(100, 116, A(88, 90), FLEG, O(20, 0, 1))])),
    (r"exercise ball hip flexor", "hip_flexor", lambda n, g: {**PATTERNS["hip_flexor"], "balls": [(92, 163, 17)]}),
    (r"alternating arm ups", "back_extension", lambda n, g: pat("back", [S(88, 142, 84, P(136, 176, 1), P(40, 174, 0.1), P(136, 176, 1)), S(88, 142, 80, A(100, 104), P(40, 174, 0.1), P(136, 176, 1)), S(88, 142, 84, P(136, 176, 1), P(40, 174, 0.1), P(136, 176, 1)), S(88, 142, 80, P(136, 176, 1), P(40, 174, 0.1), A(100, 104))], balls=[(100, 162, 20)], cycle=True, dur=4)),
    (r"^elevator$", "back_extension", lambda n, g: back_ext("hyperextension", g)),
    (r"push and pull", "inverted_row", misc("inverted_row")), (r"skin the cat", "pull_up", pullup),
    (r"upright barbell row", "upright_row", upright),
    (r"kick out sit#", "bicycle", lambda n, g: pat("full", [S(84, 142, 66, P(126, 176, -1), P(98, 176), None, P(60, 174)), S(92, 156, -10, P(70, 176, -1), A(88, 90), O(20, 0, 1), P(118, 176))], dur=2)),
    (r"wall drill", "high_knees", lambda n, g: pat("quads", [S(84, 126, 34, P(150, 84, -1), A(96, 10), None, P(48, 174, 0.05)), S(84, 126, 34, P(150, 84, -1), P(48, 174, 0.05), None, A(96, 10))], "M156 30V180", dur=1.2)),
    (r"moving claw", "high_knees", lambda n, g: pat("hams", [S(94, 115, 0, HANG, A(96, 10), P(130, 92, -1), P(94, 176)), S(94, 115, 0, HANG, A(40, 30), P(130, 92, -1), P(94, 176)), S(94, 115, 0, HANG, A(-10, -90), P(130, 92, -1), P(94, 176))], "M134 60V180", cycle=True, dur=1.8)),
    (r"platform slide", "leg_curl", lambda n, g: pat("hams", [S(92, 115, 4, A(20, 40), STAND, None, P(92, 176)), S(80, 134, 20, A(40, 60), STAND, None, P(40, 174, 0.1))])),
    (r"manual hamstring|assisted prone hamstring", "leg_curl", lambda n, g: {**PATTERNS["leg_curl"], "pad": None}),
    (r"sit squats", "squat", lambda n, g: PATTERNS["squat"]), (r"^quads$", "squat", squat), (r"looking at ceiling", "quad_stretch", lambda n, g: pat("quads", [S(80, 150, -10, A(0, 6), A(30, -88)), S(88, 146, -30, A(-20, -10), A(6, -88))], dur=4.5)),
    (r"half locust", "superman", lambda n, g: pat("quads", [S(92, 170, 90, A(90, 90), A(-90, -90)), S(92, 170, 80, A(100, 104), A(-90, -90), None, A(-112, -114))])),
    (r"rear leg raises", "leg_kickback", misc("leg_kickback")), (r"side leg raises", "hip_abduction", lambda n, g: hip_side("side leg raise", g, False)),
    (r"hug a ball|ball hug", "childs_pose", lambda n, g: pat("back", [S(66, 150, 60, A(60, 30), A(20, -88)), S(68, 150, 72, A(50, 20), A(20, -88))], balls=[(108, 152, 26)], dur=5)),
    (r"knee circles|circles knee", "leg_swing", lambda n, g: pat("quads", [S(90, 122, 24, P(108, 144, -1), STAND), S(82, 128, 26, P(108, 146, -1), STAND), S(84, 118, 26, P(104, 144, -1), STAND)], cycle=True, dur=3)),
    (r"hip circles \(prone|standing hip circles", "leg_swing", lambda n, g: pat("glutes", [F(100, 116, O(-6, 26, 1), O(18, 30, 1), None, A(4, 2)), F(97, 116, O(-6, 26, 1), O(38, 20, 1), None, A(4, 2)), F(97, 116, O(-6, 26, 1), O(30, 46, 1), None, A(4, 2))], cycle=True, dur=3) if "prone" not in n else pat("glutes", [S(78, 136, 78, P(126, 176, -1), A(10, -80), None, A(4, -86)), S(78, 136, 78, P(126, 176, -1), A(-60, -120), None, A(4, -86)), S(78, 136, 78, P(126, 176, -1), A(-90, -170), None, A(4, -86))], cycle=True, dur=3)),
    (r"ankle circles", "wrist", lambda n, g: pat("calves", [S(82, 140, 0, A(30, 60), A(88, 60), None, P(110, 176)), S(82, 140, 0, A(30, 60), A(88, 78), None, P(110, 176))], SEAT, dur=1.8)),
    (r"elbow circles|shoulder circles", "arm_circles", lambda n, g: pat("shoulders", [F(100, 116, A(a, a + 150 if a < 100 else a + 170), FLEG) for a in (30, 80, 130, 80)], cycle=True, dur=3)),
    (r"^elbows back", "chest_stretch", lambda n, g: pat("chest", [F(100, 116, O(-6, 24, 1), FLEG), F(100, 116, O(2, 22, 1), FLEG)], dur=4)),
    (r"^shoulder raise", "shrug", shrug), (r"seated front deltoid|back pec stretch", "chest_stretch", lambda n, g: pat("shoulders", [S(84, 164, -4, A(-20, -20), P(134, 176)), S(92, 164, -24, P(46, 176, -1), P(138, 176))], dur=4.5)),
    (r"upper back-leg grab", "toe_touch", lambda n, g: pat("back", [S(82, 140, 20, A(30, 20), P(110, 176)), S(82, 140, 74, P(104, 160, -1), P(110, 176), nod=14)], SEAT, dur=4.5)),
    (r"upward stretch|^overhead stretch|seated overhead stretch|overhead lat", "side_reach", lambda n, g: pat("back", [F(100, 142 if "seated" in n else 116, O(6, -20, 1), FSIT if "seated" in n else FLEG), F(100, 142 if "seated" in n else 114, O(-13, -46, 0.3), FSIT if "seated" in n else FLEG)], [FSEAT] if "seated" in n else [], dur=4)),
    (r"chair upper body", "side_reach", lambda n, g: pat("back", [F(100, 142, O(-8, -8, 1), FSIT, turn=0), F(100, 142, O(-8, -8, 1), FSIT, turn=55, lean=6)], FSEAT, dur=4)),
    (r"chair lower back|seated lower back", "toe_touch", lambda n, g: pat("lowback", [S(82, 140, 6, A(20, 30), P(110, 176)), S(82, 140, 92, A(10, 4), P(110, 176), nod=20)], SEAT, dur=4.5)),
    (r"dancer", "lying_twist", lambda n, g: pat("lowback", [S(82, 140, 0, A(10, 30), P(110, 176)), S(82, 140, -4, P(70, 146, -1), P(110, 176), P(104, 140, -1), A(100, 0))], SEAT, dur=4.5)),
    (r"\(pyramid\)|^pyramid$", "childs_pose", lambda n, g: pat("back", [S(92, 138, 100, P(150, 172, -1), P(48, 174, 0.3)), S(96, 138, 108, P(170, 174, 0.1), P(52, 174, 0.3))], balls=[(106, 162, 20)], dur=5)),
    (r"middle back stretch", "cross_body", lambda n, g: pat("back", [F(100, 116, O(-8, 24, 1), FLEG, turn=0), F(100, 116, O(-8, 24, 1), FLEG, turn=55)], dur=4)),
    (r"lower back curl", "superman", lambda n, g: pat("lowback", [S(92, 170, 90, A(-70, -84), A(-90, -90)), S(92, 170, 64, A(-70, -84), A(-90, -90))])),
    (r"sphinx|upward facing|^cobra", "superman", lambda n, g: pat("abs", [S(84, 168, 88, P(122, 176, -1), A(-90, -90)), S(84, 168, 44 if "sphinx" not in n else 54, P(120, 176, -1) if "sphinx" not in n else A(0, 88), A(-90, -90))], dur=5)),
    (r"swimmer", "superman", lambda n, g: pat("lowback", [S(92, 168, 80, A(100, 100), A(-98, -100), None, A(-84, -84)), S(92, 168, 80, A(100, 100), A(-84, -84), None, A(-98, -100))], dur=0.9)),
    (r"downward facing balance", "leg_kickback", lambda n, g: pat("glutes", [S(88, 146, 68, P(134, 176, 1), P(34, 174, 0.05)), S(88, 146, 72, P(134, 176, 1), P(34, 174, 0.05), None, A(-120, -120))])),
    (r"leg raise with (lateral )?throw", "leg_raise", leg_raise), (r"high knee against wall", "high_knees", misc("high_knees")),
    (r"march sit", "squat", lambda n, g: pat("quads", [S(72, 142, 0, A(10, 30), P(100, 176)), S(72, 142, 0, A(10, 30), P(100, 176), None, A(120, 10))], "M58 30V180", dur=2)),
    (r"hip flexion", "high_knees", lambda n, g: pat("quads", [S(92, 115, 0, P(128, 96, -1), A(0, 0), None, P(92, 176)), S(92, 115, 0, P(128, 96, -1), A(100, 4), None, P(92, 176))], "M132 60V180", anchor=(24, 170), leg_cable=1)),
    (r"seated leg shoulder flexor|flexor depresor", "scap_push", lambda n, g: pat("back", [S(82, 140, 0, A(20, 16), P(110, 176), None, FAR_UP if "single leg" in n else None), S(82, 134, 0, A(14, 10), P(110, 174), None, FAR_UP if "single leg" in n else None)], SEAT)),
    (r"rear decline bridge", "glute_bridge", lambda n, g: hip_bridge("bridge legs on bench", g)), (r"hug kee?ns|hug knees|knee to chest", "pigeon", lambda n, g: pat("glutes", [S(94, 170, -90, A(84, 100), P(134, 176)), S(92, 168, -94, O(48, -22, -1), A(196, 90), None, P(134, 176) if "one" in n else None)], dur=4.5)),
    (r"front leg raises", "leg_swing", misc("leg_swing")), (r"\btate|elbow press", "lying_triceps", triceps), (r"dumbbell scott press", "shoulder_press", lambda n, g: press_up("seated arnold press", g)),
    (r"seated chest press", "chest_press", lambda n, g: press_forward("seated " + n, g)), (r"two toe touch", "toe_touch", misc("toe_touch")),
    (r"toe touch", "toe_touch", lambda n, g: pat("hams", [F(100, 116, A(88, 90), P(122, 176, 0.05), None, P(78, 176, 0.05)), F(100, 120, O(-44, 40, -1), P(122, 176, 0.05), A(150, 150), P(78, 176, 0.05), short=0.5)], dur=2.6) if has(n, "circular|side") else PATTERNS["toe_touch"]),
    (r"sled overhead backward walk", "walk", lambda n, g: {**PATTERNS["walk"], "keys": [{**k, "arm": A(176, 180), "arm2": A(176, 180)} for k in reversed(PATTERNS["walk"]["keys"])]}),
    (r"backward drag", "push_sled", lambda n, g: pat("quads", [S(96, 128, -26, A(70, 74), P(120, 176), None, P(84, 176)), S(92, 128, -26, A(70, 74), P(96, 176), None, P(112, 176))], "M156 180H186M160 176V150", dur=1.6)),
    (r"bear crawl sled", "push_sled", lambda n, g: {**PATTERNS["bear_crawl"], "scene": ["M14 178H40M40 172L70 134"]}),
    (r"sled drag", "push_sled", lambda n, g: pat("quads", [S(100, 122, 30, A(-30, 40), A(60, -10), A(30, 110), A(-36, -44)), S(100, 122, 30, A(30, 110), A(-36, -44), A(-30, 40), A(60, -10))], "M16 178H46M46 170L92 100", dur=1.2)),
    (r"incline treadmill", "walk", lambda n, g: {**PATTERNS["walk"], "scene": ["M36 184L160 170M160 170L168 80M168 80H152"]}), (r"treadmill", "walk", lambda n, g: runs(n, g) if has(n, "run|jog") else {**PATTERNS["walk"], "scene": ["M40 180H156M156 176L166 84M166 84H150"]}),
    (r"hands bike", "cycle", lambda n, g: pat("shoulders", [S(76, 140, 4, P(x, y, -1), P(106, 176), P(256 - x, 184 - y, -1)) for x, y in ((140, 92), (128, 104), (116, 92), (128, 80))], SEAT + "M128 92L140 180", cycle=True, dur=1.4)),
    (r"recumbent", "cycle", lambda n, g: pat("quads", [S(66, 146, -24, P(92, 130, -1), P(x, y), None, P(264 - x, 296 - y)) for x, y in ((144, 148), (132, 160), (120, 148), (132, 136))], "M50 158H84M66 158V180M52 154L38 96M132 148L150 180", cycle=True, dur=1.4)),
    (r"ski ergo", "straight_pulldown", lambda n, g: pat("back", [S(92, 115, 4, A(150, 158), STAND), S(82, 126, 46, A(-10, -6), STAND)], anchor=(150, 14), dur=1.6)),
    (r"battling|battle rope", "slam", lambda n, g: pat("full", [S(80, 134, 20, A(70, 110), P(98, 176), A(30, 60)), S(80, 134, 20, A(30, 60), P(98, 176), A(70, 110))], "M150 178H186", dur=0.7)),
    (r"sledge", "slam", lambda n, g: pat("full", [S(92, 115, -4, A(196, 230), STAND), S(76, 132, 46, A(30, 40), STAND)], "M112 178H156V164H112Z", dur=1.8, hammer=True)),
    (r"one.?arm.*slam", "slam", lambda n, g: pat("full", [S(92, 115, -4, A(170, 186), STAND, A(0, 6)), S(74, 136, 56, A(14, 10), STAND, A(-20, -10))], dur=1.8, single=True)),
    (r"power stairs", "strongman", lambda n, g: pat("full", [S(72, 138, 40, A(10, 6), P(84, 176)), S(92, 112, 0, A(10, 14), P(98, 166))], "M96 180V172H130V156H164V180", dur=2.2, heavy=True)), (r"standing calf raise.*stair", "calf_raise", lambda n, g: {**calves(n, g), "scene": ["M88 180V172H120V180"]}),
    (r"seated row.*crossover|crossover seated row", "row_seated", lambda n, g: row("cable seated row", g)), (r"cross-over lateral pulldown", "pulldown", lambda n, g: fbuild(fpos("seated"), [O(-34, -36, -1), O(18, -4, 1)], "back", n, anchor=(100, 14))),
    (r"straddle$|the straddle", "butterfly", lambda n, g: pat("inner", [F(100, 160, A(20, 30), A(76, 84)), F(100, 160, A(30, 40), A(80, 86), short=0.55)], dur=4.5)), (r"wide angle", "butterfly", lambda n, g: pat("inner", [F(100, 160, A(20, 30), A(76, 84)), F(100, 160, A(30, 40), A(80, 86), short=0.45)], dur=5)),
    (r"frog hops", "jump", lambda n, g: jumps("jump squat", g)), (r"rocking frog", "butterfly", lambda n, g: pat("inner", [S(72, 146, 74, P(118, 176, -1), A(20, -80)), S(60, 154, 78, P(112, 176, -1), A(40, -80))], dur=3)),
    (r"scissor kick", "leg_raise", lambda n, g: leg_raise("flutter kicks", g)), (r"standing pelvic tilt", "glute_bridge", lambda n, g: pat("abs", [S(94, 116, -4, O(-4, 26, -1), STAND), S(90, 116, 4, O(-4, 26, -1), STAND)], dur=3)),
    (r"one arm against wall", "chest_stretch", lambda n, g: pat("back", [S(92, 116, 0, P(140, 60, -1), STAND, A(0, 6)), S(84, 120, 14, P(140, 60, 0.2), STAND, A(0, 6))], "M146 20V180", dur=4.5)),
    (r"^adductor$", "foam_roll", lambda n, g: {**smr("quadriceps", g), "note": "roll the inner thigh"}),
    (r"^(?!.*(side|roller)).*lat stretch$", "childs_pose", lambda n, g: pat("back", [S(72, 146, 60, P(126, 140, -1), A(4, -88)), S(66, 148, 84, P(126, 140, 0.2), A(10, -88))], [] if "ball" in n else ["M112 148H150M130 148V180"], balls=[(130, 160, 20)] if "ball" in n else [], dur=5)),
    (r"^spine stretch|spinal stretch", "toe_touch", lambda n, g: pat("back", [S(76, 168, 0, A(80, 84), A(88, 90)), S(76, 168, 50, A(84, 88), A(88, 90), nod=24)], dur=4.5)), (r"tennis ball", "calf_raise", calves),
    (r"seated biceps$|standing biceps stretch|pectoralis major stretch|chest stretch on|chest stretch with|behind head chest|front of shoulder", "chest_stretch",
     lambda n, g: pat("biceps" if "bicep" in n else "chest", [S(84, 162, -6, P(60, 176, -1), P(132, 176)), S(96, 162, -20, P(44, 176, -1), P(142, 176))], dur=4.5) if "seated biceps" in n else pat("chest", [F(100, 116, O(-6, -8, 1), FLEG), F(100, 116, O(4, -10, 1), FLEG)], dur=4) if "behind head" in n else pat("chest", [S(98, 140, -86, A(180, 180), P(136, 176)), S(98, 142, -100, A(232, 240), P(136, 176))], balls=[(82, 160, 22)], dur=5) if "ball" in n else PATTERNS["chest_stretch"]),
    (r"dynamic chest", "arm_circles", lambda n, g: pat("chest", [F(100, 116, O(-10, 4, -1), FLEG), F(100, 116, A(92, 94), FLEG)], dur=1.8)), (r"dynamic back", "arm_circles", lambda n, g: pat("back", [S(92, 115, 0, A(20, 20), STAND), S(92, 115, 0, A(172, 176), STAND)], dur=2)),
    (r"round the world shoulder", "arm_circles", lambda n, g: pat("shoulders", [S(92, 115, 0, A(20, 20), STAND), S(92, 115, 0, A(180, 180), STAND), S(92, 115, 0, A(300, 300), STAND)], dur=4)),
    (r"crossover reverse lunge", "lunge", lambda n, g: squat("curtsey", "none")), (r"greatest stretch", "hip_flexor", lambda n, g: pat("quads", [S(80, 146, 56, P(118, 176, -1), P(116, 176), None, P(26, 174, 0.05)), S(80, 146, 50, P(118, 176, -1), P(116, 176), A(196, 190), P(26, 174, 0.05))], dur=4.5)),
    (r"runner", "hip_flexor", lambda n, g: pat("hams", [S(80, 146, 56, P(118, 176, -1), P(116, 176), None, P(26, 174, 0.05)), S(74, 126, 84, P(116, 176, -1), P(112, 176, 0.1), None, P(30, 174, 0.05))], dur=4.5)), (r"standing hip flexor", "hip_flexor", lambda n, g: pat("quads", [S(92, 120, 0, O(-4, 26, -1), P(112, 176), None, P(66, 174)), S(100, 128, -8, O(-4, 26, -1), P(116, 176), None, P(60, 172))], dur=4.5)),
    (r"leg.?up hamstring|big toe|lying hamstring|90/90 ham", "hamstring_stretch", lambda n, g: pat("hams", [S(92, 170, -90, A(88, 100), A(120, 60), None, A(90, 90)), S(92, 170, -90, O(40, -26, -1), A(176, 176), None, A(90, 90))], dur=4.5)), (r"chair leg extended", "hamstring_stretch", lambda n, g: pat("hams", [S(76, 140, 0, A(20, 30), P(134, 172, 0.1)), S(76, 140, 46, A(50, 60), P(134, 172, 0.1), nod=10)], SEAT, dur=4.5)),
    (r"ball seated hamstring|seated hamstring$", "hamstring_stretch", lambda n, g: pat("hams", [S(80, 140, 0, A(20, 30), P(138, 174, 0.1)), S(80, 140, 48, A(50, 60), P(138, 174, 0.1))], [] if "ball" in n else [SEAT], balls=[BALL_SEAT] if "ball" in n else [], dur=4.5)),
    (r"standing hamstring", "hamstring_stretch", lambda n, g: pat("hams", [S(88, 115, 4, A(20, 30), P(134, 150, 0.1), None, P(88, 176)), S(84, 116, 56, A(60, 66), P(134, 150, 0.1), None, P(88, 176))], "M120 160H154M138 160V180", dur=4.5)),
    (r"peroneals stretch|posterior tibialis|seated calf stretch|calf stretch with rope|assisted lying calves|seated hamstring and calf", "calf_stretch", lambda n, g: pat("calves", [S(66, 168, 6, A(60, 74), A(90, 90)), S(66, 168, 26, P(122, 160, -1), A(90, 90))], dur=4.5) if "lying" not in n else pat("calves", [S(92, 170, -90, A(86, 90), A(150, 160), None, P(134, 176)), S(92, 170, -90, A(86, 90), A(172, 176), None, P(134, 176))], dur=4.5)),
    (r"all fours quad|all fours squad", "quad_stretch", lambda n, g: pat("quads", [S(78, 136, 78, P(126, 176, -1), A(4, -86)), S(78, 136, 78, P(126, 176, -1), A(-60, -190), P(66, 104, 1), A(4, -86))], dur=4.5)),
    (r"prone lying quads|lying prone quad|prone rectus", "quad_stretch", lambda n, g: pat("quads", [S(92, 170, 90, A(90, 90), A(-90, -90)), S(92, 170, 88, A(90, 90), A(-92, -230))], dur=4.5)), (r"your side quad|lying \(side\) quads", "quad_stretch", lambda n, g: pat("quads", [S(98, 166, -90, A(80, 90), A(90, 90)), S(98, 166, -90, A(88, 100), A(84, 232))], dur=4.5)),
    (r"your-back quad", "quad_stretch", lambda n, g: pat("quads", [S(96, 128, -90, A(80, 90), A(80, 10)), S(96, 128, -90, A(80, 90), A(30, -60))], BENCH, dur=4.5)), (r"elevated quad", "quad_stretch", lambda n, g: pat("quads", [S(92, 116, 0, A(0, 6), A(-20, -80), None, P(92, 176)), S(96, 120, -6, A(0, 6), A(-14, -84), None, P(96, 176))], "M36 146H76M56 146V180", dur=4.5)),
    (r"side.?lying floor|lying side lat", "side_reach", lambda n, g: pat("back", [S(98, 148, -84, A(150, 150), P(156, 174, 0.05)), S(98, 148, -92, A(236, 252), P(156, 174, 0.05))], balls=[(70, 164, 16)], dur=4.5) if "ball" in n else pat("back", [S(98, 164, -90, A(150, 150), A(88, 90)), S(98, 164, -84, A(236, 246), A(88, 90))], dur=4.5)),
    (r"side lying (adductor|groin)", "butterfly", lambda n, g: pat("inner", [S(96, 166, -90, A(84, 100), A(90, 90), None, A(100, 60)), S(96, 166, -90, A(84, 140), A(90, 90), None, A(176, 176))], dur=4.5)),
    (r"bent leg groin", "butterfly", lambda n, g: pat("inner", [F(100, 116, A(20, 10), O(6, 40, 1)), F(100, 116, A(20, 10), O(-2, 30, 1.0))], top=True, dur=4)), (r"groin and back", "butterfly", lambda n, g: pat("inner", [F(100, 160, O(-6, 48, 1), O(-2, 12, -1)), F(100, 160, O(-6, 46, 1), O(-2, 12, -1), short=0.5)], dur=4.5)),
    (r"lying (glute|gluteus)|ankle on the knee", "pigeon", lambda n, g: pat("glutes", [S(94, 170, -90, A(84, 96), P(130, 176), None, A(140, 60)), S(94, 168, -92, O(44, -20, -1), A(170, 90), None, A(150, 40))], dur=4.5)), (r"seated (glute|piriformis)|it band|knee across", "pigeon", lambda n, g: pat("glutes", [S(80, 140, 0, A(20, 40), A(96, 20), None, P(108, 176)), S(80, 140, 34, A(40, 50), A(96, 20), None, P(108, 176))], SEAT, dur=4.5) if "seated" in n else pat("glutes", [F(100, 116, A(88, 90), A(4, 0)), F(100, 116, A(88, 90), O(-46, 14, 1), None, A(4, 0))], top=True, dur=4.5)),
    (r"iron cross", "lying_twist", held("lying_twist", top=True)), (r"torso rotation", "twist", lambda n, g: twist("standing twist", "barbell")),
    (r"head harness|plate neck", "neck", lambda n, g: pat("neck", [F(100, 142, A(8, 20), FSIT, nod=0), F(100, 142, A(8, 20), FSIT, nod=0, short=0.86)], FSEAT) if "harness" in n else pat("back", [S(98, 122, 90 if "down" in n else -90, O(8, 6, 1), A(-90, -90) if "down" in n else P(138, 174), nod=30 if "down" in n else -20), S(98, 122, 90 if "down" in n else -90, O(8, 6, 1), A(-90, -90) if "down" in n else P(138, 174), nod=-24 if "down" in n else 26)], BENCH.replace("112", "124"))),
    (r"chin to chest|front and back", "neck", lambda n, g: pat("back", [S(92, 115, 0, A(2, 6), STAND, nod=-14), S(92, 115, 0, A(2, 6), STAND, nod=44)], dur=4)),
    (r"forearm stretch", "wrist", lambda n, g: pat("forearms", [S(74, 146, 40, P(112, 176, 0.1), A(0, -88)), S(66, 148, 34, P(112, 176, 0.1), A(8, -88))], dur=4.5)), (r"side wrist pull", "wrist", lambda n, g: pat("forearms", [F(100, 116, A(60, 60), FLEG, O(20, 20, 1)), F(100, 116, O(-20, 24, 1), FLEG, O(-6, 24, 1))], dur=4)),
    (r"-smr|roller (back|hip|side)", "foam_roll", None),
    (r"soleus", "calf_stretch", lambda n, g: pat("calves", [S(96, 120, 4, P(144, 82, -1), P(112, 176), None, P(76, 176, 0.6)), S(100, 130, 8, P(144, 84, -1), P(118, 176), None, P(76, 176, 1))], "M150 40V180", dur=4.5)), (r"calf stretch elbows", "calf_stretch", lambda n, g: pat("calves", [S(96, 118, 10, A(120, 178), P(112, 176), None, P(66, 176, 0.05)), S(104, 124, 24, A(110, 178), P(118, 176), None, P(62, 176, 0.05))], "M142 40V180", dur=4.5)),
    (r"spider crawl", "bear_crawl", lambda n, g: pat("full", [S(84, 152, 78, P(136, 176, 1), P(110, 172), P(112, 176, 1), P(34, 174, 0.05)), S(84, 152, 78, P(112, 176, 1), P(34, 174, 0.05), P(136, 176, 1), P(110, 172))], dur=2)), (r"inchworm", "bear_crawl", lambda n, g: pat("full", [S(92, 116, 130, P(112, 176, 0.1), STAND), S(92, 130, 100, P(140, 176, 0.1), P(66, 174, 0.05)), S(92, 146, 68, P(138, 176, 1), P(34, 174, 0.05))], dur=5)),
    (r"^overhead triceps$|triceps stretch|tricep side", "triceps_stretch", lambda n, g: PATTERNS["triceps_stretch"] if "ball" not in n else {**PATTERNS["triceps_stretch"], "keys": [{**k, "hy": 142, "leg": FSIT, "leg2": FSIT} for k in PATTERNS["triceps_stretch"]["keys"]], "balls": [(100, 163, 18)]}),
    (r"seated side crunch", "side_bend", lambda n, g: pat("abs", [F(100, 142, O(8, -14, 1), FSIT, lean=-4), F(100, 142, O(8, -14, 1), FSIT, lean=26)], ["M160 20V180", FSEAT])),
    (r"step-up lunge", "step_up", lambda n, g: pat("quads", [S(92, 142, 4, A(2, 4), P(116, 176), None, P(60, 172)), S(78, 116, 8, A(2, 4), P(116, 150), None, P(74, 176)), S(112, 92, 2, A(2, 4), P(114, 150), None, A(40, -10))], "M98 158H150V180H98Z", dur=4)),
    (r"spider crawl push", "push_up", lambda n, g: pat("chest", [S(84, 150, 74, P(132, 176, 1), P(110, 172), None, P(34, 174, 0.05)), S(84, 162, 84, P(132, 176, 1), P(110, 172), None, P(32, 174, 0.05)), S(84, 150, 74, P(132, 176, 1), P(34, 174, 0.05), None, P(110, 172)), S(84, 162, 84, P(132, 176, 1), P(32, 174, 0.05), None, P(110, 172))], cycle=True, dur=4)),
    (r"back extension with rotation", "back_extension", lambda n, g: pat("lowback", [S(88, 142, 112, O(-4, -6, 1), P(40, 174, 0.1)), S(88, 138, 62, O(-4, -6, 1), P(40, 174, 0.1)), S(88, 138, 62, O(20, 12, 1), P(40, 174, 0.1), O(-10, -24, 1))], balls=[(100, 162, 20)], dur=4)),
    (r"fast skipping", "skip", lambda n, g: {**PATTERNS["skip"], "dur": 0.5}),
    (r"heel touch", "side_bend", lambda n, g: pat("abs", [F(100, 120, A(10, 4), O(8, 30, 1), lean=-14, short=0.9), F(100, 120, A(10, 4), O(8, 30, 1), lean=14, short=0.9)], top=True, dur=1.8)),
    (r"cocoon", "v_up", lambda n, g: pat("abs", [S(98, 172, -90, A(268, 270), A(90, 90)), S(98, 172, -44, A(80, 60), A(150, 40))])), (r"elbow.to.knee|cross.?body crunch", "bicycle", lambda n, g: pat("abs", [S(94, 170, -86, O(-6, -8, -1), P(130, 176), None, A(140, 30)), S(94, 170, -48, O(20, -6, -1), P(130, 176), O(-6, -8, -1), A(150, 20), nod=12)])),
    (r"cross body\)", "mountain_climber", lambda n, g: pat("abs", [S(88, 144, 70, P(134, 176, 1), P(118, 168, 1), None, P(32, 173, 0.1)), S(88, 144, 70, P(134, 176, 1), P(32, 173, 0.1), None, P(118, 168, 1))], dur=1.6)),
    (r"dumbbell burpee|jack burpee", "burpee", lambda n, g: PATTERNS["burpee"]), (r"bear crawl sled", "bear_crawl", misc("bear_crawl")),
    (r"star jump|jack jump|astride", "jumping_jack", lambda n, g: pat("full", [F(100, 138, O(-6, 34, 1), P(110, 176, 1), None, P(90, 176, 1)), F(100, 100, A(136, 140), A(34, 34))], dur=1.6) if "star" in n else PATTERNS["jumping_jack"] if "jack" in n else pat("quads", [F(100, 116, A(20, 40), A(3, 1)), F(100, 116, A(30, 60), A(26, 24))], dur=1)),
    (r"box skip", "skip", lambda n, g: pat("quads", [S(80, 114, 6, A(-40, 40), P(112, 150), A(50, 120), P(76, 176)), S(110, 84, 4, A(50, 120), P(112, 147), A(-40, 40), A(96, 0))], "M98 156H150V180H98Z", dur=1.8)),
    (r"y-raise|t-raise", "rear_fly", rear_delt), (r"gorilla|\bkipping|muscle.?up", "pull_up", pullup), (r"scapular pull", "hang", pullup), (r"hanging bar good", "good_morning", good_morning),
    (r"stomach vacuum", "breathing", lambda n, g: pat("abs", [S(92, 115, 0, O(-4, 26, -1), STAND), S(91, 116, 4, O(-2, 26, -1), STAND)], dur=5)), (r"kayak", "row_seated", lambda n, g: pat("back", [F(100, 142, O(20, -14, 1), FSIT, O(-30, 6, -1)), F(100, 142, O(-30, 6, -1), FSIT, O(20, -14, 1))], FSEAT, anchor=(100, 14), dur=2.4)),
    (r"jammer", "overhead_press", lambda n, g: PATTERNS["overhead_press"]), (r"wheel run", "run", runs),
]

# Names whose general wording points at the wrong family. Checked first, in order.
FIX = [
    (r"seated biceps curl", "curl_seated"), (r"plyo squat", "jump"), (r"chest-supported row", "row_supported"), (r"groiner", "side_lunge"), (r"smith.*shoulder press", "overhead_press"), (r"push.?up", "push_up"), (r"figure 8|between the legs", "swing"), (r"fast skipping", "skip"), (r"scaption|power partials", "lateral_raise"),
    (r"^overhead triceps$", None), (r"speed band overhead triceps", "overhead_triceps"), (r"chest push", "throw"), (r"scissors? jump", "jump"), (r"^air bike", "bicycle"), (r"rack delivery|sandbag load", "olympic"),
    (r"(jogging|running), treadmill", "run"), (r"glute bridge two legs", "glute_bridge"),
    (r"front (barbell )?squat|front chest squat|squat.*front", "squat"), (r"leg pull-?in|leg tucks|side jack", "v_up"), (r"cable iron cross", None),
    (r"behind neck press|(shoulder|military) press", "overhead_press"), (r"calf press", "leg_press"), (r"leg-hip raise", "leg_raise"),
    (r"(barbell )?sitted.*leg raise|seated.*leg raises?\b(?!d)", "leg_raise"), (r"single leg push-?off", "step_up"),
    (r"reverse hyper|hyperextension", "back_extension"), (r"bent.?over.*triceps|triceps.*bent.?over", "kickback"),
    (r"(one|single).?(arm|hand) (chin|pull.?ups?\b)|back lever|front lever|rope climb", "pull_up"), (r"^flag$|l-sit$|maltese|reverse plank", "plank"),
    (r"donkey calf", "calf_raise"), (r"pistol|one leg squat|single.?leg squat", "squat"), (r"(goblet|zercher|overhead|hack|jefferson|sumo|plie) squat", "squat"),
    (r"dumbbell lying rear|lying rear delt|rear delt(?!oid stretch)", "rear_fly"), (r"seated good.?morning", "good_morning"),
]

SMR = {"tibialis": ("calves", 0), "brachialis": ("biceps", 1), "calves": ("calves", 0), "foot": ("calves", 2), "hamstring": ("hams", 0), "iliotibial": ("quads", 3), "latissimus": ("back", 3), "lower back": ("lowback", 4), "neck": ("back", 5), "peroneals": ("calves", 3), "piriformis": ("glutes", 6), "quadriceps": ("quads", 7), "rhomboids": ("back", 4), "back": ("back", 4), "hip lat": ("glutes", 3), "hip": ("glutes", 6), "side lat": ("back", 3)}


def smr(n, g):
    muscle, kind = next((v for k, v in SMR.items() if k in n), ("hams", 0))
    roll = lambda x, y=172: [(x, y, 7)]
    if kind == 1:
        return pat(muscle, [S(84, 162, 4, A(70, 90), A(88, 90)), S(84, 162, 4, A(78, 90), A(88, 90))], balls=roll(118, 150), dur=3)
    if kind == 2:
        return pat(muscle, [S(82, 140, 0, A(20, 40), P(104, 168), None, P(114, 176)), S(82, 140, 0, A(20, 40), P(114, 168), None, P(114, 176))], SEAT, balls=roll(112, 175), dur=2.4)
    if kind == 3:
        x = {"back": 76, "glutes": 102, "quads": 118}.get(muscle, 142)
        return pat(muscle, [S(96, 158, -76, A(-30, -88), A(86, 88)), S(104, 158, -76, A(-10, -88), A(86, 88))], balls=roll(x), dur=3)
    if kind in (4, 5):
        x = {"lowback": 92, "back": 66}[muscle] if kind == 4 else 50
        return pat(muscle, [S(102, 156 if kind == 4 else 164, -82 if kind == 4 else -92, O(-4, -8, -1), P(136, 176)), S(110, 156 if kind == 4 else 164, -82 if kind == 4 else -92, O(-4, -8, -1), P(140, 176))], balls=roll(x, 170 if kind == 4 else 180), dur=3)
    if kind == 6:
        return pat(muscle, [S(96, 156, -30, P(62, 176, -1), P(130, 176), None, A(110, 20)), S(102, 156, -30, P(64, 176, -1), P(134, 176), None, A(110, 20))], balls=roll(98, 173), dur=3)
    if kind == 7:
        return pat(muscle, [S(88, 158, 80, A(0, 88), P(28, 170, 0.05)), S(96, 158, 80, A(-12, 88), P(36, 170, 0.05))], balls=roll(70, 173), dur=3)
    x = 134 if muscle == "calves" else 112
    return pat(muscle, [S(84, 158, -30, P(48, 176, -1), A(86, 88)), S(92, 158, -30, P(54, 176, -1), A(86, 88))], balls=roll(x, 173), dur=3)


FAMILY = {
    "bench_press": press_flat, "incline_press": press_incline, "decline_press": press_decline, "chest_press": press_forward, "overhead_press": press_up, "shoulder_press": lambda n, g: press_up(n if has(n, "standing") else n + " seated", g), "lateral_raise": lateral, "front_raise": front_raise,
    "rear_fly": rear_delt, "fly": fly, "bench_fly": fly, "curl": curl, "curl_seated": curl, "preacher_curl": curl, "wrist_curl": wrist, "overhead_triceps": triceps, "lying_triceps": triceps, "pushdown": triceps, "kickback": triceps, "row_bent": row, "row_seated": row, "row_one_arm": row, "row_supported": row,
    "inverted_row": row, "pulldown": pulldown, "straight_pulldown": pulldown, "pull_up": pullup, "pullover": pullover, "shrug": shrug, "upright_row": upright, "dip": dips, "bench_dip": dips, "push_up": pushup, "handstand_push_up": pushup, "scap_push": pushup, "squat": squat, "leg_press": leg_press, "lunge": lunge, "side_lunge": lunge, "step_up": stepup,
    "deadlift": deadlift, "rdl": rdl, "good_morning": good_morning, "calf_raise": calves, "calf_seated": calves, "glute_bridge": hip_bridge, "hip_thrust": hip_bridge, "crunch": crunch, "sit_up": situp, "leg_raise": leg_raise, "hanging_leg_raise": leg_raise, "v_up": tuck, "kneeling_crunch": cable_crunch, "twist": twist, "side_bend": side_bend, "back_extension": back_ext,
    "leg_curl": leg_curls, "leg_extension": leg_ext, "hip_abduction": lambda n, g: hip_side(n, g, False), "hip_adduction": lambda n, g: hip_side(n, g, True), "leg_kickback": kick_back, "olympic": olympic, "swing": swings, "throw": throws, "jump": jumps, "box_jump": boxjump, "rollout": rollouts, "rotator": rotators, "plank": planks, "side_plank": planks, "run": runs, "carry": carries, "foam_roll": smr,
}


def position_of(made):
    """Body position in the first frame of a drawing: stand, bent, sit, kneel, back, recline, prone, all4, side."""
    if made.get("pose"):
        return made["pose"]
    k = made["keys"][0]
    lean, low, leg = k["lean"], k["hy"] >= 135, k["leg"]
    if k["view"] == "F":
        if made.get("top"):
            return "back"
        return "bent" if k.get("short", 1) < 0.8 else "kneel" if leg == A(8, 184) else "sit" if low else "stand"
    if lean <= -60:
        return "back"
    if lean < -30:
        return "recline"
    if lean >= 62 and (low or lean >= 80):
        return "prone" if leg[0] == "a" and abs(leg[1] + 90) < 20 else "all4"
    if leg[0] == "a" and leg[2] <= -75 and low:
        return "kneel"
    return "bent" if lean >= 40 else "sit" if low else "stand"


def movement_for(name, family, equipment):
    """Returns (movement, gear, coaching text key) for one exercise."""
    n = name.lower()
    gear = gear_of(n, equipment)
    family = next((f for rx, f in FIX if f and has(n, rx)), family)
    if gear == "none" and "weighted" in n and family in ("curl", "curl_seated", "front_raise", "fly", "squat", "arm_circles", "wrist_curl", "swing", "twist", "side_bend", "side_lunge", "crunch"):
        gear = "plate"
    if family in ("walk", "run", "cycle", "elliptical", "stairs", "pull_up", "glute_bridge", "plank") and gear == "machine" or has(n, "sledge"):
        gear = "none"
    text, make = family, FAMILY.get(family)
    drawing = next((custom for rx, _, custom in CUSTOM if has(n, rx)), smr) or smr
    for rx, key, custom in CHECKED + CUSTOM:
        if has(n, rx):
            text, make = key, custom or drawing
            break
    made = dict(make(n, gear) if make else PATTERNS[family])
    if made.get("neutral") is None and gear == "dumbbell" and has(n, r"hammer|neutral|palms?.?(in\b|facing)"):
        made["neutral"] = True
    gear = made.pop("gear", gear)
    made["caption"] = made.pop("note", None) or captions(n, gear)
    return made, gear, text


# ---------------------------------------------------------------- plan exercises that need their own drawing
def _named(name, family, equipment, **extra):
    return lambda: {**movement_for(name, family, equipment)[0], **extra}


PLAN_MOVES = {
    "hammer_curl": _named("dumbbell hammer curl", "curl", "dumbbell"), "rope_pushdown": _named("cable rope pushdown", "pushdown", "cable"), "close_pulldown": _named("close grip cable pulldown", "pulldown", "cable"),
    "ez_curl": _named("ez bar curl", "curl", "barbell"), "assisted_pull_up": _named("band assisted pull-up", "pull_up", "band"), "reverse_pec_deck": _named("lever seated reverse fly", "rear_fly", "machine"),
    "shoulder_circles": lambda: pat("shoulders", [F(100, 116, A(6, 4), FLEG), F(100, 116, O(4, 40, 1), FLEG, turn=8), F(100, 111, A(8, 6), P(106, 176, 0.2), None, P(94, 176, -0.2)), F(100, 116, O(4, 40, 1), FLEG, turn=-8)], cycle=True, dur=2.6),
    "rack_lat": lambda: pat("back", [S(92, 118, 6, P(140, 100, -1), P(100, 176)), S(74, 124, 78, P(140, 100, 0.1), P(96, 176, 0.3))], "M144 30V180", dur=4.5),
    "biceps_wall": lambda: pat("biceps", [S(100, 115, 0, A(-60, -64), P(100, 176), A(4, 8)), S(106, 115, 3, A(-78, -82), P(106, 176), A(4, 8))], "M46 30V180", dur=4.5),
    "side_step": lambda: pat("quads", [F(66, 116, O(-8, 24, 1), P(72, 176, 1), None, P(60, 176, 1)), F(88, 112, O(-8, 24, 1), P(116, 156, 1), None, P(62, 176, 1)), F(124, 94, O(-8, 24, 1), P(130, 156, 1), None, P(118, 156, 1))], "M104 164H156V180H104Z", dur=2.4),
    "knee_hug": lambda: pat("glutes", [S(92, 115, 0, A(6, 10), STAND), S(92, 115, 0, O(30, 34, -1), A(118, 6), None, STAND), S(92, 115, 0, A(6, 10), STAND), S(92, 115, 0, O(30, 34, -1), STAND, None, A(118, 6))], cycle=True, dur=4.5),
    "treadmill": lambda: {**PATTERNS["walk"], "scene": ["M40 180H156M156 176L166 84M166 84H150"]},
    "no_rope_skip": lambda: {**PATTERNS["skip"], "skip_rope": False},
}
