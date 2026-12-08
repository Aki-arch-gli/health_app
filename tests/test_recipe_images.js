const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

// Dishes added after the photo set was made. Their photos have to be made outside this repository (the app shows
// "Photo coming soon" until then). The ids are listed in awaiting_photos.txt, one per line. Delete an id from that file
// once its JPEG is added; an id left there is harmless (a photo that exists is still checked).
const awaitingPhoto = new Set(fs.readFileSync(path.join(__dirname, 'awaiting_photos.txt'), 'utf8').split(/\r?\n/).filter(Boolean));

test('every public recipe has a distinct JPEG for its recipe ID, except the dishes still awaiting a photo', () => {
  const root = path.join(__dirname, '..');
  const recipes = vm.runInNewContext(
    fs.readFileSync(path.join(root, 'recipes.js'), 'utf8') + '\nrecipes;',
  );
  // 'included' is not a dish: it stands for the starch that a one-dish meal already contains, so it has no photo.
  const dishes = Object.values(recipes).flat().filter(({ id }) => id !== 'included');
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
