// The page must open on older Android phones and in older in-app browsers (Chrome / WebView from about 2018 on).
// One new built-in or newer syntax in a script is enough to leave the whole page empty there, so these tests keep
// the scripts that are sent to the browser free of them, and run the planner as if those built-ins did not exist.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const scripts = ['i18n.js', 'recipes.js', 'planner.js', 'support.js', 'app.js', 'dining.js'];
const read = (file) => fs.readFileSync(path.join(root, file), 'utf8');

// What a browser from before about 2021 does not have. Anything listed here must not be used.
const missingInOldBrowsers = `
  delete Object.hasOwn; delete Object.fromEntries;
  delete Array.prototype.flat; delete Array.prototype.flatMap; delete Array.prototype.at; delete Array.prototype.findLast;
  delete Array.prototype.findLastIndex; delete Array.prototype.toSorted; delete Array.prototype.toReversed;
  delete String.prototype.replaceAll; delete String.prototype.at; delete String.prototype.matchAll;
  delete String.prototype.trimEnd; delete String.prototype.trimStart;
  delete globalThis.structuredClone;
`;

// Comment-only lines and trailing " // ..." comments are not code.
function codeOf(source) {
  const withoutBlocks = source.replace(/\/\*[\s\S]*?\*\//g, '');
  return withoutBlocks.split('\n').map((line) => {
    if (/^\s*\/\//.test(line)) return '';
    const cut = line.search(/\s\/\/\s/);
    if (cut > 0 && (line.slice(0, cut).match(/['"`]/g) || []).length % 2 === 0) return line.slice(0, cut);
    return line;
  }).join('\n');
}

const banned = [
  [/\?\.(?![0-9])/, 'optional chaining (?.)'],
  [/\?\?/, 'nullish coalescing (??)'],
  [/\|\|=|&&=/, 'logical assignment'],
  [/\.replaceChildren\(/, 'replaceChildren()'],
  [/Object\.hasOwn\(/, 'Object.hasOwn()'],
  [/Object\.fromEntries\(/, 'Object.fromEntries()'],
  [/\.flat\(/, 'Array.flat()'],
  [/\.flatMap\(/, 'Array.flatMap()'],
  [/\.at\(-?\d/, '.at()'],
  [/\.replaceAll\(/, 'replaceAll()'],
  [/\.matchAll\(/, 'matchAll()'],
  [/\.trimEnd\(|\.trimStart\(/, 'trimEnd()/trimStart()'],
  [/\.findLast(Index)?\(/, 'findLast()'],
  [/\.(toSorted|toReversed|toSpliced)\(/, 'toSorted()/toReversed()'],
  [/AbortSignal\.timeout/, 'AbortSignal.timeout'],
  [/structuredClone\(/, 'structuredClone()'],
  [/crypto\.randomUUID/, 'crypto.randomUUID()'],
  [/\b\d+_\d{3}\b/, 'numeric separators'],
  [/\(\?<[=!]/, 'regular-expression lookbehind'],
  [/\\p\{/, 'unicode property escapes'],
];

test('the scripts use no syntax or built-ins that older Android browsers lack', () => {
  for (const file of scripts) {
    const code = codeOf(read(file));
    for (const [pattern, name] of banned) {
      const found = pattern.exec(code);
      assert.equal(found, null, `${file} uses ${name}: ${found ? code.slice(Math.max(0, found.index - 60), found.index + 60).replace(/\n/g, ' ') : ''}`);
    }
  }
});

test('the page says so when its scripts could not start, instead of staying empty', () => {
  const html = read('index.html');
  assert.match(html, /<div id="start-failed"[^>]*role="alert"[^>]*hidden>/);
  assert.match(html, /うまく表示できませんでした/);
  assert.match(html, /The page could not start\. Your browser may be out of date/);
  // the check itself is plain old JavaScript, and runs once the deferred scripts have had their turn
  const inline = /<script>([\s\S]*?)<\/script>/.exec(html);
  assert.ok(inline && /DOMContentLoaded/.test(inline[1]) && /kurashiStarted/.test(inline[1]));
  assert.doesNotMatch(codeOf(inline[1]), /=>|\bconst\b|\blet\b|\?\./);
  // app.js sets the flag only as its very last step
  const app = read('app.js').trimEnd();
  assert.ok(app.endsWith('window.kurashiStarted = true;'));
});

test('the style sheet keeps a plain width and margins for browsers without min() and margin-inline', () => {
  const css = read('style.css');
  const plain = css.indexOf('.wrap { width: calc(100% - 3.5rem); max-width: 1120px; margin-left: auto; margin-right: auto; }');
  const modern = css.indexOf('.wrap { width: min(1120px');
  assert.ok(plain >= 0 && modern > plain);
  assert.match(css, /\.chip input \{ position: absolute; top: 0; left: 0; right: 0; bottom: 0; inset: 0;/);
});

test('i18n.js starts, and translates, when Object.hasOwn and the other newer built-ins are missing', () => {
  for (const search of ['', '?lang=en']) {
    const element = () => ({ addEventListener() {}, value: 'ja', setAttribute() {}, getAttribute: () => null });
    const page = vm.createContext({
      console,
      URLSearchParams,
      URL,
      Event: class {},
      NodeFilter: { SHOW_TEXT: 4 },
      localStorage: { getItem: () => null, setItem() {} },
      location: { search, href: 'https://example.org/' + search },
      window: { history: { replaceState() {} } },
      document: {
        getElementById: element,
        createTreeWalker: () => ({ nextNode: () => false }),
        querySelectorAll: () => [],
        documentElement: { lang: '' },
        dispatchEvent() {},
      },
    });
    vm.runInContext(missingInOldBrowsers, page);
    vm.runInContext(read('i18n.js'), page, { filename: 'i18n.js' });
    const english = search !== '';
    assert.equal(vm.runInContext("t('主食')", page), english ? 'Staple' : '主食');
    assert.equal(vm.runInContext("t('この文は辞書にありません')", page), 'この文は辞書にありません');
    assert.equal(vm.runInContext("t('{0}人分', 2)", page), english ? 'Serves 2' : '2人分');
    assert.equal(vm.runInContext("t('{0}人分')", page), english ? 'Serves {0}' : '{0}人分');
    assert.equal(vm.runInContext("dishCopy({ id: 'no-such-dish', title: 'T', method: 'M' }, 0)", page), 'T');
    assert.equal(vm.runInContext("dishCopy({ id: 'no-such-dish', title: 'T', method: 'M' }, 1)", page), 'M');
  }
});

test('meals can be planned, changed and listed when the newer built-ins are missing', () => {
  const page = vm.createContext({
    prices: JSON.parse(read('data/ingredient_prices.json')),
  });
  vm.runInContext(missingInOldBrowsers, page);
  for (const file of ['recipes.js', 'planner.js', 'support.js']) vm.runInContext(read(file), page, { filename: file });
  const result = JSON.parse(vm.runInContext(`
    JSON.stringify((() => {
      const filters = { period: 'day', count: 7, limit: 40, stock: new Set(['水']), excluded: new Set(), budget: 500, budgetBasis: 'all', preferFewer: false, noShopping: false, noHeat: false, style: 'everyday', genre: 'all' };
      const groups = planMealPeriods(filters, prices, []);
      const meals = [].concat(...groups.map((group) => group.meals));
      const swaps = meals.slice(0, 6).map((meal) => ['staple', 'side'].map((role) => swapChoices(meal, role, filters, prices, 'dinner').length));
      const shopping = groupedGroceries(groceries(meals, 1, filters.stock));
      return {
        periods: groups.map((group) => group.meals.length),
        swappable: swaps.some((pair) => pair[1] > 0),
        listed: shopping.length > 0 && shopping.every(([title, items]) => typeof title === 'string' && items.length > 0),
        cost: planCosts(meals, 1, filters.stock, prices).all > 0,
        relax: relaxSuggestions({ ...filters, budget: 150, count: 7, period: 'dinner' }, prices, 'dinner').length >= 0,
        restored: restoreMealOrNull(meals[0]),
      };
      function restoreMealOrNull(meal) { return mealKey(meal).split('/').length === 3; }
    })())
  `, page));
  assert.deepEqual(result.periods, [7, 7, 7]);
  assert.equal(result.swappable, true);
  assert.equal(result.listed, true);
  assert.equal(result.cost, true);
  assert.equal(result.restored, true);
});
