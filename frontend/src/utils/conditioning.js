// Pre-mapped media thumbnails and cues for conditioning & cardio drills
export const CONDITIONING_MEDIA = {
  stepper: {
    display_name: 'Aerobic Stepper / Side Steps',
    gif_url: '/anim/step_up-none.svg',
    images: ['/anim/step_up-none.svg'],
    category: 'Conditioning',
    equipment: 'Stepper / Low Box',
    primary_muscles: ['Glutes', 'Quads', 'Calves'],
    form_cues: [
      'Keep your chest upright and core braced.',
      'Step up cleanly driving through your whole foot, not just the toes.',
      'Controlled cadence with soft landings.',
    ],
    video_query: 'aerobic stepper step ups form',
  },
  'mountain climber': {
    display_name: 'Mountain Climbers',
    gif_url: '/anim/mountain_climber-none.svg',
    images: ['/anim/mountain_climber-none.svg'],
    category: 'Core & Cardio',
    equipment: 'Floor / Mat',
    primary_muscles: ['Core & Hip Flexors', 'Abdominals'],
    form_cues: [
      'Maintain high plank position with hands under shoulders.',
      'Drive knees alternately towards chest in a smooth, controlled rhythm.',
      'Do not let your hips pike high or sag low.',
    ],
    video_query: 'mountain climbers proper form',
  },
  push: {
    display_name: 'Standard Push-Ups',
    gif_url: '/anim/push_up-none.svg',
    images: ['/anim/push_up-none.svg'],
    category: 'Bodyweight Strength',
    equipment: 'Floor',
    primary_muscles: ['Chest', 'Triceps', 'Shoulders'],
    form_cues: [
      'Hands slightly wider than shoulders.',
      'Lower your chest with elbows tucked at a 45-degree angle.',
      'Push the floor away firmly to full lockout.',
    ],
    video_query: 'push up form cues',
  },
  plank: {
    display_name: 'Forearm Plank',
    gif_url: '/anim/plank-none.svg',
    images: ['/anim/plank-none.svg'],
    category: 'Core Stability',
    equipment: 'Mat',
    primary_muscles: ['Transverse Abdominis', 'Core'],
    form_cues: [
      'Elbows directly under shoulders.',
      'Squeeze glutes and brace abdominal wall tightly.',
      'Keep your spine straight from head to heels.',
    ],
    video_query: 'how to plank proper form',
  },
  jack: {
    display_name: 'Jumping Jacks (or Step Jacks)',
    gif_url: '/anim/jumping_jack-none.svg',
    images: ['/anim/jumping_jack-none.svg'],
    category: 'Aerobic Warmup',
    equipment: 'Bodyweight',
    primary_muscles: ['Calves', 'Cardiovascular Endurance'],
    form_cues: [
      'Land softly on the balls of your feet.',
      'If feeling joint impact, switch to low-impact side step jacks.',
      'Keep breathing steady throughout.',
    ],
    video_query: 'jumping jacks exercise form',
  },
  squat: {
    display_name: 'Bodyweight Air Squats',
    gif_url: '/anim/squat-none.svg',
    images: ['/anim/squat-none.svg'],
    category: 'Bodyweight Strength',
    equipment: 'Bodyweight',
    primary_muscles: ['Quads', 'Glutes'],
    form_cues: [
      'Feet shoulder-width apart with toes flared slightly.',
      'Sit back and down as if into a chair.',
      'Knees track over toes, chest stays elevated.',
    ],
    video_query: 'bodyweight air squat form',
  },
  skip: {
    display_name: 'Shadow Rope Skipping',
    gif_url: '/anim/skip-none.svg',
    images: ['/anim/skip-none.svg'],
    category: 'Aerobic Footwork',
    equipment: 'Bodyweight',
    primary_muscles: ['Calves', 'Cardio Endurance'],
    form_cues: [
      'Bounce lightly on the balls of your feet.',
      'Rotate wrists as if turning a rope.',
      'Keep knees soft and absorb impact gently.',
    ],
    video_query: 'shadow jump rope workout',
  },
  knee: {
    display_name: 'High Knees / Marching',
    gif_url: '/anim/high_knees-none.svg',
    images: ['/anim/high_knees-none.svg'],
    category: 'Cardio & Mobility',
    equipment: 'Bodyweight',
    primary_muscles: ['Hip Flexors', 'Abdominals'],
    form_cues: [
      'Drive knees up to hip height with an athletic rhythm.',
      'Keep torso tall and pump arms opposite legs.',
      'March with high knees if avoiding impact.',
    ],
    video_query: 'high knees exercise form',
  },
  'cross trainer': {
    display_name: 'Cross Trainer (Elliptical)',
    gif_url: '/anim/elliptical-none.svg',
    images: ['/anim/elliptical-none.svg'],
    category: 'Low-Impact Cardio',
    equipment: 'Elliptical Cross Trainer',
    primary_muscles: ['Cardiovascular System', 'Full Body Endurance'],
    form_cues: [
      'Maintain steady smooth gliding stride.',
      'Hold handles lightly and distribute effort between arms and legs.',
      'Keep upright posture without leaning forward.',
    ],
    video_query: 'cross trainer elliptical workout form',
  },
  treadmill: {
    display_name: 'Treadmill Incline / Brisk Walk',
    gif_url: '/anim/treadmill-none.svg',
    images: ['/anim/treadmill-none.svg'],
    category: 'Aerobic Cardio',
    equipment: 'Treadmill',
    primary_muscles: ['Cardiovascular System', 'Leg Endurance'],
    form_cues: [
      'Maintain upright posture with natural arm swing.',
      'Set gentle 2-4% incline to protect knees and increase calorie burn.',
      'Brisk, sustainable breathing pace.',
    ],
    video_query: 'treadmill brisk incline walk',
  },
  cycle: {
    display_name: 'Stationary Cycling',
    gif_url: '/anim/cycle-none.svg',
    images: ['/anim/cycle-none.svg'],
    category: 'Low-Impact Cardio',
    equipment: 'Stationary Bike',
    primary_muscles: ['Quads', 'Hamstrings', 'Cardio'],
    form_cues: [
      'Adjust saddle so knee has a slight bend at bottom of pedal stroke.',
      'Keep cadence steady between 70-85 RPM.',
      'Maintain relaxed grip on handlebars.',
    ],
    video_query: 'stationary bike cycling form',
  },
  walk: {
    display_name: 'Easy Recovery Walk',
    gif_url: '/anim/walk-none.svg',
    images: ['/anim/walk-none.svg'],
    category: 'Active Recovery',
    equipment: 'Treadmill / Outdoors',
    primary_muscles: ['Aerobic Conditioning', 'Calves'],
    form_cues: [
      'Brisk, relaxed arm swing and deep diaphragmatic breathing.',
      'Smooth heel-to-toe roll with every stride.',
      'Focus on oxygen flow and joint decompression.',
    ],
    video_query: 'brisk walking active recovery',
  },
};

export function parseConditioningAndCardio(day) {
  if (!day) return [];

  const items = [];

  // 1. Conditioning
  const condRaw = day.bodyweight_conditioning || '';
  if (
    condRaw &&
    !condRaw.toLowerCase().includes('no conditioning') &&
    !condRaw.toLowerCase().includes('optional relaxed walk')
  ) {
    let clean = condRaw.replace(/^\d+\s+easy\s+rounds:\s*/i, '');
    clean = clean.replace(/Rest as needed\.?/i, '');
    const parts = clean.split(';').map((p) => p.trim()).filter(Boolean);

    parts.forEach((p, idx) => {
      const s = p.replace(/^[ .;]+|[ .;]+$/g, '');
      if (!s || s.toLowerCase().includes('optional') || s.toLowerCase().startsWith('skip ')) return;

      const m = s.match(/(\d+[\s\u00d7xX*–-]\S+.*|\d+\s*(?:sec|min|each|reps?).*)/i);
      let name = s;
      let presc = '2–3 rounds controlled';
      if (m) {
        name = s.slice(0, m.index).replace(/[:;,]+$/, '').trim();
        presc = s.slice(m.index).replace(/[ .;]+$/, '').trim();
      }

      const lower = name.toLowerCase();
      let mediaKey = Object.keys(CONDITIONING_MEDIA).find((k) => lower.includes(k)) || 'stepper';
      const media = CONDITIONING_MEDIA[mediaKey];

      items.push({
        id: `cond_${idx}`,
        type: 'conditioning',
        index: idx,
        name: media?.display_name || name.charAt(0).toUpperCase() + name.slice(1),
        prescription: presc,
        calories: 35,
        media: media || { display_name: name },
        gif_url: media?.gif_url || media?.images?.[0] || '',
      });
    });
  }

  // 2. Cardio
  const cardioRaw = day.cardio || '';
  if (
    cardioRaw &&
    !cardioRaw.toLowerCase().includes('none') &&
    !cardioRaw.toLowerCase().includes('optional relaxed')
  ) {
    const s = cardioRaw.replace(/^[ .;]+|[ .;]+$/g, '');
    const m = s.match(/(\d+[\s\u00d7xX*–-].*)/i);
    let name = s;
    let presc = '15–20 min steady';
    if (m) {
      name = s.slice(0, m.index).replace(/[:;,]+$/, '').trim();
      presc = s.slice(m.index).replace(/[ .;]+$/, '').trim();
    }

    const lower = name.toLowerCase();
    let mediaKey = 'treadmill';
    if (lower.includes('cross') || lower.includes('trainer') || lower.includes('elliptical')) {
      mediaKey = 'cross trainer';
    } else if (lower.includes('cycle') || lower.includes('bike')) {
      mediaKey = 'cycle';
    } else if (lower.includes('walk')) {
      mediaKey = 'walk';
    }
    const media = CONDITIONING_MEDIA[mediaKey];

    items.push({
      id: 'cardio_0',
      type: 'cardio',
      index: 0,
      name: media?.display_name || name.charAt(0).toUpperCase() + name.slice(1),
      prescription: presc,
      calories: 75,
      media: media || { display_name: name },
      gif_url: media?.gif_url || media?.images?.[0] || '',
    });
  }

  return items;
}

