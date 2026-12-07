const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const directory = JSON.parse(fs.readFileSync(path.join(root, 'data', 'dining_directory.json'), 'utf8'));

// A small stand-in for the page: just enough of the DOM for dining.js to build its cards, so the text can be checked.
class FakeText {
  constructor(text) { this.textContent = String(text); }
}
class FakeNode {
  constructor(tag = 'div') {
    Object.assign(this, { tag, children: [], className: '', dataset: {}, attrs: {}, listeners: {}, own: '', hidden: false, disabled: false, value: '', style: {} });
  }
  get options() { return this.children; }
  get textContent() { return this.own + this.children.map((child) => child.textContent).join(''); }
  set textContent(value) { this.children = []; this.own = String(value); }
  append(...items) { this.children.push(...items.map((item) => (typeof item === 'string' ? new FakeText(item) : item))); }
  prepend(...items) { this.children.unshift(...items.map((item) => (typeof item === 'string' ? new FakeText(item) : item))); }
  replaceChildren(...items) { this.children = []; this.append(...items); }
  setAttribute(name, value) { this.attrs[name] = String(value); }
  getAttribute(name) { return this.attrs[name]; }
  addEventListener(type, listener) { (this.listeners[type] ??= []).push(listener); }
  querySelector() { return null; }
  querySelectorAll() { return []; }
  toggleAttribute() {}
  remove() {}
  focus() {}
  withClass(name) {
    const found = [];
    const visit = (node) => {
      if (node instanceof FakeNode) {
        if (node.className.split(' ').includes(name)) found.push(node);
        node.children.forEach(visit);
      }
    };
    visit(this);
    return found;
  }
}

async function loadDiningPage(values = {}) {
  const nodes = new Map();
  const byId = (id) => {
    if (!nodes.has(id)) nodes.set(id, new FakeNode());
    return nodes.get(id);
  };
  const form = byId('dining-form');
  const submit = new FakeNode('button');
  form.querySelector = () => submit;
  form.elements = {
    ceiling: new FakeNode('input'),
    radius: { options: ['1', '2', '3', '5'].map((value) => ({ value })) },
    vegetables: { checked: false },
    category: new FakeNode('select'),
  };
  const formValues = { station: '田無駅周辺', radius: '2', ceiling: '', category: '', kind: '', sort: 'distance', ...values };
  form.elements.ceiling.value = formValues.ceiling;
  const chips = ['500', '700', '1000', ''].map((amount) => {
    const chip = new FakeNode('button');
    chip.dataset.ceiling = amount;
    return chip;
  });
  const page = vm.createContext({
    console,
    byId,
    siteLanguage: 'ja',
    t: (text, ...items) => text.replace(/\{(\d+)\}/g, (match, index) => items[index] ?? match),
    element: (tag, className, content) => {
      const node = new FakeNode(tag);
      if (className) node.className = className;
      if (content !== undefined) node.textContent = content;
      return node;
    },
    link: (href, text, className = '') => {
      const node = page.element('a', className, text);
      node.href = href;
      return node;
    },
    action: (text, listener, className) => {
      const node = page.element('button', className, text);
      node.addEventListener('click', listener);
      return node;
    },
    document: {
      createTextNode: (text) => new FakeText(text),
      querySelectorAll: () => chips,
      addEventListener() {},
    },
    window: { matchMedia: () => ({ matches: false }) },
    navigator: {},
    Option: function (label, value = label) { return Object.assign(new FakeNode('option'), { own: label, value }); },
    FormData: function () {
      return {
        get: (name) => formValues[name] ?? null,
        has: (name) => name === 'vegetables' && Boolean(formValues.vegetables),
      };
    },
    URLSearchParams,
    fetch: async () => ({ ok: true, json: async () => directory }),
  });
  byId('dining-station').value = formValues.station;
  vm.runInContext(fs.readFileSync(path.join(root, 'dining.js'), 'utf8'), page, { filename: 'dining.js' });
  await new Promise((resolve) => setTimeout(resolve, 20));
  return { page, byId, chips, formValues, results: byId('dining-results') };
}

test('the chain list shows a summary, a nearest and a cheapest mark, and walking minutes', async () => {
  const { byId, results } = await loadDiningPage({ kind: 'chain' });
  const cards = results.withClass('dining-card');
  assert.ok(cards.length >= 2);
  const summary = results.withClass('dining-summary')[0].textContent;
  assert.ok(summary.includes('条件に合う店') && summary.includes('いちばん安い例') && summary.includes('いちばん近い店'));
  assert.ok(summary.includes(cards.length + '店'));
  const marks = (label) => results.withClass('tag-highlight').filter((tag) => tag.textContent === label).length;
  assert.equal(marks('いちばん近い'), 1);
  assert.equal(marks('いちばん安い'), 1);
  for (const card of cards) {
    assert.match(card.withClass('dining-where')[0].textContent, /徒歩約\d+分/);
    assert.ok(card.withClass('dining-price').length >= 1);
  }
  const chains = new Set(directory.places.map((place) => place.group)).size;
  assert.ok(byId('dining-coverage').textContent.includes(
    `個人店${directory.local_places.length}店と、チェーン店${directory.places.length}店舗（${chains}チェーン）`));
});

test('with a budget every listed price fits it, and the leftover is shown', async () => {
  const { results } = await loadDiningPage({ ceiling: '400' });
  const prices = results.withClass('dining-price').map((node) => Number(node.textContent.replace(/\D/g, '')));
  assert.ok(prices.length > 0);
  assert.ok(prices.every((price) => price <= 400));
  assert.ok(results.withClass('dining-meal-notes').some((notes) => /予算まであと\d+円|予算ちょうど/.test(notes.textContent)));
});

test('a single result carries no nearest or cheapest mark, and walking time is never zero', async () => {
  const { page, results } = await loadDiningPage({ station: '武蔵境駅周辺', category: 'うどん', radius: '1' });
  assert.equal(results.withClass('dining-card').length, 1);
  assert.equal(results.withClass('tag-highlight').length, 0);
  assert.equal(vm.runInContext('walkingMinutes(0)', page), 1);
  assert.equal(vm.runInContext('walkingMinutes(1)', page), 16);
  assert.equal(vm.runInContext('distanceText(1.234)', page), '出発点から直線 約1.2km');
  assert.equal(vm.runInContext('distanceText(0.45)', page), '出発点から直線 約450m');
});

test('independent shops come first, with hours, a phone link and no invented price', async () => {
  const { results } = await loadDiningPage({ kind: 'local' });
  const cards = results.withClass('dining-card');
  assert.ok(cards.length >= 5);
  assert.equal(results.withClass('dining-price').length, 0);
  assert.match(results.withClass('dining-section-title')[0].textContent, new RegExp(`地元の個人店（${cards.length}店）`));
  assert.ok(results.withClass('dining-summary')[0].textContent.includes('なし'));
  const distances = cards.map((card) => Number(/約(\d+)分/.exec(card.withClass('dining-where')[0].textContent)[1]));
  assert.deepEqual(distances, [...distances].sort((a, b) => a - b));
  for (const card of cards) {
    const text = card.textContent;
    assert.ok(text.includes('営業時間') && text.includes('定休日') && text.includes('住所'));
    assert.equal(card.withClass('dining-unknown').length, 1);
    assert.ok(text.includes('Google マップで店名を検索') && text.includes('東京都の登録ページ'));
  }
});

test('with a budget independent shops are still listed, and are never called affordable', async () => {
  const { results } = await loadDiningPage({ ceiling: '400' });
  const local = results.withClass('dining-local');
  assert.ok(local.length > 0);
  for (const card of local) {
    assert.equal(card.withClass('dining-price').length, 0);
    assert.doesNotMatch(card.textContent, /予算まであと|予算ちょうど/);
    assert.match(card.withClass('dining-unknown')[0].textContent, /価格は未確認/);
  }
  const titles = results.withClass('dining-section-title').map((node) => node.textContent);
  assert.ok(titles.some((title) => title.startsWith('地元の個人店')));
});

test('the vegetable and cuisine filters apply to independent shops too', async () => {
  const vegetables = await loadDiningPage({ kind: 'local', vegetables: true });
  const cards = vegetables.results.withClass('dining-local');
  assert.ok(cards.length > 0);
  assert.ok(cards.every((card) => card.textContent.includes('野菜たっぷりのメニュー')));
  const japanese = await loadDiningPage({ kind: 'local', category: '和食', radius: '5' });
  const kinds = japanese.results.withClass('dining-local');
  assert.ok(kinds.length > 0);
  assert.ok(kinds.every((card) => card.withClass('tag-kind')[0].textContent.includes('和食')));
});

test('English shows the shop English name, hours and menu', async () => {
  const { page } = await loadDiningPage();
  page.siteLanguage = 'en';
  const first = directory.local_places[0];
  assert.equal(vm.runInContext('placeName(diningDirectory.local_places[0])', page), first.name_en);
  assert.equal(vm.runInContext("localText(diningDirectory.local_places[0], 'hours')", page), first.hours_en);
  assert.equal(vm.runInContext('menuTitle(diningDirectory.local_places[0].menus[0])', page), first.menus[0].title_en);
  assert.equal(vm.runInContext('placeName(diningDirectory.places[0])', page), directory.places[0].name);
});

test('every independent shop record is complete and sits in the covered area', () => {
  const efforts = new Set(['veg', 'balance', 'salt', 'senior']);
  const salt = new Set(['care', 'seasoning', 'side', 'pickles']);
  const known = new Set([...Object.values(directory.categories), '和食', 'カフェ・軽食']);
  const ids = new Set();
  assert.match(directory.local_source.url, /^https:\/\/www\.hokeniryo\.metro\.tokyo\.lg\.jp\//);
  assert.match(directory.local_source.checked_on, /^\d{4}-\d{2}-\d{2}$/);
  for (const place of directory.local_places) {
    assert.ok(!ids.has(place.id), place.id + ' is listed twice');
    ids.add(place.id);
    for (const field of ['name', 'name_en', 'address', 'category', 'hours', 'hours_en', 'closed', 'closed_en', 'url']) {
      assert.ok(typeof place[field] === 'string' && place[field].trim(), `${place.id} needs ${field}`);
    }
    assert.ok(known.has(place.category), `${place.id} has an unknown category`);
    assert.ok(place.lat > 35.65 && place.lat < 35.8 && place.lon > 139.4 && place.lon < 139.6, `${place.id} is outside the area`);
    assert.match(place.url, /^https:\/\/www\.tokyo-walkingmap\.metro\.tokyo\.lg\.jp\/area_guide\/kyoryoku\/\d+$/);
    assert.ok(!place.phone || /^\d{2,4}-\d{2,4}-\d{4}$/.test(place.phone), `${place.id} phone looks wrong`);
    assert.ok(place.efforts.length > 0 && place.efforts.every((effort) => efforts.has(effort)));
    assert.ok(place.salt.every((item) => salt.has(item)));
    assert.equal(place.efforts.includes('salt'), place.salt.length > 0);
    assert.equal(place.efforts.includes('veg'), place.menus.some((menu) => menu.kind === 'veg'));
    assert.equal(place.efforts.includes('balance'), place.menus.some((menu) => menu.kind === 'balance'));
    for (const menu of place.menus) assert.ok(menu.title && menu.title_en);
    assert.equal(Boolean(place.note), Boolean(place.note_en));
    assert.ok(!('price' in place) && !('meals' in place), `${place.id} must not carry an unverified price`);
  }
});
