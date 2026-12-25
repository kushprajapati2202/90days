"""Movement patterns: key poses, scene and highlighted muscle for each animation."""
from anim_engine import front as F, side as S, solve

A = lambda up, fore: ("a", up, fore)
P = lambda x, y, bend=1: ("p", x, y, bend)
O = lambda dx, dy, bend=1: ("s", dx, dy, bend)

STAND = P(92, 176)
FLEG = A(6, 2)            # front-view standing leg
FSIT = ("s", 7, 34, 1)  # front-view seated leg
HANG = A(0, 6)
BENCH = "M40 134H112M50 134V180M102 134V180"
SEAT = "M72 150H108M90 150V180"
SEATBACK = SEAT + "M72 150L66 84"
INCL = "M108 150L58 92M88 134V180M108 150H128M122 150V180"
BAR_TOP = "M40 24H160"
FSEAT = "M78 150H122M100 150V180"


def elbows_down(keys):
    """In a front view, a hand held near the shoulder needs the elbow below it, not above."""
    for part in ("arm", "arm2"):
        for key in keys:
            shoulder, elbow, hand = solve(key)[part]
            if key["view"] == "F" and key[part][0] == "s" and elbow[1] < shoulder[1] - 9 and hand[1] > elbow[1] + 9:
                keys = [{**k, part: (*k[part][:3], -k[part][3])} if k[part][0] == "s" else k for k in keys]
                break
    return keys


def pat(muscle, keys, scene=(), **kw):
    if not kw.pop("elbows_up", False) and not kw.get("top"):
        keys = elbows_down(keys)
    return dict(muscle=muscle, keys=keys, scene=[scene] if isinstance(scene, str) else list(scene), **kw)


RACK = {"barbell": O(-1, 5, -1), "dumbbell": A(4, 4), "kettlebell": O(15, 12, -1), "none": O(42, 6, -1), "machine": O(-1, 5, -1), "band": O(6, 6, -1), "cable": O(15, 12, -1), "ball": O(15, 12, -1)}

PATTERNS = {
    # ---- legs ----
    "squat": pat("quads", [S(92, 115, 3, HANG, STAND), S(72, 148, 34, HANG, STAND)], hold=RACK),
    "lunge": pat("quads", [S(96, 117, 0, HANG, P(118, 176), None, P(72, 172)), S(94, 142, 4, HANG, P(118, 176), None, P(62, 172))], hold=RACK),
    "side_lunge": pat("inner", [F(100, 116, O(-8, 24, 1), A(8, 4)), F(78, 138, O(-8, 24, 1), P(132, 176, 0.2), None, P(66, 176, -1), lean=6)]),
    "step_up": pat("quads", [S(78, 116, 8, HANG, P(116, 150), None, P(74, 176)), S(112, 92, 2, HANG, P(114, 150), None, A(40, -10))], "M98 158H150V180H98Z", hold=RACK),
    "leg_press": pat("quads", [S(70, 146, -48, P(76, 150), P(122, 108)), S(70, 146, -48, P(76, 150), P(98, 118))], "M30 112L70 158L92 158M70 158V180", sled=1),
    "leg_extension": pat("quads", [S(80, 140, -8, P(84, 146, -1), A(88, 2)), S(80, 140, -8, P(84, 146, -1), A(90, 84))], "M68 152H100M66 152L58 96M84 152V180", pad=1),
    "leg_curl": pat("hams", [S(104, 124, -90, P(56, 146), A(90, 88)), S(104, 124, -90, P(56, 146), A(90, 190))], "M46 138H142M60 138V180M128 138V180", pad=1),
    "leg_curl_seated": pat("hams", [S(80, 138, -8, P(100, 134, -1), A(90, 82)), S(80, 138, -8, P(100, 134, -1), A(90, -6))], "M68 150H100M66 150L58 96M84 150V180", pad=1),
    "calf_raise": pat("calves", [S(92, 113, 0, HANG, P(92, 175)), S(92, 104, 0, HANG, P(92, 166))], "M90 180H112", hold=RACK),
    "calf_seated": pat("calves", [S(78, 142, 0, P(100, 138, -1), P(106, 174)), S(78, 142, 0, P(100, 132, -1), P(106, 164))], SEAT.replace("108", "92")),
    "deadlift": pat("back", [S(74, 138, 52, P(106, 164, -1), STAND), S(92, 115, 0, HANG, STAND)]),
    "rdl": pat("hams", [S(92, 115, 0, A(6, 6), STAND), S(72, 119, 72, A(-2, 2), STAND)]),
    "good_morning": pat("hams", [S(92, 115, 0, O(-1, 5, -1), STAND), S(72, 119, 66, O(-4, 3, -1), STAND)]),
    "swing": pat("glutes", [S(74, 124, 58, P(76, 148, -1), STAND), S(92, 115, -4, A(88, 90), STAND)], dur=2),
    "hip_thrust": pat("glutes", [S(104, 158, -48, P(104, 150), P(136, 176)), S(108, 128, -86, P(108, 118), P(138, 176))], "M42 140H72M57 140V180", load=(0, 13)),
    "glute_bridge": pat("glutes", [S(98, 170, -90, P(96, 175), P(136, 176)), S(100, 142, -118, P(100, 175), P(136, 176))], load=(0, 13)),
    "leg_kickback": pat("glutes", [S(78, 136, 78, P(126, 176, -1), A(10, -80), None, A(4, -86)), S(78, 136, 78, P(126, 176, -1), A(-96, -96), None, A(4, -86))]),
    "hip_abduction": pat("glutes", [F(100, 116, O(-6, 26, 1), A(5, 2)), F(97, 116, O(-6, 26, 1), A(42, 40), None, A(4, 2))]),
    "hip_adduction": pat("inner", [F(100, 134, O(6, 36, 1), O(38, 42, 1)), F(100, 134, O(6, 36, 1), O(2, 42, 1))], FSEAT.replace("150", "143")),
    "jump": pat("quads", [S(74, 144, 34, A(-40, -30), STAND), S(92, 106, 0, A(160, 170), A(4, -4))], dur=1.6),
    "box_jump": pat("quads", [S(52, 144, 34, A(-40, -30), P(66, 176)), S(92, 88, 20, A(110, 120), A(80, -10)), S(130, 100, 14, A(60, 70), P(134, 146))], "M112 154H164V180H112Z", dur=2.6),
    "olympic": pat("full", [S(74, 138, 52, P(106, 164, -1), STAND), S(94, 115, 0, O(10, 26, 1), STAND), S(86, 126, 8, O(12, 2, 1), STAND), S(92, 115, 0, O(2, -45, 1), STAND)], dur=4.5),
    "high_pull": pat("back", [S(74, 138, 52, P(106, 164, -1), STAND), S(94, 115, 0, O(12, 8, 1), STAND)], dur=2.4),
    # ---- push ----
    "bench_press": pat("chest", [S(108, 122, -90, O(4, -45, -1), P(138, 174)), S(108, 122, -90, O(12, -9, -1), P(138, 174))], BENCH),
    "incline_press": pat("chest", [S(108, 138, -48, O(6, -45, -1), P(134, 174)), S(108, 138, -48, O(16, -4, -1), P(134, 174))], INCL),
    "decline_press": pat("chest", [S(118, 116, -112, O(2, -45, -1), P(150, 146)), S(118, 116, -112, O(14, -8, -1), P(150, 146))], "M50 148L130 122M62 146V180M122 126V180M150 154V180"),
    "chest_press": pat("chest", [S(82, 140, -6, O(14, 6, -1), P(110, 176)), S(82, 140, -6, O(45, 4, -1), P(110, 176))], SEATBACK, anchor=(28, 100)),
    "push_up": pat("chest", [S(92, 146, 68, P(138, 176, 1), P(34, 174, 0.05)), S(90, 160, 84, P(138, 176, 1), P(32, 174, 0.05))]),
    "handstand_push_up": pat("shoulders", [S(100, 88, 180, P(100, 176, 1), A(180, 180)), S(100, 104, 180, P(104, 176, 1), A(180, 180))]),
    "dip": pat("triceps", [S(94, 116, 8, P(96, 118, -1), A(30, -60)), S(88, 136, 22, P(96, 118, -1), A(30, -60))], "M70 122H126M98 122V180"),
    "bench_dip": pat("triceps", [S(84, 130, 0, P(70, 130, -1), P(138, 176)), S(86, 156, 0, P(70, 130, -1), P(138, 176))], "M36 136H74M50 136V180"),
    "fly": pat("chest", [F(100, 142, A(94, 112), FSIT), F(100, 142, O(-10, 10, 1), FSIT)], FSEAT + "M100 150V72", anchor=(100, 70), twin=1),
    "bench_fly": pat("chest", [F(100, 118, A(92, 100), A(14, 0)), F(100, 118, O(-9, 12, 1), A(14, 0))], "M84 58H116V132H84Z", top=True),
    "shoulder_press": pat("shoulders", [F(100, 142, O(14, -4, 1), FSIT), F(100, 142, O(2, -45, 1), FSIT)], FSEAT),
    "overhead_press": pat("shoulders", [F(100, 116, O(12, -4, 1), FLEG), F(100, 116, O(2, -45, 1), FLEG)]),
    "lateral_raise": pat("shoulders", [F(100, 116, A(8, 6), FLEG), F(100, 116, A(88, 84), FLEG)], anchor=(100, 176)),
    "front_raise": pat("shoulders", [S(92, 115, 0, A(6, 6), STAND), S(92, 115, 0, A(90, 92), STAND)], anchor=(40, 172)),
    "rear_fly": pat("shoulders", [F(100, 142, O(-12, 4, -1), FSIT), F(100, 142, A(90, 96), FSIT)], FSEAT, anchor=(100, 14)),
    "upright_row": pat("shoulders", [F(100, 116, O(-6, 44, 1), FLEG), F(100, 116, O(-5, 6, -1), FLEG)], anchor=(100, 176), elbows_up=True),
    "shrug": pat("back", [S(92, 115, 0, A(2, 4), STAND), S(92, 107, 0, A(2, 4), P(92, 169))]),
    "rotator": pat("shoulders", [F(100, 116, O(-10, 24, 1), FLEG), F(100, 116, A(6, 96), FLEG)], anchor=(24, 100)),
    # ---- pull ----
    "pulldown": pat("back", [F(100, 142, O(16, -42, 1), FSIT), F(100, 142, O(18, -6, 1), FSIT)], FSEAT, anchor=(100, 14)),
    "pull_up": pat("back", [F(100, 114, P(128, 27, 1), A(8, -4), P(72, 27, 1)), F(100, 82, P(128, 27, 1), A(8, -4), P(72, 27, 1))], BAR_TOP),
    "straight_pulldown": pat("back", [S(88, 116, 16, A(128, 132), STAND), S(88, 116, 16, A(10, 14), STAND)], anchor=(158, 26)),
    "pullover": pat("back", [S(108, 122, -90, A(176, 184), P(138, 174)), S(108, 122, -90, A(262, 276), P(138, 174))], BENCH, anchor=(18, 60)),
    "row_seated": pat("back", [S(72, 150, 12, A(80, 86), P(128, 160)), S(72, 150, -6, O(12, 24, -1), P(128, 160))], "M50 162H94M72 162V180M136 146V180", anchor=(156, 128)),
    "row_bent": pat("back", [S(72, 120, 62, A(2, 2), STAND), S(72, 120, 62, O(-8, 14, -1), STAND)], anchor=(156, 160)),
    "row_one_arm": pat("back", [S(70, 118, 74, A(0, 0), P(62, 176), P(120, 142, -1), P(88, 146)), S(70, 118, 74, O(-14, 12, -1), P(62, 176), P(120, 142, -1), P(88, 146))], "M80 150H148M92 150V180M138 150V180"),
    "row_supported": pat("back", [S(80, 134, 44, A(0, 0), P(66, 176, 0.3)), S(80, 134, 44, O(-14, 12, -1), P(66, 176, 0.3))], "M84 154L132 104M104 136V180"),
    "inverted_row": pat("back", [S(94, 148, -74, P(56, 92, -1), P(150, 174, 0.1)), S(94, 134, -66, P(56, 92, -1), P(150, 174, 0.1))], "M56 92V180M46 180H66"),
    "face_pull": pat("shoulders", [S(84, 115, -4, A(94, 96), P(84, 176)), S(84, 115, -8, O(12, -12, 1), P(84, 176))], anchor=(166, 56)),
    # ---- arms ----
    "curl": pat("biceps", [S(92, 115, 0, A(2, 8), STAND), S(92, 115, 0, A(6, 142), STAND)], anchor=(150, 174)),
    "curl_seated": pat("biceps", [S(82, 140, 0, A(4, 8), P(110, 176)), S(82, 140, 0, A(8, 142), P(110, 176))], SEAT, anchor=(150, 174)),
    "preacher_curl": pat("biceps", [S(74, 142, 12, A(52, 56), P(102, 176)), S(74, 142, 12, A(52, 158), P(102, 176))], "M60 154H92M76 154V180M96 104L122 136M118 134V180", anchor=(160, 172)),
    "pushdown": pat("triceps", [S(86, 115, 8, A(6, 112), P(86, 176)), S(86, 115, 8, A(4, 6), P(86, 176))], anchor=(128, 22)),
    "overhead_triceps": pat("triceps", [S(92, 115, 0, A(172, 312), STAND), S(92, 115, 0, A(174, 180), STAND)], anchor=(34, 170)),
    "lying_triceps": pat("triceps", [S(108, 122, -90, A(186, 180), P(138, 174)), S(108, 122, -90, A(190, 286), P(138, 174))], BENCH, anchor=(18, 60)),
    "kickback": pat("triceps", [S(72, 120, 64, A(-70, 6), STAND), S(72, 120, 64, A(-74, -78), STAND)], anchor=(160, 130)),
    "wrist_curl": pat("forearms", [S(78, 142, 26, P(116, 132, -1), P(108, 176)), S(78, 142, 26, P(114, 122, -1), P(108, 176))], SEAT.replace("108", "94"), dur=2),
    # ---- core ----
    "crunch": pat("abs", [S(98, 170, -88, O(-6, -8, -1), P(134, 176)), S(98, 170, -58, O(-6, -8, -1), P(134, 176), nod=14)]),
    "sit_up": pat("abs", [S(94, 170, -88, O(12, -8, -1), P(132, 176)), S(94, 170, -8, O(20, 4, -1), P(132, 176), nod=10)]),
    "leg_raise": pat("abs", [S(94, 170, -90, P(92, 176), A(86, 88)), S(94, 170, -90, P(92, 176), A(172, 176))]),
    "bicycle": pat("abs", [S(94, 170, -60, O(-6, -8, -1), A(150, 70), None, A(104, 100), nod=12), S(94, 170, -60, O(-6, -8, -1), A(104, 100), None, A(150, 70), nod=12)], dur=1.8),
    "v_up": pat("abs", [S(98, 172, -90, A(268, 270), A(90, 90)), S(98, 172, -42, A(116, 120), A(138, 140))]),
    "hanging_leg_raise": pat("abs", [S(98, 114, 0, P(98, 27, 1), A(0, -6)), S(96, 114, -8, P(98, 27, 1), A(94, 70))], BAR_TOP),
    "plank": pat("abs", [S(92, 156, 82, A(0, 88), P(32, 174, 0.05)), S(92, 153, 80, A(0, 88), P(32, 174, 0.05))], dur=4),
    "side_plank": pat("abs", [S(94, 168, 70, A(0, 88), P(34, 174, 0.05), A(180, 180)), S(94, 154, 78, A(0, 88), P(34, 174, 0.05), A(180, 180))]),
    "mountain_climber": pat("abs", [S(88, 144, 70, P(134, 176, 1), P(100, 170, 1), None, P(32, 173, 0.1)), S(88, 144, 70, P(134, 176, 1), P(32, 173, 0.1), None, P(100, 170, 1))], dur=1.2),
    "rollout": pat("abs", [S(70, 146, 40, P(112, 168, -1), A(0, -88)), S(88, 150, 76, P(166, 168, -1), A(-34, -88))]),
    "kneeling_crunch": pat("abs", [S(76, 146, 8, O(12, -8, 1), A(0, -88)), S(72, 146, 66, O(8, -10, 1), A(4, -88), nod=16)], anchor=(140, 20)),
    "twist": pat("abs", [F(100, 162, O(-34, 26, -1), O(16, 12, -1), O(12, 30, 1), turn=20), F(100, 162, O(12, 30, 1), O(16, 12, -1), O(-34, 26, -1), turn=20)], dur=2.4),
    "woodchop": pat("abs", [F(100, 116, O(24, -36, 1), FLEG, O(-40, -22, -1)), F(100, 120, O(-40, 22, -1), FLEG, O(20, 38, 1))], anchor=(174, 26), dur=2.6),
    "side_bend": pat("abs", [F(100, 116, A(4, 4), FLEG, O(4, -12, 1), lean=-4), F(100, 116, A(2, 2), FLEG, O(4, -12, 1), lean=26)]),
    "back_extension": pat("lowback", [S(92, 118, 146, O(12, 6, -1), P(38, 152, 0.05)), S(92, 118, 62, O(12, 6, -1), P(38, 152, 0.05))], "M76 128H100M90 128V180M40 160V180"),
    "superman": pat("lowback", [S(92, 170, 90, A(90, 90), A(-90, -90)), S(92, 170, 70, A(104, 108), A(-108, -112))]),
    "bird_dog": pat("lowback", [S(78, 136, 80, P(126, 176, -1), A(4, -86), A(0, 0), A(4, -86)), S(78, 136, 80, P(126, 176, -1), A(4, -86), A(96, 96), A(-94, -94))]),
    "dead_bug": pat("abs", [S(94, 170, -90, A(180, 180), A(180, 90), None, A(180, 90)), S(94, 170, -90, A(180, 180), A(100, 94), A(262, 264), A(180, 90))]),
    # ---- cardio ----
    "walk": pat("quads", [S(100, 116, 5, A(-28, -8), A(26, 14), A(28, 48), A(-20, -34)), S(100, 115, 5, A(0, 20), A(0, -4), A(0, 20), A(14, -46)), S(100, 116, 5, A(28, 48), A(-20, -34), A(-28, -8), A(26, 14)), S(100, 115, 5, A(0, 20), A(14, -46), A(0, 20), A(0, -4))], cycle=True, dur=1.4),
    "run": pat("quads", [S(100, 110, 14, A(-50, 40), A(58, -8), A(40, 130), A(-26, -78)), S(100, 113, 14, A(-5, 85), A(4, -14), A(-5, 85), A(24, -92)), S(100, 110, 14, A(40, 130), A(-26, -78), A(-50, 40), A(58, -8)), S(100, 113, 14, A(-5, 85), A(24, -92), A(-5, 85), A(4, -14))], cycle=True, dur=0.9),
    "high_knees": pat("quads", [S(98, 115, 0, A(-40, 50), A(96, 4), A(40, 130), A(0, 0)), S(98, 115, 0, A(40, 130), A(0, 0), A(-40, 50), A(96, 4))], dur=1.1),
    "cycle": pat("quads", [S(78, 108, 34, P(136, 92, -1), P(x, y), None, P(196 - x, 288 - y)) for x, y in ((98, 160), (114, 144), (98, 128), (82, 144))], "M78 118L88 158L140 158L136 96M88 158L74 180M140 158L150 180M62 116H92", cycle=True, dur=1.4),
    "elliptical": pat("quads", [S(96, 108, 6, P(128, 82, -1), P(118, 164), P(112, 82, -1), P(76, 170)), S(98, 106, 6, P(112, 82, -1), P(76, 170), P(128, 82, -1), P(118, 164))], "M58 174H150M150 174L138 62", dur=1.6),
    "stairs": pat("quads", [S(88, 100, 12, P(130, 92, -1), P(112, 140), None, P(84, 160)), S(88, 100, 12, P(130, 92, -1), P(84, 160), None, P(112, 140))], "M56 174H92V154H124V134H152V180", dur=1.6),
    "jumping_jack": pat("full", [F(100, 116, A(8, 6), A(3, 1)), F(100, 114, A(142, 168), A(26, 24))], dur=1.2),
    "skip": pat("calves", [F(100, 116, A(22, 62), A(3, 1)), F(100, 104, A(26, 74), A(3, 1))], dur=0.8, skip_rope=True),
    "burpee": pat("full", [S(92, 115, 0, HANG, STAND), S(70, 150, 60, P(112, 176, 1), STAND), S(72, 146, 68, P(118, 176, 1), P(18, 174, 0.05)), S(70, 150, 60, P(112, 176, 1), STAND), S(92, 94, 0, A(172, 178), A(2, -4))], cycle=True, dur=3.6),
    "bear_crawl": pat("full", [S(76, 130, 74, P(130, 176, 1), P(62, 172), P(112, 176, 1), P(86, 172)), S(76, 130, 74, P(112, 176, 1), P(86, 172), P(130, 176, 1), P(62, 172))], dur=1.4),
    "slam": pat("full", [S(92, 115, -4, A(170, 186), STAND), S(74, 136, 56, A(14, 10), STAND)], dur=1.8),
    "throw": pat("chest", [S(88, 118, 0, O(12, 6, -1), P(88, 176)), S(92, 116, 8, A(86, 90), P(88, 176))], dur=1.6),
    "carry": pat("full", [S(100, 116, 2, A(2, 4), A(22, 12), None, A(-18, -30)), S(100, 116, 2, A(2, 4), A(-18, -30), None, A(22, 12))], dur=1.6),
    "push_sled": pat("quads", [S(78, 130, 58, A(76, 84), A(70, -20), None, A(-36, -44)), S(78, 130, 58, A(76, 84), A(-36, -44), None, A(70, -20))], "M156 180V104M140 176H180", dur=1.4),
    "get_up": pat("full", [S(94, 170, -88, A(180, 180), P(130, 176), A(-60, -70), A(88, 90)), S(94, 168, -28, A(180, 180), P(130, 176), P(50, 176, -1), A(88, 90)), S(92, 150, 18, A(180, 180), P(118, 176), P(62, 176, -1), P(62, 174)), S(92, 142, 0, A(180, 180), P(116, 176), A(-6, -4), P(58, 174)), S(92, 115, 0, A(180, 180), STAND)], dur=6),
    # ---- mobility and stretching ----
    "arm_circles": pat("shoulders", [F(100, 116, A(a, a), FLEG) for a in (20, 80, 140, 176, 140, 80)], cycle=True, dur=3),
    "leg_swing": pat("hams", [S(92, 114, 0, HANG, A(-34, -44), P(130, 92, -1), P(92, 176)), S(92, 114, 0, HANG, A(64, 58), P(130, 92, -1), P(92, 176))], "M134 60V180", dur=2),
    "cat_cow": pat("back", [S(76, 138, 74, P(120, 176, -1), A(2, -86), nod=-34), S(76, 132, 86, P(120, 176, -1), A(-2, -86), nod=52)], dur=4),
    "childs_pose": pat("back", [S(76, 140, 70, P(124, 176, -1), A(2, -86)), S(62, 156, 96, A(82, 86), A(72, -88), nod=14)], dur=5),
    "down_dog": pat("calves", [S(94, 124, 118, P(154, 176, 0.05), P(52, 172, 0.05), nod=14), S(94, 116, 126, P(154, 176, 0.05), P(48, 176, 0.05), nod=14)], dur=4.5),
    "hamstring_stretch": pat("hams", [S(66, 168, 0, A(50, 70), A(90, 90)), S(66, 168, 52, A(70, 82), A(90, 90), nod=12)], dur=4.5),
    "toe_touch": pat("hams", [S(92, 115, 0, A(4, 6), STAND), S(84, 116, 120, A(4, 2), STAND, nod=16)], dur=4.5),
    "quad_stretch": pat("quads", [S(92, 115, 0, A(-6, -4), A(0, -60), A(60, 80), P(92, 176)), S(92, 115, 0, P(74, 122, 1), A(-4, -160), A(60, 80), P(92, 176))], dur=4.5),
    "hip_flexor": pat("quads", [S(86, 140, 0, O(12, 40, -1), P(122, 176), None, A(-4, -86)), S(100, 146, -8, O(14, 38, -1), P(122, 176), None, A(-42, -88))], dur=4.5),
    "calf_stretch": pat("calves", [S(96, 118, 6, P(144, 82, -1), P(112, 176), None, P(66, 176, 0.05)), S(104, 122, 14, P(144, 82, -1), P(116, 176), None, P(62, 176, 0.05))], "M150 40V180", dur=4.5),
    "butterfly": pat("inner", [F(100, 162, O(-6, 48, 1), O(-2, 12, -1)), F(100, 162, O(-6, 48, 1), O(-2, 6, -1), lean=0, nod=4)], dur=4),
    "pigeon": pat("glutes", [S(84, 162, 0, O(24, 44, -1), A(78, -86), None, A(-88, -90)), S(84, 164, 54, A(60, 80), A(78, -86), None, A(-88, -90))], dur=5),
    "lying_twist": pat("lowback", [F(100, 116, A(88, 90), A(4, 0)), F(100, 116, A(88, 90), O(-46, 10, 1), None, A(4, 0))], top=True, dur=5),
    "side_reach": pat("back", [F(100, 116, A(172, 178), FLEG, O(6, 24, 1)), F(100, 116, A(188, 200), FLEG, O(6, 24, 1), lean=-24)], dur=4),
    "cross_body": pat("shoulders", [F(100, 116, A(88, 90), FLEG, A(10, 30)), F(100, 116, O(-42, 4, -1), FLEG, O(-14, 6, 1))], dur=4),
    "triceps_stretch": pat("triceps", [F(100, 116, A(170, 180), FLEG, A(8, 6)), F(100, 116, O(-12, -6, 1), FLEG, O(-14, -26, 1))], dur=4),
    "chest_stretch": pat("chest", [F(100, 116, A(88, 178), FLEG), F(100, 112, A(104, 182), FLEG)], "M56 36V180M144 36V180", dur=4),
    "neck": pat("neck", [F(100, 116, A(8, 6), FLEG, nod=-28), F(100, 116, A(8, 6), FLEG, nod=28)], dur=4),
    "wrist": pat("forearms", [F(100, 116, O(-8, 10, -1), FLEG), F(100, 116, O(-6, 20, 1), FLEG)], dur=3),
    "hang": pat("back", [S(98, 114, 0, P(98, 27, 1), A(-3, -6)), S(98, 114, 3, P(98, 27, 1), A(4, 2))], BAR_TOP, dur=4),
    "hip_9090": pat("glutes", [F(100, 154, O(6, 40, 1), O(38, 14, -1), None, O(4, 20, -1)), F(100, 154, O(6, 40, 1), O(4, 20, -1), None, O(38, 14, -1))], dur=4),
    "thread_needle": pat("back", [S(78, 136, 78, P(124, 176, -1), A(4, -86), A(178, 180)), S(78, 138, 92, P(128, 176, -1), A(4, -86), A(-60, -76))], dur=4.5),
    "breathing": pat("abs", [S(92, 172, -90, P(98, 176), A(90, 90)), S(92, 170, -92, P(98, 176), A(90, 90))], dur=6),
    "foam_roll": pat("hams", [S(84, 152, -30, P(48, 176, -1), A(86, 88)), S(98, 152, -30, P(58, 176, -1), A(86, 88))], "M100 172a7 7 0 1 0 14 0a7 7 0 1 0 -14 0", dur=3),
    "scap_push": pat("back", [S(92, 146, 68, P(138, 176, 1), P(34, 174, 0.05)), S(92, 143, 66, P(138, 176, 1), P(34, 174, 0.05))], dur=2.6),
    "pull_apart": pat("back", [F(100, 116, O(-4, 4, -1), FLEG), F(100, 116, A(90, 92), FLEG)]),
}
