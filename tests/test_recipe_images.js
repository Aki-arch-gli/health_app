const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

// Dishes added after the photo set was made. Their photos have to be made outside this repository (the app shows
// "Photo coming soon" until then). Delete an id from this list once its JPEG is added; an id left here is harmless.
const awaitingPhoto = new Set([
  'tofu-egg-toji', 'chicken-cabbage-steam', 'atsuage-cabbage-miso', 'chikuwa-egg',
  'chicken-daikon', 'mackerel-moyashi', 'tofu-champuru', 'moyashi-nira-namul',
  'miso-hakusai', 'daikon-carrot-nimono', 'edamame-rice', 'mushroom-rice',
  'salmon-herb', 'salmon-teriyaki', 'salmon-chanchan', 'buri-teriyaki',
  'buri-daikon', 'tai-acqua', 'saba-miso', 'aji-nanban',
  'kajiki-tomato', 'shrimp-garlic', 'shrimp-tomato', 'scallop-saute',
  'squid-pepper', 'asari-sakamushi', 'seafood-saute', 'ika-daikon',
  'chicken-herb-roast', 'chicken-tomato-stew', 'chicken-kinoko-sakamushi', 'chicken-negi-shio',
  'teba-sappari', 'chicken-milk-stew', 'chicken-chikuzen', 'pork-hire-herb',
  'pork-shabu-salad', 'tonjiru', 'beef-steak-onion', 'beef-pepper-itame',
  'beef-sukiyaki', 'meatball-tomato', 'pepper-nikuzume', 'cabbage-roll-tomato',
  'chawanmushi-full', 'shrimp-egg-itame', 'tofu-tomato-cheese', 'chicken-chickpea-spice',
  'salmon-cream-stew', 'kenchin-style', 'salmon-tofu-nabe', 'broccoli-garlic',
  'tomato-cheese', 'kinoko-marinade', 'pumpkin-yogurt', 'spinach-kinoko-saute',
  'kinpira-gobo', 'nasu-tomato-marinade', 'renkon-amazu', 'kinoko-suimono',
  'avocado-tomato',
]);

test('every public recipe has a distinct JPEG for its recipe ID, except the dishes still awaiting a photo', () => {
  const root = path.join(__dirname, '..');
  const recipes = vm.runInNewContext(
    fs.readFileSync(path.join(root, 'recipes.js'), 'utf8') + '\nrecipes;',
  );
  const dishes = Object.values(recipes).flat();
  assert.equal(new Set(dishes.map(({ id }) => id)).size, dishes.length);
  const known = new Set(dishes.map(({ id }) => id));
  assert.deepEqual([...awaitingPhoto].filter((id) => !known.has(id)), [], 'the awaiting list names a dish that does not exist');
  const images = new Set();
  for (const { id } of dishes) {
    assert.match(id, /^[a-z0-9-]+$/);
    const file = path.join(root, 'assets', 'dishes', id + '.jpg');
    if (awaitingPhoto.has(id) && !fs.existsSync(file)) continue;
    const image = fs.readFileSync(file);
    assert.equal(image.readUInt16BE(0), 0xffd8, id + ' is not a JPEG');
    const hash = createHash('sha256').update(image).digest('hex');
    assert.ok(!images.has(hash), id + ' reuses another recipe image');
    images.add(hash);
  }
});
