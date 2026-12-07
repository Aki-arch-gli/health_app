const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const indexHtml = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const diningSource = fs.readFileSync(path.join(root, 'dining.js'), 'utf8');
const diningHtml = indexHtml.slice(indexHtml.indexOf('<details id="dining"'), indexHtml.indexOf('<details id="consult"'));

// A small stand-in for the page: just enough of the DOM for dining.js to build its links, so they can be checked.
class FakeText {
  constructor(text) { this.textContent = String(text); }
}
class FakeNode {
  constructor(tag = 'div') {
    Object.assign(this, { tag, children: [], className: '', dataset: {}, attrs: {}, listeners: {}, own: '', value: '' });
  }
  get textContent() { return this.own + this.children.map((child) => child.textContent).join(''); }
  set textContent(value) { this.children = []; this.own = String(value); }
  append(...items) { this.children.push(...items.map((item) => (typeof item === 'string' ? new FakeText(item) : item))); }
  replaceChildren(...items) { this.children = []; this.append(...items); }
  setAttribute(name, value) { this.attrs[name] = String(value); }
  getAttribute(name) { return this.attrs[name]; }
  addEventListener(type, listener) { (this.listeners[type] ??= []).push(listener); }
  fire(type) { (this.listeners[type] ?? []).forEach((listener) => listener()); }
}

function loadDiningPage({ place = '田無駅周辺', concern = '野菜たっぷり', kind = '定食' } = {}) {
  const nodes = new Map();
  const byId = (id) => {
    if (!nodes.has(id)) nodes.set(id, new FakeNode());
    return nodes.get(id);
  };
  byId('dining-place').value = place;
  byId('dining-kind').value = kind;
  const checked = { value: concern };
  const documentListeners = {};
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
    link: (href, text, className = '') => Object.assign(page.element('a', className, text), { href }),
    action: (text, listener, className) => {
      const node = page.element('button', className, text);
      node.addEventListener('click', listener);
      return node;
    },
    document: {
      querySelector: (selector) => (selector === '#dining-concerns input:checked' ? checked : null),
      addEventListener: (type, listener) => { (documentListeners[type] ??= []).push(listener); },
    },
    URLSearchParams,
    // The page keeps no restaurant data, so it must never ask for any.
    fetch: () => { throw new Error('dining.js must not load restaurant data'); },
  });
  vm.runInContext(diningSource, page, { filename: 'dining.js' });
  const change = (values) => {
    if (values.place !== undefined) byId('dining-place').value = values.place;
    if (values.concern !== undefined) checked.value = values.concern;
    if (values.kind !== undefined) byId('dining-kind').value = values.kind;
    byId('dining-place').fire('input');
  };
  return { page, byId, change, switchLanguage: () => documentListeners['kurashi-language-change'].forEach((listener) => listener()) };
}

function mapsQuery(href) {
  const url = new URL(href);
  assert.equal(url.origin + url.pathname, 'https://www.google.com/maps/search/');
  assert.equal(url.searchParams.get('api'), '1');
  return url.searchParams.get('query');
}

test('the main Google Maps search combines the concern, the cuisine and the place, in Japanese words', () => {
  const { byId, change } = loadDiningPage();
  assert.equal(mapsQuery(byId('dining-search').href), '野菜たっぷり 定食 田無駅周辺');
  assert.match(byId('dining-query').textContent, /野菜たっぷり 定食 田無駅周辺$/);
  change({ place: '武蔵境駅周辺', concern: '安い', kind: 'ラーメン 中華' });
  assert.equal(mapsQuery(byId('dining-search').href), '安い ラーメン 中華 武蔵境駅周辺');
  change({ place: '  花小金井   駅 ', concern: '減塩', kind: '' });
  assert.equal(mapsQuery(byId('dining-search').href), '減塩 花小金井 駅');
});

test('an empty place leaves the area to Google Maps', () => {
  const { byId, change } = loadDiningPage();
  change({ place: '' });
  assert.equal(mapsQuery(byId('dining-search').href), '野菜たっぷり 定食');
  const near = byId('dining-places').children.at(-1);
  assert.equal(near.dataset.place, '');
  assert.equal(near.attrs['aria-pressed'], 'true');
});

test('the station buttons fill in the place box and show which one is chosen', () => {
  const { byId } = loadDiningPage();
  const chips = byId('dining-places').children;
  assert.equal(chips.length, 8);
  assert.equal(chips[0].textContent, '田無駅周辺');
  assert.equal(chips[0].attrs['aria-pressed'], 'true');
  assert.equal(chips[5].attrs['aria-pressed'], 'false');
  chips[5].listeners.click[0]();
  assert.equal(byId('dining-place').value, '武蔵境駅周辺');
  assert.equal(mapsQuery(byId('dining-search').href), '野菜たっぷり 定食 武蔵境駅周辺');
  assert.deepEqual(chips.map((chip) => chip.attrs['aria-pressed']), ['false', 'false', 'false', 'false', 'false', 'true', 'false', 'false']);
});

test('the page keeps no restaurant data: no prices, no shop or chain list, no data file', () => {
  loadDiningPage();
  assert.ok(!/dining_directory/.test(diningSource + indexHtml));
  assert.ok(!/\d[\d,]*円/.test(diningHtml.replace(/<[^>]*>/g, '')));
  assert.ok(!/dining-chains|チェーン/.test(diningSource + diningHtml));
});

test('changing the language rebuilds the built-in text', () => {
  const { byId, switchLanguage } = loadDiningPage();
  const before = byId('dining-places').children[0];
  switchLanguage();
  assert.notEqual(byId('dining-places').children[0], before);
  assert.equal(byId('dining-places').children.length, 8);
  assert.match(byId('dining-coverage').textContent, /2026年12月7日/);
});

test('every link in the eat-out section opens in a new tab safely and points at an official or Google page', () => {
  const anchors = [...diningHtml.matchAll(/<a\b[^>]*>/g)].map((match) => match[0]);
  assert.ok(anchors.length >= 8);
  const hosts = new Set();
  for (const anchor of anchors) {
    const href = /href="([^"]*)"/.exec(anchor)[1].replaceAll('&amp;', '&');
    assert.match(href, /^https:\/\//, anchor);
    assert.match(anchor, /target="_blank"/, anchor);
    assert.match(anchor, /rel="noopener noreferrer"/, anchor);
    hosts.add(new URL(href).hostname);
  }
  for (const host of ['www.google.com', 'www.hokeniryo.metro.tokyo.lg.jp', 'www.tokyo-walkingmap.metro.tokyo.lg.jp', 'smartmeal.jp', 'www.maff.go.jp', 'kenko-station.metro.tokyo.lg.jp']) {
    assert.ok(hosts.has(host), host);
  }
  // The four health-center lists named on the page are all linked.
  for (const slug of ['tamakodaira', 'tamafuchu', 'tthc', 'minamitama']) {
    assert.ok(diningHtml.includes('/hokenjyo/' + slug + '/'), slug);
  }
});

test('every fixed text and label in the eat-out section has an English text defined before the page reads its text', () => {
  const english = fs.readFileSync(path.join(root, 'i18n.js'), 'utf8');
  const staticEnd = english.indexOf('const languageChoice');
  const texts = diningHtml.replace(/<[^>]*>/g, '\n').split('\n').map((line) => line.trim()).filter(Boolean);
  const attributes = [...diningHtml.matchAll(/(?:placeholder|aria-label)="([^"]*)"/g)].map((match) => match[1]);
  const missing = [...texts, ...attributes].filter((text) => {
    const at = english.indexOf(JSON.stringify(text) + ':');
    return at < 0 || at > staticEnd;
  });
  assert.deepEqual(missing, []);
  // The texts built by dining.js are translated later, so they only need to exist.
  const built = ['検索する言葉：{0}', '現在地の付近', 'リンクは{0}に開けることを確認しました。',
    '田無駅周辺', 'ひばりヶ丘駅周辺', '保谷駅周辺', '東伏見駅周辺', '東久留米駅周辺', '武蔵境駅周辺', '花小金井駅周辺'];
  assert.deepEqual(built.filter((text) => !english.includes(JSON.stringify(text) + ':')), []);
});
