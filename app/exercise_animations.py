"""Animation for each plan exercise. Files are drawn by scripts/build_library.py."""

PLAN_ANIMATIONS = {
    # Strength
    "Bench press": "bench_press-barbell", "incline DB press": "incline_press-dumbbell", "machine chest press": "chest_press-machine", "lateral raise": "lateral_raise-dumbbell",
    "triceps pushdown": "pushdown-cable", "Lat pulldown": "pulldown-cable", "seated cable row": "row_seated-cable", "chest-supported row": "row_supported-dumbbell", "face pull": "face_pull-cable",
    "DB curl": "curl-dumbbell", "hammer curl": "hammer_curl-dumbbell", "Squat or goblet squat": "squat-kettlebell", "leg press": "leg_press-none", "Romanian deadlift": "rdl-barbell", "leg curl": "leg_curl-none",
    "calf raise": "calf_raise-dumbbell", "Shoulder press": "shoulder_press-dumbbell", "incline chest press": "incline_press-machine", "cable/pec fly": "fly-cable", "rope pushdown": "rope_pushdown-rope",
    "Assisted pull-up": "assisted_pull_up-band", "one-arm DB row": "row_one_arm-dumbbell", "close-grip pulldown": "close_pulldown-cable", "reverse pec deck": "reverse_pec_deck-machine", "EZ curl": "ez_curl-ez", "cable curl": "curl-cable",
    "Leg press or hack squat": "leg_press-none", "split squat": "lunge-dumbbell", "hip thrust": "hip_thrust-barbell", "seated leg curl": "leg_curl_seated-none",
    # Warm-up, cardio, conditioning and stretches
    "arm circles": "arm_circles-none", "shoulder circles": "shoulder_circles-none", "cat-cow": "cat_cow-none", "dead hang": "hang-none", "glute bridge": "glute_bridge-none", "leg swings": "leg_swing-none",
    "hip 90/90": "hip_9090-none", "wrist mobility": "wrist-none", "treadmill": "treadmill-none", "cross trainer": "elliptical-none", "cycle": "cycle-none", "push-ups": "push_up-none", "plank": "plank-none",
    "mountain climbers": "mountain_climber-none", "jumping jacks": "jumping_jack-none", "high knees": "high_knees-none", "stepper": "step_up-none", "stepper side steps": "side_step-none", "bodyweight squat": "squat-none",
    "skipping": "skip-none", "skipping without rope": "no_rope_skip-none", "doorway chest stretch": "chest_stretch-none", "overhead triceps": "triceps_stretch-none", "cross-body shoulder stretch": "cross_body-none",
    "child's pose": "childs_pose-none", "rack lat stretch": "rack_lat-none", "bicep wall stretch": "biceps_wall-none", "quad stretch": "quad_stretch-none", "hip flexor lunge stretch": "hip_flexor-none",
    "hamstring stretch": "hamstring_stretch-none", "calf wall stretch": "calf_stretch-none", "pigeon pose": "pigeon-none", "butterfly stretch": "butterfly-none", "spinal twist": "lying_twist-none",
    "band pull-aparts": "pull_apart-band", "scapular push-ups": "scap_push-none", "thoracic rotations": "thread_needle-none", "walking knee hugs": "knee_hug-none", "cossack lunges": "side_lunge-none",
    "seated forward fold": "hamstring_stretch-none", "cooldown walk": "walk-none", "downward dog": "down_dog-none", "neck mobility": "neck-none", "standing side bends": "side_reach-none", "savasana": "breathing-none",
}


def animation_url(key):
    return f"/anim/{PLAN_ANIMATIONS[key]}.svg"


def _movements():
    from app.exercise_media import EXERCISE_MEDIA_DATABASE, STRETCHES_AND_CARDIO_DATABASE
    return {item["display_name"]: PLAN_ANIMATIONS[key] for db in (EXERCISE_MEDIA_DATABASE, STRETCHES_AND_CARDIO_DATABASE) for key, item in db.items()}


def __getattr__(name):
    if name == "MOVEMENTS":  # display name -> animation, for the library builder
        return _movements()
    raise AttributeError(name)
