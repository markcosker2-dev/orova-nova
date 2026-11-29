// A cartoon face for a person in a scene: `node engine/faces.js <seed> [male|female]` prints an SVG.
// Faces come from DiceBear's "avataaars" style (design by Pablo Stanley, free for personal and commercial use);
// the seed picks hair, skin, clothes and background, so the same name always gets the same face. Not a likeness.
const { createAvatar } = require('@dicebear/core');
const { avataaars } = require('@dicebear/collection');

const seed = process.argv[2] || 'person', look = process.argv[3] === 'female' ? 'female' : 'male';
let h = 0; for (const c of seed) h = (h * 31 + c.charCodeAt(0)) >>> 0;
const pick = (a, k) => [a[(h >>> (k * 3)) % a.length]];

const tops = look === 'female'
  ? ['straight01', 'straight02', 'bob', 'bun', 'curly', 'curvy', 'longButNotTooLong', 'bigHair', 'miaWallace', 'frida']
  : ['shortCurly', 'shortFlat', 'shortRound', 'shortWaved', 'theCaesar', 'sides', 'dreads01', 'shaggy', 'theCaesarAndSidePart'];
const opts = {
  seed, radius: 50, topProbability: 100,
  eyes: ['happy'], eyebrows: ['defaultNatural'], mouth: ['smile'],
  top: pick(tops, 0),
  hairColor: pick(['2c1b18', '4a312c', '724133', 'a55728', 'b58143', 'd6b370'], 1),
  skinColor: pick(['ffdbb4', 'edb98a', 'd08b5b', 'ae5d29', '614335'], 2),
  clothing: pick(['blazerAndShirt', 'blazerAndSweater', 'collarAndSweater', 'hoodie', 'shirtCrewNeck', 'shirtVNeck'], 3),
  clothesColor: pick(['262e33', '25557c', '5199e4', 'e6e6e6', '3c4f5c', 'ff5c5c', 'a7ffc4'], 4),
  backgroundColor: pick(['e5372d', 'ff8a3d', '4f7cff', '2fbf6a', '8957e5', 'ffd166', '3c4f5c', '20c3d0'], 5),
  accessoriesProbability: (h % 4 === 0) ? 100 : 0, accessories: ['prescription02'],
  facialHairProbability: look === 'male' && h % 3 === 0 ? 100 : 0, facialHair: ['beardLight'], facialHairColor: pick(['2c1b18', '4a312c', '724133'], 1),
};
process.stdout.write(createAvatar(avataaars, opts).toString());
