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
  const formValues = { station: '田無駅周辺', radius: '2', ceiling: '', category: '', sort: 'distance', ...values };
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

test('the dining list shows a summary, a nearest and a cheapest mark, and walking minutes', async () => {
  const { byId, results } = await loadDiningPage();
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
  assert.match(byId('dining-coverage').textContent, /20店舗（5チェーン）/);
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

test('the Google Maps search buttons follow the chosen station and cuisine, in Japanese words', async () => {
  const { byId } = await loadDiningPage({ category: 'うどん' });
  const query = (id) => {
    const url = new URL(byId(id).href);
    assert.equal(url.origin + url.pathname, 'https://www.google.com/maps/search/');
    assert.equal(url.searchParams.get('api'), '1');
    return url.searchParams.get('query');
  };
  assert.equal(query('finder-healthy'), '野菜たっぷり うどん 田無駅周辺');
  assert.equal(query('finder-cheap'), '安い うどん 田無駅周辺');
  assert.equal(query('finder-local'), '食堂 定食屋 田無駅周辺');
  const plain = await loadDiningPage();
  assert.equal(new URL(plain.byId('finder-cheap').href).searchParams.get('query'), '安い ランチ 定食 田無駅周辺');
});
