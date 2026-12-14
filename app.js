const byId = (id) => document.getElementById(id);
const mealForm = byId('meal-form');
const consultForm = byId('consult-form');
const favoriteStorage = 'kurashi-favorites-v1';
const prefsStorage = 'kurashi-prefs-v1';
// Defined before loadFavorites() runs below: saved meals with a cooked list are checked against it.
const dayPattern = /^\d{4}-\d{2}-\d{2}$/;
// (This file avoids ?., ??, flat/flatMap, Object.fromEntries, Object.hasOwn and replaceChildren, which older Android browsers lack.)
const allFoods = (() => {
  const names = new Set();
  for (const group of Object.values(recipes)) {
    for (const dish of group) for (const [name] of dish.ingredients) names.add(name);
  }
  return [...names].sort((a, b) => a.localeCompare(b, 'ja'));
})();

let activePlan;
let history = [];
let checkedItems = new Set();
let openDays = new Set([0]);
let favorites = loadFavorites();
let consultation;
let ingredientPrices;
let ingredientPriceNote = '目安の価格を読み込んでいます。';
let localAi = false;
let clearArmed = false;
let clearTimer;

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

// Focuses a node that may not exist (written out because "?." is not understood by older Android browsers).
function focusNode(node, options) {
  if (node) node.focus(options);
}

// Empties a node and fills it with new children (replaceChildren is not available in older Android browsers).
function setChildren(node, ...items) {
  node.textContent = '';
  node.append(...items);
}

function link(href, text, className = '') {
  const node = element('a', className, text);
  node.href = href;
  return node;
}

function action(text, listener, className = 'button secondary') {
  const button = element('button', className, text);
  button.type = 'button';
  button.addEventListener('click', listener);
  return button;
}

function checkbox(name, value, text = value) {
  const label = element('label', 'check');
  const input = element('input');
  input.type = 'checkbox';
  input.name = name;
  input.value = value;
  label.append(input, element('span', '', text));
  return label;
}

function openPanel(id, topic) {
  if (topic) {
    consultForm.elements.topic.value = topic;
    renderCircumstances();
  }
  byId(id).open = true;
}

function foodGroupList(name, foods) {
  const groups = [];
  for (const title of foodGroupTitles) {
    const members = foods.filter((food) => foodGroupOf(food) === title)
      .sort((a, b) => t(a).localeCompare(t(b), siteLanguage));
    if (!members.length) continue;
    const group = element('div', 'food-group');
    const grid = element('div', 'option-grid');
    grid.append(...members.map((food) => checkbox(name, food, t(food))));
    group.append(element('p', 'food-group-title', t(title)), grid);
    group.dataset.title = title;
    groups.push(group);
  }
  return groups;
}

// The two food lists are folded away; their headings say how many foods are chosen.
function syncFoodCounts() {
  for (const name of ['stock', 'exclude']) {
    const chosen = mealForm.querySelectorAll(`[name="${name}"]:checked`).length;
    byId(`${name}-count`).textContent = chosen ? t('（{0}件選択中）', chosen) : '';
  }
}

function filterFoodOptions() {
  const query = byId('food-search').value.trim().normalize('NFKC').toLowerCase();
  if (query) byId('stock-foods').open = byId('exclude-foods').open = true;
  for (const input of mealForm.querySelectorAll('[name="stock"], [name="exclude"]')) {
    input.closest('label').hidden = !input.checked && ![input.value, t(input.value)].some((name) => name.normalize('NFKC').toLowerCase().includes(query));
  }
  for (const group of mealForm.querySelectorAll('.food-group')) {
    group.hidden = [...group.querySelectorAll('label')].every((label) => label.hidden);
  }
}

// ---------------------------------------------------------------- saved meals
// Older saves hold only {key, people}; the new optional fields are filled in when read.
function cleanFavorite(item) {
  if (!item || typeof item.key !== 'string' || !Number.isInteger(item.people) || item.people < 1 || item.people > 6) return null;
  const cooked = Array.isArray(item.cooked)
    ? [...new Set(item.cooked.filter((day) => typeof day === 'string' && dayPattern.test(day)))].sort().slice(-30)
    : [];
  return {
    key: item.key,
    people: item.people,
    savedAt: Number.isFinite(item.savedAt) ? item.savedAt : 0,
    cooked,
    note: typeof item.note === 'string' ? item.note.slice(0, 80) : '',
  };
}

function loadFavorites() {
  try {
    const items = JSON.parse(localStorage.getItem(favoriteStorage) || '[]');
    if (!Array.isArray(items)) return [];
    const seen = new Set();
    return items.map(cleanFavorite).filter((item) => {
      if (!item || !restoreMeal(item.key)) return false;
      const id = item.key + '|' + item.people;
      if (seen.has(id)) return false;
      seen.add(id);
      return true;
    }).slice(0, 60);
  } catch {
    return [];
  }
}

function recordFavorites() {
  try {
    if (favorites.length) localStorage.setItem(favoriteStorage, JSON.stringify(favorites));
    else localStorage.removeItem(favoriteStorage);
  } catch {
    const message = t('このブラウザーでは、ページを開いている間だけ保存できます。');
    byId('meal-status').textContent = message;
    byId('saved-status').textContent = message;
  }
}

function findFavorite(key, people) {
  return favorites.find((item) => item.key === key && item.people === people);
}

function restoreMeal(key) {
  const ids = key.split('/');
  if (ids.length !== mealRoles.length) return null;
  const meal = {};
  mealRoles.forEach((role, index) => {
    meal[role] = recipes[role].find((dish) => dish.id === ids[index]);
  });
  if (mealRoles.some((role) => !meal[role])) return null;
  meal.minutes = mealRoles.reduce((sum, role) => sum + meal[role].minutes, 0);
  return meal;
}

function todayString() {
  const now = new Date();
  const pad = (number) => String(number).padStart(2, '0');
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

function shortDay(day) {
  const [, month, date] = day.split('-').map(Number);
  return t('{0}月{1}日', month, date);
}

function remember(meals) {
  for (const meal of meals) {
    const key = mealKey(meal);
    history = [...history.filter((item) => item !== key), key].slice(-70);
  }
}

// ----------------------------------------------------- conditions kept on this device
function readPrefs() {
  try {
    const prefs = JSON.parse(localStorage.getItem(prefsStorage) || 'null');
    return prefs && typeof prefs === 'object' && !Array.isArray(prefs) ? prefs : null;
  } catch {
    return null;
  }
}

function currentPrefs() {
  const form = new FormData(mealForm);
  return {
    people: form.get('people'),
    limit: form.get('limit'),
    period: form.get('period'),
    count: form.get('count'),
    style: form.get('style'),
    genre: form.get('genre'),
    preparation: form.get('preparation'),
    budget: form.get('budget') || '',
    budgetBasis: form.get('budgetBasis') || 'all',
    shopping: form.get('shopping'),
    pantry: form.has('pantry'),
    stock: form.getAll('stock'),
    exclude: form.getAll('exclude'),
  };
}

function savePrefs() {
  try {
    if (byId('remember-prefs').checked) localStorage.setItem(prefsStorage, JSON.stringify(currentPrefs()));
    else localStorage.removeItem(prefsStorage);
  } catch {
    byId('remember-note').textContent = t('このブラウザーでは条件を覚えられません。');
  }
}

function applyPrefs(prefs) {
  const form = mealForm.elements;
  const setChoice = (field, value) => {
    if (typeof value !== 'string') return;
    if (field instanceof RadioNodeList) field.value = value;
    else if ([...field.options].some((option) => option.value === value)) field.value = value;
  };
  for (const name of ['people', 'limit', 'period', 'count', 'style', 'genre', 'preparation', 'shopping']) setChoice(form[name], prefs[name]);
  if (typeof prefs.budget === 'string' && /^\d{1,6}$/.test(prefs.budget)) form.budget.value = prefs.budget;
  setChoice(form.budgetBasis, prefs.budgetBasis);
  if (typeof prefs.pantry === 'boolean') form.pantry.checked = prefs.pantry;
  for (const [name, values] of [['stock', prefs.stock], ['exclude', prefs.exclude]]) {
    const chosen = new Set(Array.isArray(values) ? values.filter((value) => typeof value === 'string') : []);
    for (const input of mealForm.querySelectorAll(`[name="${name}"]`)) input.checked = chosen.has(input.value);
  }
  const hasStock = Boolean(prefs.stock && prefs.stock.length);
  const hasExclude = Boolean(prefs.exclude && prefs.exclude.length);
  if (prefs.preparation === 'no-heat' || hasStock || hasExclude || (prefs.shopping && prefs.shopping !== 'any')) {
    byId('stock-settings').open = true;
  }
  if (hasStock) byId('stock-foods').open = true;
  if (hasExclude) byId('exclude-foods').open = true;
  syncFoodCounts();
}

function syncBudgetFields() {
  const value = mealForm.elements.budget.value.trim();
  byId('basis-label').hidden = value === '';
  for (const button of document.querySelectorAll('[data-budget]')) {
    button.setAttribute('aria-pressed', String(button.dataset.budget === value));
  }
}

// ------------------------------------------------------------------- planning
const genreNames = { wa: '和食', yo: '洋食', chu: '中華・アジア' };
function mealFilters() {
  const form = new FormData(mealForm);
  const stock = new Set(form.getAll('stock'));
  // Water is available independently of the optional pantry setting.
  stock.add('水');
  if (form.has('pantry')) pantryStaples.forEach((name) => stock.add(name));
  return {
    stock,
    excluded: new Set(form.getAll('exclude')),
    limit: Number(form.get('limit')),
    people: Number(form.get('people')),
    count: Number(form.get('count')),
    period: form.get('period') || 'dinner',
    style: form.get('style') || 'everyday',
    genre: form.get('genre') || 'all',
    preferFewer: form.get('shopping') === 'less',
    noShopping: form.get('shopping') === 'none',
    noHeat: form.get('preparation') === 'no-heat',
    budget: form.get('budget') ? Number(form.get('budget')) : null,
    budgetBasis: form.get('budgetBasis') || 'all',
  };
}

function planMeals(discover = false) {
  const filters = discover ? activePlan.filters : mealFilters();
  const groups = planMealPeriods(filters, ingredientPrices, history, discover ? activePlan.groups : []);
  activePlan = { groups, filters };
  checkedItems = new Set();
  openDays = new Set([0]);
  remember([].concat(...groups.map((group) => group.meals)));
  if (!discover) savePrefs();
  renderPlan();
}

function showResult() {
  byId('meal-result-heading').focus({ preventScroll: true });
  const quiet = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  byId('meal-result').scrollIntoView({ block: 'start', behavior: quiet ? 'auto' : 'smooth' });
}

function planEntries(groups) {
  const days = Math.max(0, ...groups.map((group) => group.meals.length));
  return Array.from({ length: days }, (_, day) =>
    groups.map((group) => ({ day, group, meal: group.meals[day] })),
  );
}

// A dish that already holds the rice, noodles or bread shows no separate staple.
function dishList(meal) {
  const list = element('dl', 'dish-list dish-gallery');
  const oneDish = meal.staple.id === 'included';
  for (const role of ['main', 'staple', 'side']) {
    if (role === 'staple' && oneDish) continue;
    const dish = meal[role];
    const title = dishCopy(dish, 0);
    const line = element('div', 'dish-line');
    line.dataset.role = role;
    const description = element('dd');
    const photo = element('img', 'dish-image');
    photo.alt = t('{0}の盛り付け例（AI生成の画像）', title);
    photo.loading = 'lazy';
    photo.decoding = 'async';
    photo.width = 768;
    photo.height = 512;
    photo.src = 'assets/dishes/' + dish.id + '.jpg';
    // A dish whose photo has not been made yet keeps its place with a plain note, so the three tiles still line up.
    photo.addEventListener('error', () => photo.replaceWith(element('div', 'dish-image dish-image-pending', t('写真は準備中'))), { once: true });
    // The photo comes first so the three pictures line up even when a dish name wraps to two lines.
    const name = element('span', 'dish-name', title);
    // Feast dishes are marked so a "special" meal is easy to tell from the everyday ones.
    if (feastRecipes.has(dish.id)) name.append(' ', element('span', 'feast-mark', t('ごちそう')));
    description.append(photo, name);
    line.append(element('dt', '', t(role === 'main' && oneDish ? '主食と主菜' : mealLabels[role])), description);
    list.append(line);
  }
  return list;
}

function dishInstructions(dish, people) {
  if (dish.id === 'included') return element('div');
  const block = element('div', 'instruction');
  const ingredients = dish.ingredients.map(([name, quantity, unit]) =>
    `${t(name)} ${formatQuantity(quantity * people, unit)}`,
  ).join(siteLanguage === 'en' ? ', ' : '、');
  block.append(element('strong', '', dishCopy(dish, 0)), element('p', '', ingredients), element('p', '', dishCopy(dish, 1)));
  return block;
}

function mealCard(meal, people, title, { stock, showExtra = false } = {}) {
  const card = element('article', 'panel menu-card');
  const cost = mealCost(meal, ingredientPrices);
  const extra = stock ? mealCost(meal, ingredientPrices, stock) : null;
  const facts = element('dl', 'facts');
  const addFact = (label, value, className = '') => {
    const box = element('div', className);
    box.append(element('dt', '', label), element('dd', '', value));
    facts.append(box);
  };
  addFact(t('調理時間'), t('約{0}分', meal.minutes));
  if (cost !== null) addFact(t('食材費の目安（1人）'), t('約{0}円', cost));
  if (extra !== null && (showExtra || extra !== cost)) addFact(t('買い足し分（1人）'), t('約{0}円', extra), 'fact-extra');
  card.append(
    element('p', 'menu-kicker', `${title} · ${t('{0}人分', people)}`),
    element('h3', 'menu-title', dishCopy(meal.main, 0)),
    facts,
    dishList(meal),
    element('p', 'photo-credit muted small', t('画像は各料理をもとにAIで生成した盛り付け例です。')),
  );
  const sideWeight = sideVegetableGrams(meal);
  if (sideWeight) {
    // "mushrooms" is only named when the side dish really has some.
    const hasMushrooms = meal.side.ingredients.some(([name]) => mushroomIngredients.has(name));
    const foodTip = element('p', 'food-tip', t(hasMushrooms ? '副菜に使う野菜・きのこは1人分{0}gです。' : '副菜に使う野菜は1人分{0}gです。', sideWeight));
    card.append(foodTip);
  }
  const details = element('details');
  details.append(element('summary', '', t('分量と作り方')));
  for (const role of mealRoles) details.append(dishInstructions(meal[role], people));
  details.append(link(
    'https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/shokuhin/syokuchu/01_00008.html',
    t('食材の扱いと加熱の目安'),
    'quiet-link',
  ));
  card.append(details);
  return card;
}

function toggleFavorite(key, people) {
  const existing = findFavorite(key, people);
  favorites = existing
    ? favorites.filter((item) => item !== existing)
    : [{ key, people, savedAt: Date.now(), cooked: [], note: '' }, ...favorites].slice(0, 60);
  recordFavorites();
  renderFavorites();
  return !existing;
}

function favoriteLabel(button, isSaved) {
  button.textContent = t(isSaved ? '保存済み · 取り消す' : 'この献立を保存');
  button.setAttribute('aria-pressed', String(isSaved));
}

// ------------------------------------------------------- result: status and recovery
function basisName(basis) {
  return t(basis === 'extra' ? '買い足す食材だけ' : '使う食材すべて');
}

function statusMessage({ groups, filters }, meals) {
  const { count, limit, budget, budgetBasis } = filters;
  if (!meals.length) return t('条件に合う献立が見つかりませんでした。下の案から条件を変えて探し直せます。');
  const requested = count * groups.length;
  const lead = meals.length < requested
    ? t('希望した{0}食のうち、条件に合う{1}食を表示しています。', requested, meals.length)
    : t('{0}食分の候補を表示しています。', meals.length);
  const detail = [t('調理時間の目安 {0}分以内', limit)];
  if (filters.style === 'feast' || filters.style === 'all') detail.push(t(filters.style === 'feast' ? 'ごちそう・充実' : 'ふだんの食事とごちそう'));
  if (genreNames[filters.genre]) detail.push(t(genreNames[filters.genre]));
  if (budget !== null) detail.push(t('1人1食 {0}円以内（{1}）', budget, basisName(budgetBasis)));
  const repeats = groups.reduce((sum, group) => sum + repeatedMainCount(group.meals), 0);
  const lines = [lead, detail.join(' · ')];
  if (repeats) lines.push(t('条件に合う主菜の種類が日数より少ないため、同じ主菜を別の副菜や主食と組み合わせて繰り返しています。'));
  return lines.join('\n');
}

const relaxLabels = {
  budget: ({ value, meals }) => t('予算を{0}円にして探し直す（{1}食）', value, meals),
  time: ({ value, meals }) => t('調理時間を{0}分以内にして探し直す（{1}食）', value, meals),
  heat: ({ meals }) => t('加熱ありも含めて探し直す（{0}食）', meals),
  shopping: ({ meals }) => t('買い足しありも含めて探し直す（{0}食）', meals),
  excluded: () => t('使わない食材の指定を見直す'),
  basis: () => t('家にある食材を選んで、買い足す分だけで探す'),
};

function applyRelax({ type, value }) {
  const form = mealForm.elements;
  if (type === 'excluded' || type === 'basis') {
    if (type === 'basis') form.budgetBasis.value = 'extra';
    byId('stock-settings').open = true;
    byId(type === 'excluded' ? 'exclude-foods' : 'stock-foods').open = true;
    const target = byId(type === 'excluded' ? 'exclude-fieldset' : 'stock-fieldset');
    target.scrollIntoView({ block: 'center' });
    focusNode(target.querySelector('input'));
    byId('meal-status').textContent = t(type === 'excluded'
      ? '使わない食材を見直してから「この条件で探す」を押してください。'
      : '家にある食材を選んでから「この条件で探す」を押してください。');
    return;
  }
  if (type === 'budget') {
    form.budget.value = String(value);
    syncBudgetFields();
  }
  if (type === 'time') form.limit.value = String(value);
  if (type === 'heat') form.preparation.value = 'any';
  if (type === 'shopping') form.shopping.value = 'any';
  planMeals();
  showResult();
}

function renderRecovery(groups, filters, meals) {
  const recovery = byId('meal-recovery');
  setChildren(recovery);
  const { budget, budgetBasis, noHeat, noShopping, count } = filters;
  const short = groups.filter((group) => group.meals.length < count);
  if (short.length) {
    const box = element('div', 'panel recovery');
    for (const { period, meals: found, minimum } of short) {
      const name = t(mealPeriodLabels[period]);
      if (!found.length) box.append(element('p', '', t('{0}は、条件に合う献立がありません。', name)));
      else if (groups.length > 1) box.append(element('p', '', t('{0}は{1}日分のうち{2}日分を表示しています。', name, count, found.length)));
      if (budget !== null && Number.isFinite(minimum) && minimum > budget) {
        box.append(element('p', 'small', t('{0}でほかの条件を保つと、{1}の目安は1人{2}円からです。', name, basisName(budgetBasis), minimum)));
      }
    }
    if (budget === 0 && budgetBasis === 'all') {
      box.append(element('p', 'small', t('手持ちの食材だけで作る場合は、予算の対象を「買い足す食材だけ」にして、家にある食材を選んでください。')));
    }
    const merged = new Map();
    for (const group of short) {
      for (const suggestion of relaxSuggestions(filters, ingredientPrices, group.period)) {
        const previous = merged.get(suggestion.type);
        if (!previous) merged.set(suggestion.type, { ...suggestion });
        else {
          previous.meals += suggestion.meals;
          if (suggestion.value !== undefined) previous.value = Math.max(previous.value, suggestion.value);
        }
      }
    }
    const choices = element('div', 'recovery-actions');
    for (const type of Object.keys(relaxLabels)) {
      const suggestion = merged.get(type);
      if (suggestion) choices.append(action(relaxLabels[type](suggestion), () => applyRelax(suggestion), choices.children.length ? 'button secondary' : 'button primary'));
    }
    if (choices.children.length) {
      box.append(element('p', 'small', t('次のどれかを選ぶと、候補が増えます。')), choices);
    }
    recovery.append(box);
  }
  if (!meals.length && noShopping && !short.length) {
    recovery.append(element('p', 'small', t('「買い足しなし」を選んでいます。手持ち食材を確認するか、買い足しの条件を変更できます。')));
  } else if (!meals.length && noHeat && !short.length) {
    recovery.append(element('p', 'small', t('加熱なしで探しています。加熱できる場合は、調理方法の指定を変えると候補が広がります。')));
  }
  if (meals.length && noHeat) {
    recovery.append(element('p', 'small', t('加工品は包装の表示を確認し、そのまま食べられる商品を使ってください。')));
  }
}

// ------------------------------------------------------------- result: the days
function dayCostText(dayEntries, filters) {
  const meals = dayEntries.map(({ meal }) => meal).filter(Boolean);
  if (!meals.length) return '';
  const { stock, budgetBasis } = filters;
  const costs = planCosts(meals, 1, stock, ingredientPrices);
  const amount = budgetBasis === 'extra' ? costs.extra : costs.all;
  return amount === null ? '' : t('1人約{0}円', amount);
}

function planCard(meal, group, day, title, filters) {
  const { people, stock, budgetBasis } = filters;
  const card = mealCard(meal, people, title, { stock, showExtra: budgetBasis === 'extra' });
  card.dataset.period = group.period;
  const buttons = element('div', 'actions');
  const key = mealKey(meal);
  // The staple and the side can each be changed on their own (a one-dish meal has no separate staple). The new dish is
  // chosen among those that still fit the plan's time, budget and food choices and go with the rest of the meal.
  const swaps = [['staple', '主食を替える', '主食を「{0}」に替えました。'], ['side', '副菜を替える', '副菜を「{0}」に替えました。']];
  for (const [role, label, done] of swaps) {
    if (!swapChoices(meal, role, filters, ingredientPrices, group.period).length) continue;
    const swapId = `swap-${role}-${group.period}-${day}`;
    const swap = action(t(label), () => {
      const replacement = selectMeals(swapChoices(group.meals[day], role, filters, ingredientPrices, group.period), 1, history, true)[0];
      if (!replacement) return;
      // Only this card is redrawn, and the button that was pressed stays where it is on the screen: the photos change in place.
      const pressedAt = swap.getBoundingClientRect().top;
      group.meals[day] = replacement;
      checkedItems.clear();
      remember([replacement]);
      const next = refreshDay(day, group.period);
      byId('meal-status').textContent = t(done, dishCopy(replacement[role], 0));
      const target = byId(swapId) || (next ? next.querySelector('.actions button') : null);
      focusNode(target, { preventScroll: true });
      const moved = target ? target.getBoundingClientRect().top - pressedAt : 0;
      if (moved) window.scrollBy(0, moved);
    });
    swap.id = swapId;
    buttons.append(swap);
  }
  const save = action('', () => favoriteLabel(save, toggleFavorite(key, people)));
  favoriteLabel(save, Boolean(findFavorite(key, people)));
  buttons.append(save);
  card.append(buttons);
  return card;
}

function dayPanel(dayEntries, day, filters) {
  const { count } = filters;
  const periods = dayEntries.length;
  const weekly = count > 1;
  const host = element(weekly ? 'details' : 'section', weekly ? 'day-card' : 'meal-day');
  const body = element('div', 'day-body');
  if (periods > 1 && dayEntries.every(({ meal }) => meal)) {
    const meals = dayEntries.map(({ meal }) => meal);
    const costs = planCosts(meals, 1, filters.stock, ingredientPrices);
    const parts = [];
    if (costs.all !== null) parts.push(t('3食の食材費の目安 1人約{0}円', costs.all));
    if (costs.extra !== null && costs.extra !== costs.all) parts.push(t('買い足し分 1人約{0}円', costs.extra));
    if (parts.length) body.append(element('p', 'small muted day-total', parts.join(' · ')));
  }
  for (const { group, meal } of dayEntries) {
    const title = t(mealPeriodLabels[group.period]);
    if (meal) body.append(planCard(meal, group, day, title, filters));
    else body.append(element('p', 'empty', t('{0}は、条件に合う献立がありません。', title)));
  }
  if (!weekly) {
    if (count === 1 && periods === 1) return body;
    host.append(body);
    return host;
  }
  const summary = element('summary', 'day-summary');
  const dishes = element('span', 'day-dishes');
  for (const { group, meal } of dayEntries) {
    const line = element('span', 'day-dish');
    if (periods > 1) line.append(element('span', 'day-period', t(mealPeriodLabels[group.period])));
    line.append(element('span', 'day-title', meal ? dishCopy(meal.main, 0) : t('候補なし')));
    dishes.append(line);
  }
  summary.append(element('span', 'day-name', t('{0}日目', day + 1)), dishes, element('span', 'day-cost', dayCostText(dayEntries, filters)));
  host.open = openDays.has(day);
  host.addEventListener('toggle', () => {
    if (host.open) openDays.add(day);
    else openDays.delete(day);
    syncDayToggle();
  });
  host.append(summary, body);
  return host;
}

function syncDayToggle() {
  const days = activePlan ? planEntries(activePlan.groups).length : 0;
  const allOpen = days > 0 && openDays.size >= days;
  const button = byId('toggle-days');
  button.textContent = t(allOpen ? 'すべての日を閉じる' : 'すべての日を開く');
  button.setAttribute('aria-pressed', String(allOpen));
}

function costLines(meals, people, stock) {
  const costs = planCosts(meals, people, stock, ingredientPrices);
  const lines = [];
  if (costs.extra !== null) lines.push(t('表示中の{0}食分・{1}人の買い足し使用分 約{2}円', meals.length, people, costs.extra));
  if (costs.all !== null && costs.all !== costs.extra) lines.push(t('使う食材すべての使用分 約{0}円', costs.all));
  if (costs.extra === null && costs.all === null) {
    lines.push(ingredientPrices ? t('一部の食材は単価が分からないため、金額は表示しません。') : t('食材費を読み込めませんでした。人数や調理時間で献立を探せます。'));
  } else {
    lines.push(t('金額は使用分を1円未満切り上げた試算です。包装単位でのお支払いとは異なります。'));
  }
  return lines;
}

function renderPlan() {
  if (!activePlan) return;
  const { groups, filters } = activePlan;
  const { count } = filters;
  const entries = planEntries(groups);
  const meals = [].concat(...entries).map((entry) => entry.meal).filter(Boolean);
  const status = byId('meal-status');
  status.textContent = statusMessage(activePlan, meals);
  status.classList.toggle('empty', !meals.length);
  renderRecovery(groups, filters, meals);
  setChildren(byId('menus'), ...entries.map((dayEntries, day) => dayPanel(dayEntries, day, filters)));
  byId('week-tools').hidden = !(count > 1 && entries.length > 1);
  syncDayToggle();
  byId('menu-actions').hidden = !meals.length;
  syncDiscover(groups, meals);
  renderBuying(meals, filters);
}

function syncDiscover(groups, meals) {
  const noOther = !groups.some((group) => {
    const visible = new Set(group.meals.map(mealKey));
    return group.candidates.some((meal) => !visible.has(mealKey(meal)));
  });
  byId('discover').disabled = noOther;
  byId('discover-note').hidden = !noOther || !meals.length;
}

// After one dish was swapped: redraw only what that changed (the card, the day's summary and total, the shopping list)
// and leave every other part of the page as it is, so nothing flickers and the page does not move.
function refreshDay(day, period) {
  const { groups, filters } = activePlan;
  const entries = planEntries(groups);
  const live = byId('menus').children[day];
  const fresh = dayPanel(entries[day], day, filters);
  const swapped = fresh.querySelector(`[data-period="${period}"]`);
  for (const [old, next] of [[live.querySelector(`[data-period="${period}"]`), swapped],
    ...['.day-total', '.day-dishes', '.day-cost'].map((selector) => [live.querySelector(selector), fresh.querySelector(selector)])]) {
    if (old && next) old.replaceWith(next);
  }
  const meals = [].concat(...entries).map((entry) => entry.meal).filter(Boolean);
  syncDiscover(groups, meals);
  renderBuying(meals, filters);
  return swapped;
}

function renderBuying(meals, filters) {
  const { people, stock } = filters;
  const list = byId('buying-list');
  setChildren(list);
  if (!meals.length) return;
  const panel = element('div', 'panel groceries');
  panel.append(element('h3', '', t('買い足すもの')));
  const items = groceries(meals, people, stock);
  for (const line of costLines(meals, people, stock)) panel.append(element('p', 'small muted', line));
  if (!items.length) panel.append(element('p', 'muted', t('選んだ食材で作れます。必要な量がそろっているか確認してください。')));
  for (const [title, members] of groupedGroceries(items)) {
    panel.append(element('p', 'food-group-title', t(title)));
    for (const { name, quantity, unit } of members) {
      const key = `${name}/${unit}`;
      const label = checkbox('purchased', key, `${t(name)} ${formatQuantity(quantity, unit)}`);
      label.firstChild.checked = checkedItems.has(key);
      label.addEventListener('change', () => {
        if (label.firstChild.checked) checkedItems.add(key);
        else checkedItems.delete(key);
      });
      panel.append(label);
    }
  }
  list.append(panel, element('p', 'small muted', t('献立の組み合わせは農林水産省の食事バランスガイドを参考にしています。')),
    link('https://www.maff.go.jp/j/syokuiku/zissen_navi/balance/guide.html', t('食事バランスガイドを読む'), 'quiet-link'));
}

// ----------------------------------------------------------------- saved list
function savedItems() {
  const items = favorites.map((item) => ({ item, meal: restoreMeal(item.key) })).filter(({ meal }) => meal);
  if (byId('saved-sort').value === 'cost') {
    const price = ({ meal }) => {
      const cost = mealCost(meal, ingredientPrices);
      return cost === null || cost === undefined ? Infinity : cost;
    };
    items.sort((a, b) => price(a) - price(b));
  }
  return items;
}

function savedCard({ item, meal }) {
  const { key, people } = item;
  const id = key + '|' + people;
  const card = mealCard(meal, people, t('保存した献立'));
  const today = todayString();
  const cookedToday = item.cooked.includes(today);
  const log = element('div', 'cook-log');
  log.append(element('p', 'small', item.cooked.length
    ? t('作った日: {0}（{1}回）', item.cooked.slice(-3).reverse().map(shortDay).join('、'), item.cooked.length)
    : t('「作った」の記録はまだありません。')));
  const note = element('label', 'note-field', t('工夫メモ（任意・80字まで）'));
  const input = element('input');
  input.type = 'text';
  input.maxLength = 80;
  input.value = item.note;
  input.autocomplete = 'off';
  input.addEventListener('change', () => {
    item.note = input.value.slice(0, 80);
    recordFavorites();
  });
  note.append(input);
  const buttons = element('div', 'actions');
  const cook = action(cookedToday ? t('今日作った · 取り消す') : t('作った（今日）'), () => {
    item.cooked = cookedToday ? item.cooked.filter((day) => day !== today) : [...item.cooked, today].slice(-30);
    recordFavorites();
    renderFavorites(id);
  });
  cook.dataset.focusId = id;
  cook.setAttribute('aria-pressed', String(cookedToday));
  buttons.append(
    cook,
    action(t('印刷'), () => printMeals([{ meal }], people, new Set(['水']))),
    action(t('保存を取り消す'), () => {
      toggleFavorite(key, people);
      renderPlan();
      byId('saved-title').focus();
    }),
  );
  card.append(log, note, buttons);
  return card;
}

function renderFavorites(focusId) {
  const container = byId('favorites');
  const items = savedItems();
  setChildren(container, ...(items.length ? items.map(savedCard) : [element('p', 'empty', t('献立の「この献立を保存」から追加できます。'))]));
  byId('saved-tools').hidden = !favorites.length;
  const count = byId('saved-count');
  count.textContent = items.length ? ` (${items.length})` : '';
  count.setAttribute('aria-label', items.length ? t('{0}件', items.length) : '');
  if (focusId) focusNode([...container.querySelectorAll('[data-focus-id]')].find((node) => node.dataset.focusId === focusId));
}

function clearSaved() {
  if (!clearArmed) {
    clearArmed = true;
    byId('saved-clear').textContent = t('もう一度押すと、保存と記録をすべて削除します');
    byId('saved-status').textContent = t('削除すると元に戻せません。');
    clearTimer = setTimeout(resetClear, 6000);
    return;
  }
  resetClear();
  favorites = [];
  recordFavorites();
  renderFavorites();
  renderPlan();
  byId('saved-status').textContent = t('保存した献立と記録をすべて削除しました。');
}

function resetClear() {
  clearArmed = false;
  clearTimeout(clearTimer);
  byId('saved-clear').textContent = t('保存と記録をすべて削除');
}

// ---------------------------------------------------------------------- print
function printMeals(entries, people, stock) {
  const sheet = byId('print-sheet');
  const title = element('h1', '', t('献立カード'));
  setChildren(sheet, title, element('p', '', t('暮らしの食卓') + ' · ' + t('{0}人分', people)));
  for (const { meal, day, group } of entries) {
    const section = element('article', 'print-menu');
    const label = group ? t('{0}日目', day + 1) + ' · ' + t(mealPeriodLabels[group.period]) + ' · ' : '';
    const name = label + dishCopy(meal.main, 0);
    section.append(element('h2', '', name), element('p', '', t('調理の目安 約{0}分', meal.minutes)));
    const cost = mealCost(meal, ingredientPrices);
    if (cost !== null) section.append(element('p', '', t('食材費の目安 1人約{0}円', cost)));
    for (const role of mealRoles) section.append(dishInstructions(meal[role], people));
    sheet.append(section);
  }
  const meals = entries.map(({ meal }) => meal);
  const shopping = element('section', 'print-shopping');
  shopping.append(element('h2', '', t('買い足すもの')));
  const printed = groceries(meals, people, stock);
  for (const [title, members] of groupedGroceries(printed)) {
    const list = element('ul');
    for (const { name, quantity, unit } of members) list.append(element('li', '', `${t(name)} ${formatQuantity(quantity, unit)}`));
    shopping.append(element('h3', '', t(title)), list);
  }
  if (!printed.length) shopping.append(element('p', '', t('買い足しなし')));
  for (const line of costLines(meals, people, stock)) shopping.append(element('p', '', line));
  shopping.append(element('p', '', t('買い物や調理が難しいときは、お住まいの市区町村の福祉窓口へ。高齢の方の生活・介護は地域包括支援センターでも相談できます。')));
  sheet.append(shopping);
  document.body.classList.add('printing');
  window.print();
}

// -------------------------------------------------------------- consultation
function renderCircumstances() {
  const topic = consultForm.elements.topic.value;
  const field = byId('circumstances');
  const previous = field.dataset.topic === topic ? new Set([...field.querySelectorAll(':checked')].map((node) => node.value)) : new Set();
  field.dataset.topic = topic;
  byId('older-label').hidden = topic !== 'shopping';
  byId('consult-language-label').hidden = topic !== 'foreign';
  renderTownField();
  setChildren(field, ...topics[topic].options.map((text, index) => {
    const option = checkbox('circumstance', String(index), t(text));
    option.firstChild.checked = previous.has(String(index));
    return option;
  }));
}

function renderTownField() {
  const topic = consultForm.elements.topic.value;
  const older = consultForm.elements.older.checked;
  byId('town-label').hidden = consultForm.elements.region.value !== 'nishitokyo' || (topic !== 'care' && !(topic === 'shopping' && older));
}

function renderContact(contact) {
  const card = element('article', 'panel contact');
  const title = contact.areaNames ? t('地域包括支援センター（{0}）', t(contact.title.replace('地域包括支援センター', ''))) : t(contact.title);
  const description = contact.areaNames ? t(contact.description, contact.areaNames.map((area) => t(area)).join(siteLanguage === 'en' ? ', ' : '・')) : t(contact.description);
  card.append(element('h3', '', siteLanguage === 'ja' ? contact.title : title), element('p', 'muted', description));
  if (contact.hours) card.append(element('p', 'contact-hours', t('受付時間：{0}', t(contact.hours))));
  if (contact.note) card.append(element('p', 'muted', t(contact.note)));
  const actions = element('div', 'actions');
  for (const [phone, location] of contact.phones || []) {
    const label = location ? `${t(location)} ${phone}` : t('{0} に電話', phone);
    actions.append(link(`tel:${phone}`, label, 'button secondary'));
  }
  if (contact.url) actions.append(link(siteLanguage === 'en' && contact.urlEn ? contact.urlEn : contact.url, t(contact.link || '公式ページを見る'), 'quiet-link'));
  if (actions.children.length) card.append(actions);
  return card;
}

function showConsultation() {
  const data = new FormData(consultForm);
  const topic = data.get('topic');
  const options = data.getAll('circumstance').map(Number);
  const region = data.get('region');
  const town = byId('town-label').hidden ? '' : data.get('town');
  const forOlder = topic === 'shopping' && data.has('older');
  const preferred = topic === 'foreign' ? data.get('preferredLanguage') : '';
  const signature = JSON.stringify([topic, region, town, forOlder, preferred, options]);
  if (consultation && consultation.signature === signature) return;
  consultation = { topic, region, town, forOlder, preferred, options, signature, questions: [] };
  renderConsultation();
}

function renderConsultation() {
  if (!consultation) return;
  const { topic, region, town, forOlder, preferred, options } = consultation;
  const selected = options.map((number) => topics[topic].options[number]);
  const contacts = supportContacts(topic, region, town, forOlder, selected);
  const message = selected.length ? selected.map((value) => t(value)).join(siteLanguage === 'en' ? '; ' : '、') : t(topics[topic].label);
  const japaneseMessage = selected.length ? selected.join('、') : topics[topic].label;
  const japanese = `「${japaneseMessage}」のことで相談したいです。\n${topics[topic].firstQuestion}。`;
  const preferredLine = preferred ? '\n' + t('希望する言語　{0}', t(preferred)) : '';
  const japanesePreferred = preferred ? '\n希望する言語　' + preferred : '';
  const memoText = t('「{0}」のことで相談したいです。', message) + '\n' +
    t(topics[topic].firstQuestion) + (siteLanguage === 'ja' ? '。' : '') + preferredLine;
  const memo = byId('memo');
  const japaneseMemo = byId('memo-japanese');
  if (consultation.generated === undefined || memo.value === consultation.generated) memo.value = memoText;
  if (consultation.generated === undefined) japaneseMemo.value = japanese + japanesePreferred;
  consultation.generated = memoText;
  setChildren(byId('contacts'), ...contacts.map(renderContact));
  if (contacts.some((contact) => contact.hours || contact.note || contact.phones)) {
    byId('contacts').append(element('p', 'support-followup', t('窓口の受付時間や対象は、2026年12月6日に市などの公式ページで確認した内容です。変更されることがあるので、行く前に電話か公式ページで確認してください。この画面は市や各窓口とは関係なく、利用を保証するものではありません。')));
  }
  if (topic === 'foreign') {
    if (selected.includes('今日食べるものの用意が難しい')) {
      byId('contacts').prepend(element('p', 'panel', t('今日の食べ物が足りないときは、相談の最初にそのことを伝えて、今日利用できる食料支援を尋ねてください。')));
    }
    byId('contacts').append(element('p', 'support-followup', t('必要な場合は、大学の留学生窓口や学生相談室にも、学費・生活費・学内支援について相談できます。')));
  }
  byId('consult-status').textContent = t('相談先とメモを表示しました。');
  byId('memo-panel').hidden = false;
  byId('memo-japanese-label').hidden = japaneseMemo.hidden = siteLanguage !== 'en';
  byId('ai-panel').hidden = !localAi || topic === 'foreign' || siteLanguage !== 'ja';
  byId('ai-consent').checked = false;
  byId('ai-memo').disabled = true;
  byId('ai-status').textContent = '';
}

async function assistMemo() {
  const input = consultation;
  const button = byId('ai-memo');
  const status = byId('ai-status');
  if (!input || input.pending || !byId('ai-consent').checked) return;
  input.pending = true;
  button.disabled = true;
  const previous = byId('memo').value;
  status.textContent = '相談時に聞くことを整理しています。';
  // Gives up after 20 seconds (AbortSignal.timeout is not available in older Android browsers).
  const controller = typeof AbortController === 'function' ? new AbortController() : null;
  const giveUp = controller ? setTimeout(() => controller.abort(), 20000) : null;
  try {
    const response = await fetch('/api/memo', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic: input.topic, options: input.options, consent: true }),
      signal: controller ? controller.signal : undefined,
    });
    if (!response.ok) throw new Error('Memo service unavailable');
    const { questions } = await response.json();
    if (consultation !== input) return;
    const suggestions = questions.filter((key) => Object.prototype.hasOwnProperty.call(followupQuestions, key) && !input.questions.includes(key));
    if (suggestions.length) {
      const memo = byId('memo');
      const base = memo.value === previous
        ? previous.replace(/\n\n相談先に伝えたいことがあれば、ここに書き足せます。$/, '')
        : memo.value;
      memo.value = `${base.replace(/\s+$/, '')}\n\n${suggestions.map((key) => `・${followupQuestions[key]}。`).join('\n')}`;
      input.questions.push(...suggestions);
    }
    status.textContent = suggestions.length ? '聞きたいことをメモの末尾に追加しました。' : '追加の提案はありません。';
  } catch {
    if (consultation === input) status.textContent = 'AIに接続できませんでした。表示済みのメモと相談先は引き続き使えます。';
  } finally {
    if (giveUp) clearTimeout(giveUp);
    input.pending = false;
    if (consultation === input) button.disabled = !byId('ai-consent').checked;
  }
}

// --------------------------------------------------------------------- set-up
// The two food lists are rebuilt when the language changes, so each is sorted by the names on screen.
function buildFoodLists() {
  const chosen = new Set([...mealForm.querySelectorAll('[name="stock"]:checked, [name="exclude"]:checked')]
    .map((input) => input.name + '/' + input.value));
  setChildren(byId('stock-list'), ...foodGroupList('stock', allFoods.filter((food) => !pantryStaples.includes(food))));
  setChildren(byId('exclude-list'), ...foodGroupList('exclude', allFoods));
  for (const input of mealForm.querySelectorAll('[name="stock"], [name="exclude"]')) {
    input.checked = chosen.has(input.name + '/' + input.value);
  }
  filterFoodOptions();
  syncFoodCounts();
}
buildFoodLists();
byId('pantry-names').textContent = pantryStaples.filter((name) => name !== '水').map((name) => t(name)).join(siteLanguage === 'en' ? ', ' : '、');
byId('topic').append(...Object.entries(topics).map(([key, topic]) => new Option(t(topic.label), key)));
byId('town').append(...[].concat(...centers.map((center) => center.area)).sort((a, b) => a.localeCompare(b, 'ja')).map((town) => new Option(t(town), town)));

mealForm.addEventListener('submit', (event) => {
  event.preventDefault();
  planMeals();
  showResult();
});
for (const button of document.querySelectorAll('[data-quick]')) {
  button.addEventListener('click', () => {
    mealForm.elements.period.value = button.dataset.quick;
    mealForm.elements.count.value = '1';
    planMeals();
    showResult();
  });
}
for (const button of document.querySelectorAll('[data-budget]')) {
  button.addEventListener('click', () => {
    mealForm.elements.budget.value = button.dataset.budget;
    syncBudgetFields();
  });
}
mealForm.elements.budget.addEventListener('input', syncBudgetFields);
byId('remember-prefs').addEventListener('change', () => {
  savePrefs();
  byId('remember-note').textContent = t(byId('remember-prefs').checked
    ? 'この端末に条件を保存しました。オフにすると消えます。'
    : '覚えた条件を消しました。');
});
byId('change-conditions').addEventListener('click', (event) => {
  event.preventDefault();
  mealForm.scrollIntoView({ block: 'start' });
  focusNode(mealForm.querySelector('input[type="radio"]:checked'));
});
byId('food-search').addEventListener('input', filterFoodOptions);
mealForm.addEventListener('change', (event) => {
  if (['stock', 'exclude'].includes(event.target.name)) syncFoodCounts();
});
mealForm.elements.budgetBasis.addEventListener('change', () => {
  if (mealForm.elements.budgetBasis.value === 'extra') byId('stock-settings').open = true;
});
byId('discover').addEventListener('click', () => {
  planMeals(true);
  showResult();
});
byId('toggle-days').addEventListener('click', () => {
  const days = planEntries(activePlan.groups).length;
  const open = openDays.size < days;
  openDays = open ? new Set(Array.from({ length: days }, (_, day) => day)) : new Set();
  for (const card of byId('menus').querySelectorAll('details.day-card')) card.open = open;
  syncDayToggle();
});
byId('print-menu').addEventListener('click', () => {
  const entries = [].concat(...planEntries(activePlan.groups)).filter(({ meal }) => meal);
  printMeals(entries, activePlan.filters.people, activePlan.filters.stock);
});
byId('saved-sort').addEventListener('change', () => renderFavorites());
byId('saved-clear').addEventListener('click', clearSaved);
window.addEventListener('afterprint', () => document.body.classList.remove('printing'));
consultForm.addEventListener('submit', (event) => { event.preventDefault(); showConsultation(); });
byId('topic').addEventListener('change', renderCircumstances);
consultForm.elements.region.addEventListener('change', renderTownField);
consultForm.elements.older.addEventListener('change', renderTownField);
byId('foreign-support').addEventListener('click', () => {
  consultForm.elements.topic.value = 'foreign';
  renderCircumstances();
  consultForm.elements.topic.focus();
});
document.addEventListener('kurashi-language-change', () => {
  buildFoodLists();
  byId('pantry-names').textContent = pantryStaples.filter((name) => name !== '水').map((name) => t(name)).join(siteLanguage === 'en' ? ', ' : '、');
  for (const option of consultForm.elements.topic.options) option.textContent = t(topics[option.value].label);
  for (const option of byId('town').options) option.textContent = t(option.value || '選ばずに探す');
  byId('budget-note').textContent = t(ingredientPriceNote);
  if (clearArmed) resetClear();
  renderPlan();
  renderFavorites();
  renderCircumstances();
  renderConsultation();
});
byId('ai-consent').addEventListener('change', (event) => {
  byId('ai-memo').disabled = !event.target.checked || Boolean(consultation && consultation.pending);
});
byId('ai-memo').addEventListener('click', assistMemo);
byId('saved-title').tabIndex = -1;

for (const sectionId of ['dining', 'consult']) {
  for (const anchor of document.querySelectorAll('a[href="#' + sectionId + '"]')) {
    anchor.addEventListener('click', () => openPanel(sectionId, anchor.dataset.supportTopic));
  }
}
function openLinkedPanel() {
  if (['#dining', '#consult'].includes(location.hash)) {
    byId(location.hash.slice(1)).open = true;
  }
}
window.addEventListener('hashchange', openLinkedPanel);
openLinkedPanel();

const savedPrefs = readPrefs();
if (savedPrefs) {
  byId('remember-prefs').checked = true;
  applyPrefs(savedPrefs);
}
syncBudgetFields();
// A remembered budget needs the unit prices first; it is planned again when they arrive.
if (!mealForm.elements.budget.value) planMeals();
consultForm.elements.topic.value = 'money';
renderCircumstances();
renderFavorites();
fetch('data/ingredient_prices.json').then((response) => {
  if (!response.ok) throw new Error('Ingredient prices unavailable');
  return response.json();
}).then((prices) => {
  ingredientPrices = prices;
  mealForm.elements.budget.disabled = false;
  mealForm.elements.budgetBasis.disabled = false;
  for (const button of document.querySelectorAll('[data-budget]')) button.disabled = false;
  ingredientPriceNote = '試算用の単価で、レシピに使う分だけを計算します。レジで支払う価格はお店や包装の量によって変わります。';
  byId('budget-note').textContent = t(ingredientPriceNote);
  // Re-plan so a remembered budget is applied as soon as unit prices are available.
  if (mealForm.elements.budget.value) planMeals();
  else renderPlan();
  renderFavorites();
}).catch(() => {
  ingredientPriceNote = '食材費を読み込めませんでした。人数や調理時間で献立を探せます。';
  byId('budget-note').textContent = t(ingredientPriceNote);
  mealForm.elements.budget.value = '';
  syncBudgetFields();
  if (!activePlan) planMeals();
});
if (['localhost', '127.0.0.1'].includes(location.hostname) && location.protocol !== 'file:') {
  fetch('/api/status').then((response) => response.json()).then(({ ai }) => {
    localAi = ai === true;
    if (consultation) byId('ai-panel').hidden = !localAi || consultation.topic === 'foreign' || siteLanguage !== 'ja';
  }).catch(() => {});
}
// Reached only when everything above ran: the notice in index.html ("the page could not start") stays hidden.
window.kurashiStarted = true;
