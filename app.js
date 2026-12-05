const byId = (id) => document.getElementById(id);
const mealForm = byId('meal-form');
const consultForm = byId('consult-form');
const favoriteStorage = 'kurashi-favorites-v1';
const allFoods = [...new Set(Object.values(recipes).flatMap((group) =>
  group.flatMap((dish) => dish.ingredients.map(([name]) => name)),
))].sort((a, b) => a.localeCompare(b, 'ja'));

let activePlan;
let history = [];
let checkedItems = new Set();
let favorites = loadFavorites();
let consultation;
let ingredientPrices;
let ingredientPriceNote = '目安の価格を読み込んでいます。';
let localAi = false;

const mainPhotos = {
  salmon: ['fish_grilled.jpg', '焼き魚'],
  'mackerel-onion': ['fish_simmered.jpg', '魚の煮物'],
  'mackerel-tomato': ['fish_simmered.jpg', '魚料理'],
  'cod-carrot': ['fish_simmered.jpg', '魚料理'],
  'chicken-ginger': ['chicken_dish.jpg', '鶏肉料理'],
  'purchased-chicken': ['chicken_dish.jpg', '鶏肉料理'],
  'pork-cabbage': ['pork_dish.jpg', '豚肉料理'],
  'egg-tomato': ['default.jpg', '家庭の献立'],
  'egg-spinach': ['default.jpg', '家庭の献立'],
  'boiled-eggs': ['default.jpg', '家庭の献立'],
  'tuna-cucumber': ['fish_simmered.jpg', '魚料理'],
  'natto-scallion': ['default.jpg', '家庭の献立'],
  chickpeas: ['pot_dish.jpg', '煮込み料理'],
};

function element(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function link(href, text, className = '') {
  const node = element('a', className, text);
  node.href = href;
  return node;
}

function action(text, listener) {
  const button = element('button', 'button secondary', text);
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

function filterFoodOptions() {
  const query = byId('food-search').value.trim().normalize('NFKC').toLowerCase();
  for (const input of mealForm.querySelectorAll('[name="stock"], [name="exclude"]')) {
    input.closest('label').hidden = !input.checked && ![input.value, t(input.value)].some((name) => name.normalize('NFKC').toLowerCase().includes(query));
  }
}

function loadFavorites() {
  try {
    const items = JSON.parse(localStorage.getItem(favoriteStorage) ?? '[]');
    return Array.isArray(items) ? items.filter((item) =>
      typeof item?.key === 'string' && Number.isInteger(item.people) && item.people > 0 && item.people <= 6,
    ).slice(0, 60) : [];
  } catch {
    return [];
  }
}

function recordFavorites() {
  try {
    localStorage.setItem(favoriteStorage, JSON.stringify(favorites));
  } catch {
    byId('meal-status').textContent = t('このブラウザーでは、ページを開いている間だけ保存できます。');
  }
}

function restoreMeal(key) {
  const ids = key.split('/');
  if (ids.length !== mealRoles.length) return null;
  const meal = Object.fromEntries(mealRoles.map((role, index) =>
    [role, recipes[role].find((dish) => dish.id === ids[index])],
  ));
  if (mealRoles.some((role) => !meal[role])) return null;
  meal.minutes = mealRoles.reduce((sum, role) => sum + meal[role].minutes, 0);
  return meal;
}

function remember(meals) {
  for (const meal of meals) {
    const key = mealKey(meal);
    history = [...history.filter((item) => item !== key), key].slice(-70);
  }
}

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
  remember(groups.flatMap((group) => group.meals));
  renderPlan();
}

function planEntries(groups) {
  const days = Math.max(...groups.map((group) => group.meals.length));
  return Array.from({ length: days }, (_, day) =>
    groups.map((group) => ({ day, group, meal: group.meals[day] })),
  );
}

function dishList(meal) {
  const list = element('dl', 'dish-list');
  for (const role of mealRoles) {
    const line = element('div', 'dish-line');
    line.append(element('dt', '', t(mealLabels[role])), element('dd', '', dishCopy(meal[role], 0)));
    list.append(line);
  }
  return list;
}

function dishInstructions(dish, people) {
  const block = element('div', 'instruction');
  const ingredients = dish.ingredients.map(([name, quantity, unit]) =>
    `${t(name)} ${formatQuantity(quantity * people, unit)}`,
  ).join('、');
  block.append(element('strong', '', dishCopy(dish, 0)), element('p', '', ingredients), element('p', '', dishCopy(dish, 1)));
  return block;
}

function mealCard(meal, people, title, stock) {
  const card = element('article', 'panel menu-card');
  const [file, subject] = mainPhotos[meal.main.id] ?? ['tofu_dish.jpg', '豆腐料理'];
  const figure = element('figure', 'meal-photo');
  const photo = element('img');
  photo.src = 'assets/' + file;
  photo.alt = t('{0}の参考写真', t(subject));
  photo.loading = 'lazy';
  figure.append(photo, element('figcaption', 'muted small', t('{0}の参考写真', t(subject))));
  const cost = mealCost(meal, ingredientPrices);
  const extra = stock ? mealCost(meal, ingredientPrices, stock) : null;
  const summary = [t('{0}人分', people), t('約{0}分', meal.minutes)];
  if (cost !== null) summary.push(t('食材費の目安 1人約{0}円', cost));
  if (extra !== null) summary.push(t('買い足し分 1人約{0}円', extra));
  card.append(
    element('p', 'menu-kicker', title),
    element('h3', 'menu-title', dishCopy(meal.main, 0)),
    element('p', 'menu-meta muted', summary.join(' · ')),
    figure,
    dishList(meal),
  );
  const sideWeight = sideVegetableGrams(meal);
  if (sideWeight) {
    const foodTip = element('p', 'food-tip', t('副菜に使う野菜・きのこは1人分{0}gです。', sideWeight));
    card.append(foodTip);
  }
  const details = element('details');
  details.append(element('summary', '', t('分量と作り方')));
  for (const role of mealRoles) details.append(dishInstructions(meal[role], people));
  details.append(link(
    'https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/shokuhin/syokuchu/01_00008.html',
    t('食材の扱いと加熱の目安'),
  ));
  card.append(details);
  return card;
}

function toggleFavorite(key, people) {
  const isSaved = favorites.some((item) => item.key === key && item.people === people);
  favorites = isSaved
    ? favorites.filter((item) => item.key !== key || item.people !== people)
    : [{ key, people }, ...favorites].slice(0, 60);
  recordFavorites();
  renderFavorites();
  return !isSaved;
}

function favoriteLabel(button, isSaved) {
  button.textContent = t(isSaved ? '保存済み · 取り消す' : 'この献立を保存');
  button.setAttribute('aria-pressed', String(isSaved));
}

function renderPlan() {
  const { groups, filters } = activePlan;
  const { people, count, stock, budget, budgetBasis, noHeat, noShopping, limit } = filters;
  const entries = planEntries(groups);
  const meals = entries.flat().map((entry) => entry.meal).filter(Boolean);
  const status = byId('meal-status');
  status.textContent = meals.length === 0
    ? t('条件に合う献立が見つかりませんでした。予算や調理時間、食材の条件を変えると探し直せます。')
    : meals.length < count * groups.length
      ? t('希望した{0}食のうち、条件に合う{1}食を表示しています。', count * groups.length, meals.length)
      : t('調理時間の目安 {0}分以内で検索しました。', limit);
  status.classList.toggle('empty', !meals.length);
  const recovery = byId('meal-recovery');
  recovery.replaceChildren();
  for (const { period, minimum, meals } of groups) {
    if (meals.length || !Number.isFinite(minimum) || minimum <= budget) continue;
    const basis = t(budgetBasis === 'extra' ? '買い足す食材だけ' : '使う食材すべて');
    recovery.append(element('p', 'small', t('{0}でほかの条件を保つと、{1}の目安は1人{2}円からです。', t(mealPeriodLabels[period]), basis, minimum)));
  }
  if (!recovery.children.length && !meals.length && noShopping) {
    recovery.append(element('p', 'small', t('「買い足しなし」を選んでいます。手持ち食材を確認するか、買い足しの条件を変更できます。')));
  } else if (!recovery.children.length && !meals.length && noHeat) {
    recovery.append(element('p', 'small', t('加熱なしで探しています。加熱できる場合は、調理方法の指定を変えると候補が広がります。')));
  }
  if (meals.length && noHeat) {
    recovery.append(element('p', 'small', t('加工品は包装の表示を確認し、そのまま食べられる商品を使ってください。')));
  }
  const days = entries.map((dayEntries, day) => {
    const dayPanel = element('section', 'meal-day');
    if (count > 1) dayPanel.append(element('h4', 'meal-day-heading', t('{0}日目', day + 1)));
    if (groups.length > 1 && dayEntries.every(({ meal }) => meal)) {
      const amount = estimateCost(groceries(dayEntries.map(({ meal }) => meal), 1), ingredientPrices);
      if (amount !== null) dayPanel.append(element('p', 'small muted', t('3食の食材費の目安 1人約{0}円', amount)));
    }
    for (const { group, meal } of dayEntries) {
      const title = t(mealPeriodLabels[group.period]);
      if (meal) dayPanel.append(planCard(meal, group, day, title));
      else dayPanel.append(element('p', 'empty', t('{0}は、条件に合う献立がありません。', title)));
    }
    return dayPanel;
  });
  function planCard(meal, group, day, title) {
    const card = mealCard(meal, people, title, stock);
    card.dataset.period = group.period;
    const buttons = element('div', 'actions');
    const key = mealKey(meal);
    const otherSides = group.candidates.filter((candidate) =>
      candidate.main.id === meal.main.id && candidate.staple.id === meal.staple.id && candidate.side.id !== meal.side.id,
    );
    if (otherSides.length) {
      const swapId = 'swap-' + group.period + '-' + day;
      const swap = action(t('副菜を替える'), () => {
        const replacement = selectMeals(otherSides, 1, history, true)[0];
        group.meals[day] = replacement;
        checkedItems.clear();
        remember([replacement]);
        renderPlan();
        byId(swapId)?.focus();
        status.textContent = t('副菜を「{0}」に替えました。', dishCopy(replacement.side, 0));
      });
      swap.id = swapId;
      buttons.append(swap);
    }
    const save = action('', () => favoriteLabel(save, toggleFavorite(key, people)));
    favoriteLabel(save, favorites.some((item) => item.key === key && item.people === people));
    buttons.append(save);
    card.append(buttons);
    return card;
  }
  byId('menus').replaceChildren(...days);
  byId('menu-actions').hidden = !meals.length;
  byId('discover').disabled = !groups.some((group) => {
    const visible = new Set(group.meals.map(mealKey));
    return group.candidates.some((meal) => !visible.has(mealKey(meal)));
  });
  const list = byId('buying-list');
  list.replaceChildren();
  if (!meals.length) {
    list.append(link('#other-options', t('外食や食事の支援先を見る'), 'quiet-link'));
    return;
  }
  const panel = element('div', 'panel groceries');
  panel.append(element('h3', '', t('買い足すもの')));
  const items = groceries(meals, people, stock);
  const amount = estimateCost(items, ingredientPrices);
  if (amount !== null) panel.append(element('p', 'small muted', t('表示中の{0}食分・{1}人の買い足し使用分 約{2}円', meals.length, people, amount)));
  if (!items.length) panel.append(element('p', 'muted', t('選んだ食材で作れます。必要な量がそろっているか確認してください。')));
  for (const { name, quantity, unit } of items) {
    const key = `${name}/${unit}`;
    const label = checkbox('purchased', key, `${t(name)} ${formatQuantity(quantity, unit)}`);
    label.firstChild.checked = checkedItems.has(key);
    label.addEventListener('change', () => {
      if (label.firstChild.checked) checkedItems.add(key);
      else checkedItems.delete(key);
    });
    panel.append(label);
  }
  list.append(element('p', 'small muted', t('献立の組み合わせは農林水産省の食事バランスガイドを参考にしています。')),
    link('https://www.maff.go.jp/j/syokuiku/zissen_navi/balance/guide.html', t('食事バランスガイドを読む'), 'quiet-link'));
  list.append(panel);
}

function renderFavorites() {
  const container = byId('favorites');
  const cards = [];
  for (const { key, people } of favorites) {
    const meal = restoreMeal(key);
    if (!meal) continue;
    const card = mealCard(meal, people, t('保存した献立'));
    const buttons = element('div', 'actions');
    buttons.append(
      action(t('印刷'), () => printMeals([{ meal }], people, new Set(['水']))),
      action(t('保存を取り消す'), () => {
        toggleFavorite(key, people);
        renderPlan();
        byId('saved-title').focus();
      }),
    );
    card.append(buttons);
    cards.push(card);
  }
  container.replaceChildren(...(cards.length ? cards : [element('p', 'empty', t('献立の「この献立を保存」から追加できます。'))]));
}

function printMeals(entries, people, stock) {
  const sheet = byId('print-sheet');
  const title = element('h1', '', t('献立カード'));
  sheet.replaceChildren(title, element('p', '', t('暮らしの食卓') + ' · ' + t('{0}人分', people)));
  for (const { meal, day, group } of entries) {
    const section = element('article', 'print-menu');
    const label = group ? t('{0}日目', day + 1) + ' · ' + t(mealPeriodLabels[group.period]) + ' · ' : '';
    const name = label + dishCopy(meal.main, 0);
    section.append(element('h2', '', name), element('p', '', t('調理の目安 約{0}分', meal.minutes)));
    for (const role of mealRoles) section.append(dishInstructions(meal[role], people));
    sheet.append(section);
  }
  const shopping = element('section', 'print-shopping');
  shopping.append(element('h2', '', t('買い足すもの')));
  const list = element('ul');
  for (const { name, quantity, unit } of groceries(entries.map(({ meal }) => meal), people, stock)) {
    list.append(element('li', '', `${t(name)} ${formatQuantity(quantity, unit)}`));
  }
  shopping.append(list.children.length ? list : element('p', '', t('買い足しなし')));
  shopping.append(element('p', '', t('買い物や調理が難しいときは、お住まいの市区町村の福祉窓口へ。高齢の方の生活・介護は地域包括支援センターでも相談できます。')));
  sheet.append(shopping);
  document.body.classList.add('printing');
  window.print();
}

function renderCircumstances() {
  const topic = consultForm.elements.topic.value;
  const field = byId('circumstances');
  const previous = field.dataset.topic === topic ? new Set([...field.querySelectorAll(':checked')].map((node) => node.value)) : new Set();
  field.dataset.topic = topic;
  byId('older-label').hidden = topic !== 'shopping';
  byId('consult-language-label').hidden = topic !== 'foreign';
  renderTownField();
  field.replaceChildren(...topics[topic].options.map((text, index) => {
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
  const actions = element('div', 'actions');
  for (const [phone, location] of contact.phones ?? []) {
    const label = location ? `${t(location)} ${phone}` : t('{0} に電話', phone);
    actions.append(link(`tel:${phone}`, label, 'button secondary'));
  }
  if (contact.url) actions.append(link(siteLanguage === 'en' && contact.urlEn ? contact.urlEn : contact.url, t(contact.link ?? '公式ページを見る'), 'quiet-link'));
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
  if (consultation?.signature === signature) return;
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
  byId('contacts').replaceChildren(...contacts.map(renderContact));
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
  try {
    const response = await fetch('/api/memo', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic: input.topic, options: input.options, consent: true }),
      signal: AbortSignal.timeout(20000),
    });
    if (!response.ok) throw new Error('Memo service unavailable');
    const { questions } = await response.json();
    if (consultation !== input) return;
    const suggestions = questions.filter((key) => Object.hasOwn(followupQuestions, key) && !input.questions.includes(key));
    if (suggestions.length) {
      const memo = byId('memo');
      const base = memo.value === previous
        ? previous.replace(/\n\n相談先に伝えたいことがあれば、ここに書き足せます。$/, '')
        : memo.value;
      memo.value = `${base.trimEnd()}\n\n${suggestions.map((key) => `・${followupQuestions[key]}。`).join('\n')}`;
      input.questions.push(...suggestions);
    }
    status.textContent = suggestions.length ? '聞きたいことをメモの末尾に追加しました。' : '追加の提案はありません。';
  } catch {
    if (consultation === input) status.textContent = 'AIに接続できませんでした。表示済みのメモと相談先は引き続き使えます。';
  } finally {
    input.pending = false;
    if (consultation === input) button.disabled = !byId('ai-consent').checked;
  }
}

byId('stock-list').append(...allFoods.filter((food) => !pantryStaples.includes(food)).map((food) => checkbox('stock', food, t(food))));
byId('exclude-list').append(...allFoods.map((food) => checkbox('exclude', food, t(food))));
byId('pantry-names').textContent = pantryStaples.filter((name) => name !== '水').map((name) => t(name)).join(siteLanguage === 'en' ? ', ' : '、');
byId('topic').append(...Object.entries(topics).map(([key, topic]) => new Option(t(topic.label), key)));
byId('town').append(...centers.flatMap((center) => center.area).sort((a, b) => a.localeCompare(b, 'ja')).map((town) => new Option(t(town), town)));

mealForm.addEventListener('submit', (event) => {
  event.preventDefault();
  planMeals();
  byId('meal-result-heading').focus();
});
byId('food-search').addEventListener('input', filterFoodOptions);
mealForm.elements.budgetBasis.addEventListener('change', () => {
  if (mealForm.elements.budgetBasis.value === 'extra') byId('stock-settings').open = true;
});
byId('discover').addEventListener('click', () => {
  planMeals(true);
  byId('meal-result-heading').focus();
});
byId('print-menu').addEventListener('click', () => {
  const entries = planEntries(activePlan.groups).flat().filter(({ meal }) => meal);
  printMeals(entries, activePlan.filters.people, activePlan.filters.stock);
});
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
  for (const input of mealForm.querySelectorAll('[name="stock"], [name="exclude"]')) {
    input.nextElementSibling.textContent = t(input.value);
  }
  byId('pantry-names').textContent = pantryStaples.filter((name) => name !== '水').map((name) => t(name)).join(siteLanguage === 'en' ? ', ' : '、');
  for (const option of consultForm.elements.topic.options) option.textContent = t(topics[option.value].label);
  for (const option of byId('town').options) option.textContent = t(option.value || '選ばずに探す');
  byId('budget-note').textContent = t(ingredientPriceNote);
  filterFoodOptions();
  renderPlan();
  renderFavorites();
  renderCircumstances();
  renderConsultation();
});
byId('ai-consent').addEventListener('change', (event) => {
  byId('ai-memo').disabled = !event.target.checked || !!consultation?.pending;
});
byId('ai-memo').addEventListener('click', assistMemo);
byId('saved-title').tabIndex = -1;

for (const sectionId of ['dining', 'consult']) {
  for (const anchor of document.querySelectorAll('a[href="#' + sectionId + '"]')) {
    anchor.addEventListener('click', () => {
      const topic = anchor.dataset.supportTopic;
      if (topic) {
        consultForm.elements.topic.value = topic;
        renderCircumstances();
      }
      byId(sectionId).open = true;
    });
  }
}
function openLinkedPanel() {
  if (['#dining', '#consult'].includes(location.hash)) {
    byId(location.hash.slice(1)).open = true;
  }
}
window.addEventListener('hashchange', openLinkedPanel);
openLinkedPanel();

planMeals();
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
  ingredientPriceNote = '試算用の単価で、レシピに使う分だけを計算します。レジで支払う価格はお店や包装の量によって変わります。';
  byId('budget-note').textContent = t(ingredientPriceNote);
  renderPlan();
  renderFavorites();
}).catch(() => {
  ingredientPriceNote = '食材費を読み込めませんでした。人数や調理時間で献立を探せます。';
  byId('budget-note').textContent = t(ingredientPriceNote);
});
if (['localhost', '127.0.0.1'].includes(location.hostname) && location.protocol !== 'file:') {
  fetch('/api/status').then((response) => response.json()).then(({ ai }) => {
    localAi = ai === true;
    if (consultation) byId('ai-panel').hidden = !localAi || consultation.topic === 'foreign' || siteLanguage !== 'ja';
  }).catch(() => {});
}
