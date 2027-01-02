// colours and wear of the realistic cast
export const TOON = { aarav: { toon: 1, tired: .15, skin: '#9a7660', cloth: '#6f87ad', iris: .80 }, papa: { toon: 1, skin: '#80604e', cloth: '#6f7f68', iris: .88 }, maa: { toon: 1, iris: .82, skin: '#a07a64' } }, EYE0 = { aarav: 1.277, papa: 1.593, maa: 1.471, kaka: 1.52 };
export const CAST = { aarav: { skin: '#86604a', cloth: '#7d8798', pattern: 'stripe', pant: '#4b505c', tired: .55 }, papa: { skin: '#70503e', cloth: '#6d7468', pattern: 'check', pant: '#2c2a28', tired: .8, pore: 1.5 }, maa: { skin: '#8a6450', cloth: '#6e1420', pant: '#6e1420', tired: .6 }, kaka: { skin: '#7a5744', cloth: '#d8cdb4', pattern: 'plain', pant: '#4a4038', tired: .6, pore: 1.4 } };
// alternative casts: s1 film, s2 puppet, s3 round
// look B with every small thing in place
export const FINE = { aarav: { fine: 1, skin: '#96765f', iris: 1, lip: '#8a4a3e', cry: 1, age: 0, water: .35, tired: .5, eye: '#c9c0b6', trim: '#3c4454', trimCloth: '#59637a' }, papa: { fine: 1, skin: '#7d6453', iris: 1, lip: '#6a3a32', age: 1, tired: .9, grey: .30, water: 0, eye: '#bdb2a4', trim: '#4f5549' }, maa: { fine: 1, water: 1, milky: 1, tarnish: 1, eyeFlat: 0, trim: '#3c1012' } };
export const SETS = {
  F: { dir: 's1', aarav: { skin: '#a67c60', cloth: '#c08a34', pattern: 'plain', pant: '#e4dccb', trim: '#7a3f1c', iris: .78, tired: .1, eye: '#e9e4dc', lipMix: .4, hairLit: '#2c1a11' }, papa: { skin: '#8d6650', cloth: '#a9b8c6', pattern: 'plain', trim: '#8a9aa8', iris: .86, tired: .45, eye: '#ddd6cc', lipMix: .35, hairLit: '#221712' }, maa: { eyeFlat: 1, eye: '#dfe4de' } },
  G: { dir: 's2', aarav: { skin: '#a27a62', cloth: '#4d5a6e', pattern: 'stripe', trim: '#2a303c', iris: 1.05, pupil: .05, tired: 1.1, eye: '#f2efe8', lipMix: .3, hairLit: '#1a1414' }, papa: { skin: '#8a6550', cloth: '#5a4636', pattern: 'check', trim: '#2c211a', iris: 1.1, tired: 1.2, eye: '#e9e4da', lipMix: .3, hairLit: '#2e2a28' }, maa: { eyeFlat: 1, eye: '#050505' } },
  H: { dir: 's3', aarav: { skin: '#94684c', cloth: '#3f7f78', pattern: 'plain', trim: '#e0c27a', iris: .82, tired: .1, eye: '#ebe6de', lipMix: .4, hairLit: '#1c120d' }, papa: { skin: '#7d563f', cloth: '#e0d9c8', pattern: 'plain', trim: '#b9a888', iris: .9, tired: .35, eye: '#ddd6cc', lipMix: .35, hairLit: '#191210' }, maa: { eye: '#dfe6e6', pin: 1, hairLit: '#0b0a0a' } },
  // the chosen cartoon cast
  K: { dir: 'hero', aarav: { hard: 1, skin: '#b08466', cloth: '#d0872a', pattern: 'plain', pant: '#e8e0cf', trim: '#7d1f1c', trimCloth: '#8c2a22', iris: .86, tired: .15, eye: '#f0ebe2', lip: '#a4584a', lipMix: .45, hairLit: '#33201a' }, papa: { hard: 1, skin: '#94694f', cloth: '#5e7d93', pattern: 'check', trim: '#3c5363', iris: .9, tired: .55, eye: '#e6dfd4', lip: '#7c4638', lipMix: .35, hairLit: '#241815' }, kaka: { hard: 1, skin: '#9c6e52', cloth: '#dccfae', pattern: 'stripe', trim: '#8d7a54', iris: .9, tired: .5, eye: '#e9e2d6', lip: '#8a5040', lipMix: .35, hair: '#e6e1d6', hairLit: '#e9e4da' }, maa: { hard: 1, eye: '#eaf4f4', pin: 1, pupil: .03, veil: '#d3d8d6', cloth: '#7e1a22', pant: '#7e1a22', trim: '#c89a3c', hairLit: '#0d0c10' } },
};

// feelings, as mixes of the face movements in human.py
export const EXPR = {
  calm: {},
  dar: { wide: 1, sad: 1, up: .25, grim: .40, frown: .55, open: .20 }, // fear
  cheekh: { wide: 1.1, sad: .8, up: .5, open: 1, grim: .25 }, // scream
  hairani: { up: 1, wide: 1, open: .5, round: .5 }, // surprise
  rona: { sad: 1.15, squint: .55, frown: .62, grim: .12, open: .14 }, // crying
  khushi: { smile: 1, up: .35, squint: .30, open: .16 }, // joy
  gussa: { down: 1, squint: .4, sneer: .35, frown: .55 }, // anger
  shak: { down: .5, squint: .55, press: .5, look: [.25, 0] }, // doubt
};
