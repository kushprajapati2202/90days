"""Builds the 90Days exercise library and its animations.

Usage: python3 scripts/build_library.py
Reads the exercise list (names, muscles, equipment) from data/exercise_library.json,
then rewrites the coaching text and draws every animation. All text comes from
anim_cues.py and all pictures from anim_engine.py.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT)]
from anim_cues import steps
from anim_engine import to_svg
from anim_patterns import PATTERNS
from exercise_moves import PLAN_MOVES, movement_for, position_of
from app.exercise_animations import MOVEMENTS

LIBRARY = ROOT / "data/exercise_library.json"
SEED = ROOT / "data/unified_vault_cache.json"  # only read on the very first build
OUT = [ROOT / "frontend/public/anim", ROOT / "static/anim"]

# Checked before the general rules, for names that would otherwise match the wrong movement.
SPECIAL = [
    (r"clean.?grip.*squat|front squat", "squat"), (r"^split squats?$|high knees lunge", "lunge"), (r"inchworm", "bear_crawl"), (r"^superman|sphinx|upward facing", "superman"), (r"groiner", "side_lunge"),
    (r"elbow to knee", "bicycle"), (r"prone leg raise", "leg_kickback"), (r"(chin|pull).?up.*dip cage|london bridge", "pull_up"), (r"calf raise.*stair", "calf_raise"), (r"jack.?knife", "v_up"),
    (r"hanging.*(knee|leg).*raise", "hanging_leg_raise"), (r"push.?up depth", "push_up"), (r"band seated chest press", "chest_press"), (r"hip flexion", "high_knees"), (r"lower back (curl|stretch)", "cat_cow"),
    (r"bridge march|into bridge|bridge with outstretched", "glute_bridge"), (r"side bent", "side_bend"), (r"overhead full sit", "sit_up"), (r"^bottoms.?up$", "leg_raise"), (r"butterfly yoga", "butterfly"),
    (r"^windmills$", "lying_twist"), (r"judo|spell caster", "woodchop"), (r"standing (cable )?lift|cable lift", "woodchop"), (r"otis", "sit_up"), (r"(clasped|basic|side.to.side).*toe touch", "toe_touch"), (r"front leg raise", "leg_swing"), (r"butt kick|carioca|back and forth", "run"),
    (r"car driver", "front_raise"), (r"big toe", "hamstring_stretch"), (r"vacuum", "breathing"), (r"plank with twist", "plank"), (r"scapular pull", "hang"), (r"flutter", "leg_raise"),
]
STRETCH = [
    (r"\bsmr\b|foam|roller", "foam_roll"), (r"cat|spine stretch|hug.*ball|middle back", "cat_cow"), (r"child", "childs_pose"),
    (r"downward|dog", "down_dog"), (r"pigeon|piriformis|figure.?4|ankle on|glute|gluteus|knee to chest|knees to chest", "pigeon"),
    (r"calf|calves|soleus|achilles|gastro|peroneal|tibialis|posterior tib|foot|ankle", "calf_stretch"),
    (r"butterfly|groin|adductor|frog|inner|straddle|side split", "butterfly"), (r"toe touch|standing.*hamstring|forward (bend|fold)", "toe_touch"),
    (r"hamstring|leg.up|90/90", "hamstring_stretch"), (r"hip flexor|psoas|lunge|runner|world|greatest", "hip_flexor"),
    (r"quad|thigh", "quad_stretch"), (r"hip circle|leg swing|knee circle", "leg_swing"), (r"twist|rotation|iron cross|crossover|scorpion|torso", "lying_twist"),
    (r"tricep", "triceps_stretch"), (r"bicep|behind head chest", "chest_stretch"), (r"neck|chin|\bhead|\btrap", "neck"), (r"wrist|forearm|finger", "wrist"),
    (r"arm circle|dynamic chest|dynamic back|shoulder circle|swing", "arm_circles"), (r"side bend|side.*(reach|stretch)|lat\b|lats|oblique|overhead|pelvic", "side_reach"),
    (r"hang", "hang"), (r"chest|pector|front of shoulder|elbows back|behind", "chest_stretch"), (r"shoulder|delt|rhomboid|upper back|back", "cross_body"), (r"breath", "breathing"),
]
STRETCH_BY_MUSCLE = [(r"calves", "calf_stretch"), (r"hamstr", "hamstring_stretch"), (r"quad", "quad_stretch"), (r"glute|abduct", "pigeon"), (r"adduct", "butterfly"),
    (r"chest|pector|bicep", "chest_stretch"), (r"tricep", "triceps_stretch"), (r"shoulder|delt", "cross_body"), (r"neck|trap", "neck"), (r"forearm", "wrist"), (r"lat|abdom|abs", "side_reach"), (r"back|spine", "cat_cow")]

RULES = [
    (r"\bsmr\b|foam roll", "foam_roll"), (r"hyperextension|back extension|glute.ham|natural glute|hip extension.*(ball|bench)|reverse hyper", "back_extension"),
    (r"turkish|get.?up\b", "get_up"), (r"burpee", "burpee"), (r"mountain climb", "mountain_climber"), (r"bear crawl|inchworm|\bcrawl", "bear_crawl"),
    (r"jumping jack|jack jump|star jump|astride|\bjack\b|scissor.*jump", "jumping_jack"), (r"jump rope|rope jump|skipping|skip\b", "skip"),
    (r"battling rope|battle rope|slam|sledge", "slam"), (r"pull.?over", "pullover"),
    (r"face pull", "face_pull"), (r"pull.?apart", "pull_apart"), (r"scapula.*push|scapular", "scap_push"), (r"scapula.*dip", "dip"), (r"scapula.*pull", "hang"),
    (r"handstand", "handstand_push_up"), (r"wind.?mill|side bend|side.*crunch.*stand|saxon", "side_bend"),
    (r"push.?up.*side plank|side plank|side bridge|side hip.*floor", "side_plank"),
    (r"farmer|carry|yoke|rickshaw carry|conan|walk with|monster walk", "carry"), (r"sled (push|drag)|prowler|car (push|drag|pull)|backward drag|bear sled", "push_sled"),
    (r"stair|stepmill|step.?mill", "stairs"), (r"elliptical|cross trainer|\bskierg|ski ergo", "elliptical"), (r"\bbike|bicycling|cycling|ergometer|recumbent|cycle cross", "cycle"),
    (r"rowing.*(stationary|machine)$", "row_seated"), (r"high knee|knees? hug|butt kick|march", "high_knees"), (r"\brun\b|running|sprint|jog|start technique|wheel run|fast feet|quick feet|hurdle|skating|shuffle", "run"),
    (r"\bwalk(ing)?\b(?!.*lunge)", "walk"),
    (r"box jump|depth (jump|leap)|box.*(hop|skip)|jump.*box|bench jump|plyo.*box", "box_jump"),
    (r"skater|jump|leap|\bhops?\b|bound|hopping|jumps", "jump"),
    (r"throw|chest pass|\bpass\b|chest push|boxing|punch|hook\b|catch and", "throw"),
    (r"thruster|clean|snatch|jerk|muscle.?up.*(bar|kettle)|power stairs|log lift|atlas|stone|tire flip|keg|circus|kneeling jump", "olympic"), (r"high pull\b|rack delivery", "high_pull"),
    (r"muscle.?up|front lever|back lever|planche.*bar", "pull_up"), (r"kettlebell.*swing|\bswings?\b|pull.?through|figure 8|pass between", "swing"),
    # arms
    (r"finger|wrist|forearm|gripper|plate pinch|hand squeeze|palms?.(up|down).*bench", "wrist_curl"),
    (r"preacher|spider|concentration|scott", "preacher_curl"), (r"leg curl|hamstring curl|femoral|inverse leg|floor glute.ham|hamstring slide|nordic", "leg_curl"),
    (r"curl.*(press|lunge|squat)|lunge.*curl", "curl"), (r"(seated|incline|sitting).*curl(?!.?up)|curl.*(incline|seated)", "curl_seated"),
    (r"curl.?up|ab curl|leg curl.*abs", "crunch"), (r"curl", "curl"),
    (r"kick.?back.*(glute|leg|hip)|(glute|leg|hip).*kick.?back|donkey kick", "leg_kickback"), (r"kick.?back", "kickback"),
    (r"push.?down|pressdown|(high pulley|reverse grip|cable|rope).*triceps? (push|press)", "pushdown"),
    (r"(lying|decline|floor|supine|incline|bench).*(tricep|elbow|french|skull)|skull|crusher|jm press|tate press|(lying|supine).*extension|california", "lying_triceps"),
    (r"bench dip|dip.*(bench|floor|knees bent|chair)|chair dip", "bench_dip"), (r"\bdips?\b", "dip"),
    (r"tricep.*(extension|press)|(overhead|french|sling shot|behind.*(head|neck)).*(extension|tricep)|french press|(triceps?|elbow) extension", "overhead_triceps"),
    # chest and shoulders
    (r"push.?ups?|pushups?|press.?ups?|planche|archer push|body.?up", "push_up"),
    (r"rear.*(delt|fly|lateral|raise)|reverse.*(fly|flye|pec|deck)|back fly|bent.?over.*(raise|lateral|fly)|rhomboid|prone.*(raise|fly)|y.raise|\bt.raise", "rear_fly"),
    (r"(external|internal|cuff|cuban).*(rotat|raise|press)?|hip rotation", "rotator"),
    (r"(lying|incline|decline|bench|floor|dumbbell|dumbbells).*(fly|flye|flies|breeding)", "bench_fly"), (r"fly\b|flyes?|crossover|cross.?over|pec deck|butterfly|chest squeeze|svend|around the world", "fly"),
    (r"front.*raise|raise.*front|forward raise|steering|plate raise", "front_raise"), (r"upright row|upright-row", "upright_row"), (r"shrug", "shrug"),
    (r"(lateral|side|deltoid|power partials|scaption|iron cross).*raise|side laterals|lateral raise|full can|empty can|raise.*overhead", "lateral_raise"),
    (r"leg press|hack squat|sled.*(squat|press)|45.*press|leg wide press", "leg_press"), (r"calf press", "calf_raise"),
    (r"decline.*press|press.*decline", "decline_press"), (r"incline.*press|press.*incline|incline.*(palm|hammer).*bench", "incline_press"),
    (r"(seated|sitting|chair).*(shoulder|military|overhead|arnold|palms).*|(shoulder|military|arnold).*(seated|sitting)|(lever|machine|smith).*(shoulder|military|overhead) press|seated.*press(?!.*chest)|arnold", "shoulder_press"),
    (r"(lever|machine|cable|band|standing).*chest press|(chest|bench) press.*(machine|cable|stand)|(cable|band).*(bench )?press.*chest|standing.*chest", "chest_press"),
    (r"bench press|floor press|board press|chest press|pin press|guillotine|neck press|lying.*press|press.*(floor|ball)|hammer press|squeeze press|reverse.grip press|chain press", "bench_press"),
    (r"(shoulder|military|overhead|push|bradford|bent|sots|bottoms|seesaw|see.saw|para|kettlebell|dumbbell|neck|standing|one.arm|landmine|z).*press|press(es)?$", "overhead_press"),
    # back
    (r"straight.?arm.*(pull|push)|stiff.?arm|arm pulldown.*straight", "straight_pulldown"), (r"assisted.*(pull|chin)|pull.?ups?|chin.?ups?|pullups|\bchins?\b|rope climb|kipping", "pull_up"),
    (r"pull.?down|pull down|lat pull", "pulldown"),
    (r"inverted row|bodyweight.*row|body.?weight.*row|suspended row|australian", "inverted_row"),
    (r"(chest.?supported|incline|lying|prone|bench).*(row|pull)|t.?bar.*(lying|lever)", "row_supported"), (r"(one|single).?arm.*row|row.*(one|single).?arm|renegade|alternating.*row", "row_one_arm"),
    (r"(seated|cable|machine|lever|low|high|band|straight back|elevated|kneeling).*row", "row_seated"), (r"\brows?\b|t.?bar", "row_bent"),
    # legs
    (r"good.?morning", "good_morning"), (r"romanian|stiff|straight.?leg.*(dead|lift)|\brdl\b|single.?leg.*dead|one.?leg.*dead", "rdl"), (r"dead.?lift|rack pull|deficit|trap bar", "deadlift"),
    (r"seated.*(calf|calves)|(calf|calves).*seated", "calf_seated"), (r"calf|calves|heel raise|toe raise|donkey|tibialis", "calf_raise"),
    (r"hip thrust|barbell glute", "hip_thrust"), (r"bridge|hip lift|glute.*(march|squeeze)|butt lift|pelvic|hips? raise.*floor", "glute_bridge"),
    (r"abduct|side leg raise|clam|side.?lying leg|hip.*side|lateral.*(band|walk)|side kick|fire hydrant", "hip_abduction"), (r"adduct|inner thigh|thigh squeeze", "hip_adduction"),
    (r"(leg|hip|glute).*extension.*(hip|cable|band|floor)|hip extension|rear leg|flutter|leg lift.*prone|quadruped|kneeling.*(hip|leg)|standing.*(rear|back).*(leg|hip)", "leg_kickback"),
    (r"leg.?extension|knee extension|sissy|extension.*(leg|quad)", "leg_extension"),
    (r"cossack|side.*(lunge|squat)|\blateral.*(lunge|squat)|archer squat|groiner", "side_lunge"), (r"step.?up|steps?\b", "step_up"),
    (r"lunge|split.*squat|bulgarian|split\b", "lunge"), (r"squat|wall sit|knee bend|pistol|zercher|hack", "squat"),
    # core
    (r"rollout|roll.?out|roller|ab wheel|wheel", "rollout"), (r"hanging|captain|vertical.*(leg|knee)|toes.?to.?bar|parallel bar.*(knee|leg)|chair.*(leg|knee) raise|slingers", "hanging_leg_raise"),
    (r"(kneeling|standing|cable).*crunch|pull.?down.*crunch|crunch.*(kneeling|standing|cable)", "kneeling_crunch"), (r"bicycle|air bike|cross.?body crunch|elbow.to.knee|cocoon", "bicycle"),
    (r"russian|twist|landmine|seated.*rotation|mason|torso rotation|side to side", "twist"), (r"wood ?chop|chop|pallof|lift.*cable|rotation", "woodchop"),
    (r"dead bug|heel tap|heel touch", "dead_bug"), (r"bird.?dog", "bird_dog"), (r"superman|locust|swimmer|prone cobra", "superman"), (r"plank|hollow|vacuum|dragon|suitcase|tuck hold|\bl.sit|bracing", "plank"),
    (r"v.?up|jack.?knife|v.?sit|tuck|pull.?in|double.*crunch", "v_up"), (r"leg raise|knee raise|leg lift|leg.?hip raise|reverse crunch|knee.?in|hip raise|scissor|legs? pull|toe touch|flexion.*hip", "leg_raise"),
    (r"sit.?up|butt.?up|get.?ups?", "sit_up"), (r"crunch|ab\b|abs\b|abdominal", "crunch"),
    (r"neck|head", "neck"), (r"hang", "hang"), (r"circle", "arm_circles"), (r"stretch|pose", "side_reach"), (r"press", "overhead_press"), (r"raise", "lateral_raise"), (r"pull", "row_bent"), (r"extension", "overhead_triceps"),
]
BY_MUSCLE = [(r"chest|pector", "bench_press"), (r"tricep", "overhead_triceps"), (r"bicep", "curl"), (r"forearm", "wrist_curl"), (r"shoulder|delt", "overhead_press"), (r"\blats?\b|latiss|upper back|middle back", "row_bent"),
    (r"trap", "shrug"), (r"lower back|spine|erector", "superman"), (r"hamstr", "rdl"), (r"glute", "glute_bridge"), (r"calves", "calf_raise"), (r"abduct", "hip_abduction"), (r"adduct", "hip_adduction"),
    (r"quad", "squat"), (r"cardio", "high_knees"), (r"neck|levator", "neck"), (r"abs|abdom|serratus|core", "plank")]

NO_GEAR = {"leg_extension", "leg_curl", "leg_curl_seated", "leg_press", "push_up", "handstand_push_up", "dip", "bench_dip", "pull_up", "inverted_row", "scap_push", "hip_abduction", "hip_adduction", "leg_kickback",
    "leg_raise", "hanging_leg_raise", "plank", "side_plank", "mountain_climber", "rollout", "bicycle", "dead_bug", "bird_dog", "superman", "walk", "run", "high_knees", "cycle", "elliptical", "stairs", "jumping_jack", "skip",
    "burpee", "bear_crawl", "push_sled", "foam_roll", "jump", "box_jump", "crunch", "v_up", "hip_flexor", "calf_seated"} | set(list(PATTERNS)[list(PATTERNS).index("arm_circles"):]) - {"pull_apart"}

SETUP = {
    "barbell": "Load the bar evenly, secure the plates and take an even grip.", "dumbbell": "Pick dumbbells you can control for every rep.", "kettlebell": "Grip the kettlebell firmly and keep your wrist straight.",
    "cable": "Set the pulley height, then step away until the cable is tight.", "band": "Anchor the band securely and check it for damage first.", "machine": "Adjust the seat and pads so the machine fits your body.",
    "ball": "Hold the ball firmly with both hands.", "none": "Clear some space and choose a stable surface.",
}
VARIATIONS = [
    (r"\b(one|single).?(arm|hand)\b", "Work one arm at a time and keep your body from turning."), (r"\b(one|single).?leg(ged)?\b", "Work one leg at a time and keep your hips level."),
    (r"alternat", "Switch sides on every rep and finish the same number on both."), (r"close.?grip|narrow", "Use a narrow grip or stance and keep your joints in line."), (r"wide", "Use a wide grip or stance that still feels comfortable."),
    (r"reverse.?grip|underhand|supinat", "Turn your palms towards you and keep your wrists straight."), (r"hammer|neutral|palms?.in", "Keep your palms facing each other."), (r"smith", "The bar path is fixed, so set your position before you unrack."),
    (r"exercise ball|stability ball|bosu", "Steady yourself on the ball before you add load."), (r"decline", "Secure your feet before you lean back."), (r"incline", "Set the angle first and stay in contact with the support."), (r"weighted", "Add weight only after the bodyweight version feels easy."),
]


def first(rules, text):
    return next((name for pattern, name in rules if re.search(pattern, text)), None)


def clean_name(name):
    name = re.sub(r"\(?\b(fe)?male\b\)?|\bv\.? ?\d+\b|\([^)]*\bpov\)|[-–] ?pov\b", "", name, flags=re.I)
    name = name.replace("В°", "°")
    name = re.sub(r"\bRevers\b", "Reverse", name).replace("_", " ")
    name = name.replace("Hug Keens", "Hug Knees")
    name = re.sub(r"(\w)['’]S\b", r"\1's", name)
    return re.sub(r"\s+", " ", name).strip(" -")


def classify(name, category, muscles):
    text, prim = name.lower(), " ".join(muscles).lower()
    special = first(SPECIAL, text)
    if special:
        return special
    if "stretch" in text or "stretch" in category.lower():
        return first(STRETCH, text) or first(STRETCH_BY_MUSCLE, prim) or "side_reach"
    return first(RULES, text) or first(BY_MUSCLE, prim) or "plank"


def gear(name, equipment):
    for text in (name.lower(), equipment.lower()):
        for pattern, kind in ((r"dumbbell|\bdb\b", "dumbbell"), (r"kettlebell", "kettlebell"), (r"barbell|smith|ez.?bar|e-z|trap bar|olympic", "barbell"), (r"cable|pulley", "cable"), (r"\bbands?\b", "band"),
                              (r"medicine ball|slam ball", "ball"), (r"machine|lever|sled", "machine")):
            if re.search(pattern, text):
                return kind
    return "none"


def main():
    source = json.loads((LIBRARY if LIBRARY.exists() else SEED).read_text(encoding="utf-8"))
    drawings, library, seen, usage = {}, [], set(), Counter()

    def animation(name, family, equipment):
        """Draws the movement for this exact name. Identical drawings share one file."""
        movement, kind, text = movement_for(name, family, equipment)
        svg = to_svg(movement, kind)
        file = f"{text}-{hashlib.sha1(svg.encode()).hexdigest()[:8]}"
        drawings[file] = svg
        return text, f"/anim/{file}.svg", position_of(movement)

    for ex in source:
        name = clean_name(ex["name"])
        if name.lower() in seen:
            continue
        seen.add(name.lower())
        muscles, plan = ex["primary_muscles"], ex["is_plan"]
        kind = gear(name, ex["raw_equipment"])
        if name in MOVEMENTS:
            file = MOVEMENTS[name]
            position = "stand"
            pattern = file.split("-")[0]
            picture = f"/anim/{file}.svg"
        else:
            pattern, picture, position = animation(name, classify(name, ex["category"], muscles), ex["raw_equipment"])
        usage[pattern] += 1
        if plan:
            cues = ex["form_cues"]
        else:
            one, two, three, mistake = steps(pattern, position, name)
            extra = [text for rule, text in VARIATIONS if re.search(rule, name.lower())][:1]
            cues = ([] if pattern in NO_GEAR else [SETUP[kind]]) + [one, two, three] + extra + [f"Common mistake: {mistake}."]
        library.append({
            "id": re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"), "name": name, "display_name": name, "category": ex["category"], "body_group": ex["body_group"],
            "equipment": ex["equipment"], "raw_equipment": ex["raw_equipment"], "level": ex["level"], "primary_muscles": muscles, "secondary_muscles": ex["secondary_muscles"],
            "movement": pattern, "images": [picture], "gif_url": picture, "form_cues": cues, "video_query": f"how to do {name} proper form", "is_plan": plan,
        })

    # Animations used directly by the workout screens.
    for file in set(MOVEMENTS.values()):
        pattern, kind = file.split("-")
        drawings[file] = to_svg(PLAN_MOVES[pattern]() if pattern in PLAN_MOVES else PATTERNS[pattern], kind)

    def write(job):
        folder, file = job
        path = folder / f"{file}.svg"
        if not path.exists() or path.read_text(encoding="utf-8") != drawings[file]:
            path.write_text(drawings[file], encoding="utf-8")

    for folder in OUT:
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.svg"):
            if old.stem not in drawings:
                old.unlink()
    with ThreadPoolExecutor(16) as pool:
        list(pool.map(write, [(folder, file) for folder in OUT for file in drawings]))
    size = sum(map(len, drawings.values()))

    library.sort(key=lambda e: (not e["is_plan"], e["name"].lower()))
    LIBRARY.write_text(json.dumps(library, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(library)} exercises, {len(drawings)} animations, {size / len(drawings) / 1024:.1f} KB average, {size / 1048576:.1f} MB total")
    return usage


if __name__ == "__main__":
    main()
