const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const context = vm.createContext({
  prices: JSON.parse(fs.readFileSync(path.join(root, 'data', 'ingredient_prices.json'), 'utf8')),
});
for (const file of ['recipes.js', 'planner.js', 'support.js']) {
  vm.runInContext(fs.readFileSync(path.join(root, file), 'utf8'), context, { filename: file });
}
const evaluate = (source) => vm.runInContext(source, context);

test('budget estimates use only known prices and round up at the yen boundary', () => {
  assert.equal(evaluate("estimateCost([{name:'item', quantity:1, unit:'g'}], {item:{g:100.01}})"), 101);
  assert.equal(evaluate("estimateCost([{name:'item', quantity:1, unit:'g'}], {})"), null);
  assert.equal(evaluate('estimateCost([], {})'), 0);
});

test('ready-to-eat candidates respect ingredient and time filters', () => {
  assert.equal(evaluate(`
    (() => {
      const meals = candidatesFor({limit:10, stock:new Set(), excluded:new Set(['さば水煮缶']), noHeat:true});
      return meals.length > 0 && meals.every(meal => meal.minutes <= 10 &&
        mealRoles.every(role => noHeatRecipes.has(meal[role].id) &&
          meal[role].ingredients.every(([name]) => name !== 'さば水煮缶')));
    })()
  `), true);
});

test('all combinations in the current public catalog have prices and a measurable vegetable side', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = {limit:40, stock:new Set(), excluded:new Set()};
      const meals = [...candidatesFor(filters), ...candidatesFor({...filters, noHeat:true})];
      return meals.length > 0 && meals.every(meal => mealCost(meal, prices) > 0 && sideVegetableGrams(meal) > 0);
    })()
  `), true);
});

test('only ingredients to buy are counted, including when all food is already at home', () => {
  assert.equal(evaluate(`
    (() => {
      const [meal] = candidatesFor({limit:15, stock:new Set(), excluded:new Set(), noHeat:true});
      const all = groceries([meal], 1);
      const have = new Set(all.map(item => item.name));
      return mealCost(meal, prices) > 0 &&
        mealCost(meal, prices, have) === 0 &&
        estimateCost(groceries([meal, meal], 2, have), prices) === 0;
    })()
  `), true);
});

test('another week changes combinations and avoids repeated mains within the week', () => {
  assert.equal(evaluate(`
    (() => {
      const candidates = candidatesFor({limit:20, stock:new Set(), excluded:new Set()});
      const first = selectMeals(candidates, 7, [], false);
      const previous = new Set(first.map(mealKey));
      const next = selectMeals(candidates, 7, [...previous], false, first);
      return next.length === 7 && new Set(next.map(meal => meal.main.id)).size === 7 &&
        next.some(meal => !previous.has(mealKey(meal)));
    })()
  `), true);
});

test('three-meal mode plans breakfast, lunch and dinner independently', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = {
        period:'day', count:7, limit:20, stock:new Set(), excluded:new Set(),
        budget:null, budgetBasis:'all', preferFewer:false,
      };
      const dayPlans = planMealPeriods(filters, prices, []);
      const lunch = planMealPeriods({...filters, period:'lunch', count:1}, prices, []);
      return dayPlans.map(group => group.period).join(',') === 'breakfast,lunch,dinner' &&
        dayPlans.every(group => group.meals.length === 7 &&
          group.meals.every(meal => mealCost(meal, prices) > 0)) &&
        lunch.length === 1 && lunch[0].period === 'lunch' && lunch[0].meals.length === 1;
    })()
  `), true);
});

test('the budget applies to each meal period and unavailable periods stay empty', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = {
        period:'day', count:1, limit:20, stock:new Set(), excluded:new Set(),
        budget:150, budgetBasis:'all', preferFewer:false,
      };
      const groups = planMealPeriods(filters, prices, []);
      const strict = planMealPeriods({...filters, budget:0}, prices, []);
      return groups.some(group => group.meals.length === 1) &&
        groups.every(group => group.meals.every(meal => mealCost(meal, prices) <= 150)) &&
        strict.every(group => group.meals.length === 0 && group.minimum > 0);
    })()
  `), true);
});

const sweepFilters = (overrides = {}) => `({
  period:'dinner', count:7, limit:20, stock:new Set(['水']), excluded:new Set(),
  budget:null, budgetBasis:'all', preferFewer:false, noShopping:false, noHeat:false, ...${JSON.stringify(overrides)}
})`;

test('every ingredient and unit used by a recipe has a reference price', () => {
  assert.equal(evaluate(`
    (() => {
      const missing = [];
      for (const role of mealRoles) for (const dish of recipes[role]) for (const [name, , unit] of dish.ingredients) {
        if (!Number.isFinite(prices[name]?.[unit])) missing.push(dish.id + ':' + name + '/' + unit);
      }
      return missing.join(',');
    })()
  `), '');
});

test('a week stays full when the filters leave fewer main dishes than days', () => {
  assert.equal(evaluate(`
    (() => {
      const base = ${sweepFilters({ period: 'dinner', noShopping: true, limit: 20 })};
      base.stock = new Set(['水', '卵', 'きゅうり', 'トマト', '酢', '塩', 'こしょう', '油', 'ご飯', '白ごま', 'しょうゆ', '砂糖', 'みりん']);
      const [group] = planMealPeriods(base, prices, []);
      const keys = group.meals.map(mealKey);
      const distinctMains = new Set(group.candidates.map(meal => meal.main.id)).size;
      const mainsUsedFirst = new Set(group.meals.slice(0, distinctMains).map(meal => meal.main.id)).size === distinctMains;
      return group.meals.length === Math.min(7, group.candidates.length) &&
        new Set(keys).size === keys.length && mainsUsedFirst &&
        repeatedMainCount(group.meals) === group.meals.length - distinctMains;
    })()
  `), true);
});

test('a week with enough main dishes never repeats a main', () => {
  assert.equal(evaluate(`
    (() => {
      const [group] = planMealPeriods(${sweepFilters({ limit: 25 })}, prices, []);
      return group.meals.length === 7 && repeatedMainCount(group.meals) === 0;
    })()
  `), true);
});

test('three meals planned for one day avoid the same main when alternatives exist', () => {
  assert.equal(evaluate(`
    (() => {
      const groups = planMealPeriods(${sweepFilters({ period: 'day' })}, prices, []);
      return Array.from({ length: 7 }, (_, day) => groups.map(group => group.meals[day].main.id))
        .every(mains => new Set(mains).size === mains.length);
    })()
  `), true);
});

test('no displayed meal exceeds the budget, for either basis and including 0 yen', () => {
  assert.equal(evaluate(`
    (() => {
      const everything = new Set(allFoodNames());
      function allFoodNames() { return mealRoles.flatMap(role => recipes[role].flatMap(dish => dish.ingredients.map(([name]) => name))); }
      for (const budget of [0, 60, 100, 130, 150, 200, 300, 500]) {
        for (const budgetBasis of ['all', 'extra']) for (const period of ['breakfast', 'lunch', 'dinner']) {
          for (const stock of [new Set(['水']), everything]) {
            const filters = ${sweepFilters({ budget: 0 })};
            const [group] = planMealPeriods({ ...filters, budget, budgetBasis, period, stock }, prices, []);
            for (const meal of group.meals) {
              const cost = mealCost(meal, prices, budgetBasis === 'extra' ? stock : undefined);
              if (cost === null || cost > budget) return false;
            }
          }
        }
      }
      return true;
    })()
  `), true);
});

test('0 yen works only when everything needed is already at home', () => {
  assert.equal(evaluate(`
    (() => {
      const everything = new Set(mealRoles.flatMap(role => recipes[role].flatMap(dish => dish.ingredients.map(([name]) => name))));
      const filters = { ...${sweepFilters({ count: 3, budget: 0 })} };
      const [buying] = planMealPeriods(filters, prices, []);
      const [home] = planMealPeriods({ ...filters, budgetBasis: 'extra', stock: everything }, prices, []);
      return buying.meals.length === 0 && Number.isFinite(buying.minimum) && buying.minimum > 0 &&
        home.meals.length === 3 && home.meals.every(meal => mealCost(meal, prices, everything) === 0);
    })()
  `), true);
});

test('an unknown price is never treated as 0 yen when filtering by budget', () => {
  assert.equal(evaluate(`
    (() => {
      const partial = { ...prices };
      delete partial['卵'];
      const [group] = planMealPeriods(${sweepFilters({ budget: 10000, count: 1 })}, partial, []);
      return group.candidates.length > 0 && group.candidates.every(meal =>
        [meal.staple, meal.main, meal.side].every(dish => dish.ingredients.every(([name]) => name !== '卵')));
    })()
  `), true);
});

test('planCosts uses the same grocery quantities as the shopping list', () => {
  assert.equal(evaluate(`
    (() => {
      const [group] = planMealPeriods(${sweepFilters({ count: 3 })}, prices, []);
      const stock = new Set(['水', 'しょうゆ']);
      const costs = planCosts(group.meals, 2, stock, prices);
      const list = groceries(group.meals, 2, stock);
      const listed = list.reduce((sum, { name, quantity, unit }) => sum + quantity * prices[name][unit], 0);
      return costs.extra === Math.ceil(listed - 1e-8) && costs.all >= costs.extra &&
        costs.all === estimateCost(groceries(group.meals, 2), prices);
    })()
  `), true);
});

test('relaxation advice adds meals and never offers to clear food exclusions on its own', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = ${sweepFilters({ period: 'dinner', count: 7, budget: 100, noHeat: true, excluded: [] })};
      filters.excluded = new Set(['卵']);
      const advice = relaxSuggestions(filters, prices, 'dinner');
      const types = advice.map(item => item.type);
      const current = reachableMeals(filters, prices, 'dinner');
      const budgetAdvice = advice.find(item => item.type === 'budget');
      const applied = budgetAdvice && reachableMeals(filters, prices, 'dinner', { budget: budgetAdvice.value });
      return types.includes('budget') && advice.every(item => item.meals > current) &&
        applied === budgetAdvice.meals && !types.includes('excluded') === (reachableMeals(filters, prices, 'dinner', { excluded: new Set() }) <= current);
    })()
  `), true);
});

test('the cheapest breakfast, lunch and dinner are affordable enough to plan on a tight budget', () => {
  assert.equal(evaluate(`
    (() => ['breakfast', 'lunch', 'dinner'].every(period => {
      const [group] = planMealPeriods({ ...${sweepFilters({ count: 1, budget: 150, limit: 20 })}, period }, prices, []);
      return group.meals.length === 1 && mealCost(group.meals[0], prices) <= 150;
    }))()
  `), true);
});

test('each Nishitokyo town maps to exactly one community support center with phone and hours', () => {
  assert.equal(evaluate(`
    (() => {
      const towns = centers.flatMap((center) => center.area);
      return towns.length === new Set(towns).size && centers.length === 8 &&
        centers.every((center) => /^042-\\d{3}-\\d{4}$/.test(center.phones[0][0]) && center.hours && center.url.startsWith('https://www.city.nishitokyo.lg.jp/'));
    })()
  `), true);
  assert.equal(evaluate("supportContacts('care', 'nishitokyo', '新町', false, [])[0].title"), '新町地域包括支援センター');
});

test('support desks state hours, say the city decides eligibility, and never imply a partnership', () => {
  const contacts = JSON.parse(evaluate("JSON.stringify(supportContacts('money', 'nishitokyo', '', false, []))"));
  assert.equal(contacts.length, 2);
  const [living, general] = contacts;
  assert.match(living.hours, /8時30分.*5時/);
  assert.match(living.note, /市の案内では/);
  assert.match(living.note, /窓口で確認/);
  assert.ok(general.phones.length === 2 && general.note.includes('確認'));
  const everything = JSON.stringify(evaluate("supportContacts('foreign', 'nishitokyo', '', false, [])")) + JSON.stringify(contacts);
  assert.doesNotMatch(everything, /提携|公認|協力団体/);
  const outside = JSON.parse(evaluate("JSON.stringify(supportContacts('money', 'other', '', false, []))"));
  assert.equal(outside.length, 1);
  assert.equal(outside[0].phones, undefined);
});

test('foreign-resident support lists the Tokyo multilingual line and only offers the local center in Nishitokyo', () => {
  const titles = (region) => JSON.parse(evaluate(`JSON.stringify(supportContacts('foreign', '${region}', '', false, []).map((c) => c.title))`));
  assert.ok(titles('nishitokyo').includes('西東京市多文化共生センター'));
  assert.ok(!titles('tokyo').includes('西東京市多文化共生センター'));
  assert.ok(titles('tokyo').some((title) => title.includes('TMC Navi')));
  assert.ok(!titles('other').some((title) => title.includes('TMC Navi')));
});

test('the catalog is broad: many staples, mains and sides, each with a price and an English text', () => {
  const counts = JSON.parse(evaluate('JSON.stringify(Object.fromEntries(Object.entries(recipes).map(([role, list]) => [role, list.length])))'));
  assert.ok(counts.staple >= 38 && counts.main >= 900 && counts.side >= 250 && counts.staple + counts.main + counts.side >= 1200, JSON.stringify(counts));
  const english = fs.readFileSync(path.join(root, 'i18n.js'), 'utf8');
  const ids = JSON.parse(evaluate('JSON.stringify(Object.values(recipes).flat().map((dish) => dish.id))'));
  assert.equal(new Set(ids).size, ids.length, 'dish ids are unique');
  const names = JSON.parse(evaluate('JSON.stringify([...new Set(Object.values(recipes).flat().flatMap((dish) => dish.ingredients.map(([name]) => name)))])'));
  const lacking = names.filter((name) => !english.includes(JSON.stringify(name) + ':'));
  assert.deepEqual(lacking, [], 'ingredients without an English name');
  const withoutEnglishDish = ids.filter((id) => !english.includes(JSON.stringify(id) + ': ['));
  assert.deepEqual(withoutEnglishDish, [], 'dishes without an English title and method');
  const withoutPrice = evaluate(`Object.values(recipes).flat().flatMap((dish) => dish.ingredients.filter(([name, , unit]) => !Number.isFinite(prices[name]?.[unit])).map(([name]) => dish.id + ':' + name)).join(',')`);
  assert.equal(withoutPrice, '');
});

test('raw meat, poultry and fish dishes always say to cook them through', () => {
  const unsafe = evaluate(`
    Object.values(recipes).flat()
      .filter((dish) => dish.ingredients.some(([name]) => /鶏(?!がら)|豚|牛(?!乳)|ひき肉|生鮭|生たら|生さば|生あじ|ぶり|真鯛|めかじき|えび|いか|ほたて|あさり/.test(name)) && !/加熱済み/.test(dish.ingredients.map(([name]) => name).join()))
      .filter((dish) => !/中心|火が通|火を通/.test(dish.method))
      .map((dish) => dish.id).join(',')
  `);
  assert.equal(unsafe, '');
});

test('meals never pair two soups, a yogurt side with rice, or breakfast-only dishes outside breakfast', () => {
  assert.equal(evaluate(`
    (() => {
      const base = {limit:40, stock:new Set(), excluded:new Set()};
      const dinner = candidatesFor({...base, period:'dinner'});
      const lunch = candidatesFor({...base, period:'lunch'});
      const breakfast = candidatesFor({...base, period:'breakfast'});
      const all = [...dinner, ...lunch, ...breakfast, ...candidatesFor({...base, noHeat:true})];
      const twoSoups = all.some((meal) => soupDishes.has(meal.main.id) && soupDishes.has(meal.side.id));
      const yogurtWithRice = all.some((meal) => meal.side.id === 'tomato-yogurt' && !westernStaples.has(meal.staple.id));
      const earlyOnly = [...dinner, ...lunch].some((meal) => breakfastOnlyRecipes.has(meal.staple.id) || breakfastOnlyRecipes.has(meal.side.id));
      const noodleBreakfast = breakfast.some((meal) => noBreakfastRecipes.has(meal.staple.id));
      const dinnerDaytime = dinner.some((meal) => ['staple', 'main', 'side'].some((role) => daytimeOnlyRecipes.has(meal[role].id)));
      return !twoSoups && !yogurtWithRice && !earlyOnly && !noodleBreakfast && !dinnerDaytime && breakfast.length > 0;
    })()
  `), true);
});

test('a full week of dinners and of three daily meals uses a different main every day', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = {period:'day', count:7, limit:20, stock:new Set(['水']), excluded:new Set(), budget:null, budgetBasis:'all', preferFewer:false, noShopping:false, noHeat:false};
      const groups = planMealPeriods(filters, prices, []);
      return groups.every((group) => group.meals.length === 7 && repeatedMainCount(group.meals) === 0);
    })()
  `), true);
});


test('every catalog ingredient sits in a sensible food group, so shopping lists never bury fresh food under seasonings', () => {
  assert.equal(evaluate(`
    (() => {
      const seasonings = new Set(['水', '塩', '油', 'こしょう', 'みそ', 'しょうゆ', '酢', 'ごま油', 'みりん', '砂糖', '白ごま', 'カレー粉', '酒', 'オリーブ油', 'ドライハーブ', '片栗粉', '小麦粉', '粉チーズ', 'ケチャップ', 'ウスターソース', 'マヨネーズ', 'オイスターソース', '豆板醤', 'コチュジャン', 'ナンプラー', 'コンソメ', '鶏がらスープの素', '和風だし', 'ポン酢', 'めんつゆ', '粒マスタード', 'パン粉', '梅干し']);
      const names = new Set(mealRoles.flatMap((role) => recipes[role].flatMap((dish) => dish.ingredients.map(([name]) => name))));
      const misplaced = [...names].filter((name) => (foodGroupOf(name) === '調味料・その他') !== seasonings.has(name));
      const meals = [{staple: recipes.staple[0], main: recipes.main[0], side: recipes.side[0]}];
      const grouped = groupedGroceries(groceries(meals, 1));
      const count = grouped.reduce((sum, [, members]) => sum + members.length, 0);
      return misplaced.length === 0 && count === groceries(meals, 1).length;
    })()
  `), true);
});

test('a week of three daily meals does not lean on the same ingredient again and again', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = {period:'day', count:7, limit:20, stock:new Set(['水']), excluded:new Set(), budget:null, budgetBasis:'all', preferFewer:false, noShopping:false, noHeat:false};
      let worst = 0;
      for (let trial = 0; trial < 12; trial += 1) {
        const groups = planMealPeriods(filters, prices, trial ? ['rice/x/y'] : []);
        const uses = new Map();
        for (const meal of groups.flatMap((group) => group.meals)) {
          for (const name of variedIngredients(meal)) uses.set(name, (uses.get(name) ?? 0) + 1);
        }
        worst = Math.max(worst, ...uses.values());
      }
      return worst <= 6;
    })()
  `), true);
});

// Runs app.js against a do-nothing page so start-up code (such as reading saved meals) can be tested.
function startPage(savedMeals) {
  const stub = () => new Proxy(function () {}, {
    get: (target, prop) => {
      if (prop === Symbol.iterator) return function* () {};
      if (prop === Symbol.toPrimitive) return () => '';
      if (prop === 'then') return undefined;
      if (prop === 'length') return 0;
      return stub();
    },
    set: () => true,
    apply: () => stub(),
    construct: () => stub(),
  });
  const store = new Map([['kurashi-favorites-v1', JSON.stringify(savedMeals)]]);
  const page = vm.createContext({
    console,
    localStorage: { getItem: (key) => store.get(key) ?? null, setItem: (key, value) => store.set(key, String(value)), removeItem: (key) => store.delete(key) },
    document: stub(), window: stub(), navigator: stub(), Option: function () { return stub(); },
    FormData: function () { return { get: () => null, getAll: () => [], has: () => false }; },
    fetch: () => new Promise(() => {}), location: { hostname: 'example.org', protocol: 'https:', hash: '' },
    setTimeout, clearTimeout, siteLanguage: 'ja',
    t: (text, ...values) => text.replace(/\{(\d+)\}/g, (match, index) => values[index] ?? match),
  });
  for (const file of ['recipes.js', 'planner.js', 'support.js']) {
    vm.runInContext(fs.readFileSync(path.join(root, file), 'utf8'), page, { filename: file });
  }
  try {
    vm.runInContext(fs.readFileSync(path.join(root, 'app.js'), 'utf8'), page, { filename: 'app.js' });
  } catch {
    // Start-up past reading the saved meals needs a real page; only what ran before matters here.
  }
  return { page, store };
}

test('saved meals load at start-up, including ones with a cooked record, and unknown dishes are dropped', () => {
  const { page } = startPage([
    { key: 'rice/salmon/broccoli', people: 1, savedAt: 1, cooked: ['2026-12-01', 'bad-date'], note: 'ねぎ多め' },
    { key: 'rice/salmon/komatsuna', people: 2 },
    { key: 'rice/removed-dish/broccoli', people: 1 },
    { key: 'rice/salmon/broccoli', people: 9 },
  ]);
  assert.equal(vm.runInContext('favorites.length', page), 2);
  assert.equal(vm.runInContext('favorites[0].cooked.join()', page), '2026-12-01');
  assert.equal(vm.runInContext('favorites[0].note', page), 'ねぎ多め');
});

test('every seasoning in a recipe is used in its steps, and a seasoning named in the steps is listed', () => {
  assert.equal(evaluate(`
    (() => {
      const seasonings = ['しょうゆ', 'みそ', 'ごま油', '酢', '塩', 'こしょう', '砂糖', 'みりん', '白ごま', 'カレー粉', '酒', 'オリーブ油', 'ドライハーブ', '片栗粉', '小麦粉', '粉チーズ', 'ケチャップ', 'ウスターソース', 'マヨネーズ', 'オイスターソース', '豆板醤', 'コチュジャン', 'ナンプラー', 'コンソメ', '鶏がらスープの素', '和風だし', 'ポン酢', 'めんつゆ', '粒マスタード', 'パン粉', 'バター'];
      const problems = [];
      for (const role of mealRoles) {
        for (const dish of recipes[role]) {
          const names = dish.ingredients.map(([name]) => name);
          const steps = dish.method.replaceAll('油揚げ', '');
          // Olive oil is its own seasoning; plain oil is only checked where the steps name it on its own.
          const plainOilSteps = steps.replaceAll('オリーブ油', '');
          // Ponzu holds vinegar, so plain vinegar is only checked where the steps name it on its own.
          const plainVinegarSteps = steps.replaceAll('ポン酢', '');
          for (const name of names.filter((item) => seasonings.includes(item) || item === '油')) {
            const used = steps.includes(name) || steps.includes('調味料') || (name === '油' && /炒|焼|熱/.test(steps));
            if (!used) problems.push(dish.id + ' lists ' + name + ' but the steps never use it');
          }
          for (const name of [...seasonings, '油']) {
            const covered = names.includes(name) || (name === '油' && names.includes('ごま油'));
            if ((name === '油' ? plainOilSteps : name === '酢' ? plainVinegarSteps : steps).includes(name) && !covered) problems.push(dish.id + ' uses ' + name + ' in the steps but does not list it');
          }
        }
      }
      return problems.length === 0 ? true : problems.join('; ');
    })()
  `), true);
});

// ------------------------------------------------------------ everyday and feast meals
test('the feast catalog is big enough, all its ids exist, and every feast dish has a known price', () => {
  assert.equal(evaluate(`
    (() => {
      const all = new Map(mealRoles.flatMap((role) => recipes[role].map((dish) => [dish.id, dish])));
      const missing = [...feastRecipes].filter((id) => !all.has(id));
      const unpriced = [...feastRecipes].filter((id) => estimateCost(all.get(id).ingredients.map(([name, quantity, unit]) => ({ name, quantity, unit })), prices) === null);
      const mains = [...feastRecipes].filter((id) => recipes.main.some((dish) => dish.id === id));
      return missing.length === 0 && unpriced.length === 0 && feastRecipes.size >= 50 && mains.length >= 35;
    })()
  `), true);
});

test('"everyday" never offers a feast dish, "feast" always has a feast main (outside breakfast), and "all" offers both', () => {
  assert.equal(evaluate(`
    (() => {
      const base = { limit: 40, stock: new Set(), excluded: new Set() };
      const feastIn = (meal) => mealRoles.some((role) => feastRecipes.has(meal[role].id));
      const everyday = ['breakfast', 'lunch', 'dinner'].flatMap((period) => candidatesFor({ ...base, period, style: 'everyday' }));
      const feast = ['lunch', 'dinner'].flatMap((period) => candidatesFor({ ...base, period, style: 'feast' }));
      const feastBreakfast = ['feast', 'all'].flatMap((style) => candidatesFor({ ...base, period: 'breakfast', style }));
      const all = candidatesFor({ ...base, period: 'dinner', style: 'all' });
      const unset = candidatesFor({ ...base, period: 'dinner' });
      return everyday.length > 0 && !everyday.some(feastIn)
        && feast.length > 0 && feast.every((meal) => feastRecipes.has(meal.main.id))
        && feastBreakfast.length > 0 && !feastBreakfast.some(feastIn)
        && all.some(feastIn) && all.some((meal) => !feastIn(meal)) && unset.length === all.length;
    })()
  `), true);
});

test('feast meals give enough different mains for a week of dinners, lunches and a day, at a generous time limit', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = { period: 'day', count: 7, limit: 40, stock: new Set(['水']), excluded: new Set(), budget: null, budgetBasis: 'all', preferFewer: false, noShopping: false, noHeat: false, style: 'feast' };
      const groups = planMealPeriods(filters, prices, []);
      const dinners = groups.find((group) => group.period === 'dinner').meals;
      const lunches = groups.find((group) => group.period === 'lunch').meals;
      const breakfasts = groups.find((group) => group.period === 'breakfast').meals;
      return dinners.length === 7 && repeatedMainCount(dinners) === 0 && dinners.every((meal) => feastRecipes.has(meal.main.id))
        && lunches.length === 7 && lunches.every((meal) => feastRecipes.has(meal.main.id))
        && breakfasts.length === 7 && breakfasts.every((meal) => !feastRecipes.has(meal.main.id));
    })()
  `), true);
});

test('the everyday plan with no budget is unchanged by the feast dishes, and the new everyday dishes can be planned', () => {
  assert.equal(evaluate(`
    (() => {
      const base = { limit: 20, stock: new Set(['水']), excluded: new Set(), period: 'dinner' };
      const newMains = ['tofu-egg-toji', 'chicken-cabbage-steam', 'atsuage-cabbage-miso', 'chikuwa-egg', 'chicken-daikon', 'mackerel-moyashi', 'tofu-champuru'];
      const mains = new Set(candidatesFor({ ...base, limit: 40, style: 'everyday' }).map((meal) => meal.main.id));
      const cheap = candidatesFor({ ...base, style: 'everyday' }).filter((meal) => mealCost(meal, prices) <= 250);
      return newMains.every((id) => mains.has(id)) && cheap.length > 0
        && cheap.every((meal) => mealRoles.every((role) => !feastRecipes.has(meal[role].id)));
    })()
  `), true);
});

test('the style choice is on the form, defaults to everyday meals, and has an English text defined before the page reads it', () => {
  const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
  const group = html.slice(html.indexOf('<fieldset class="chip-group" id="style-group">'), html.indexOf('</fieldset>', html.indexOf('id="style-group"')));
  assert.match(group, /name="style" value="everyday" checked/);
  assert.match(group, /name="style" value="feast"/);
  assert.match(group, /name="style" value="all"/);
  const english = fs.readFileSync(path.join(root, 'i18n.js'), 'utf8');
  const staticEnd = english.indexOf('const languageChoice');
  const texts = group.replace(/<[^>]*>/g, '\n').split('\n').map((line) => line.trim()).filter(Boolean);
  const missing = texts.filter((text) => {
    const at = english.indexOf(JSON.stringify(text) + ':');
    return at < 0 || at > staticEnd;
  });
  assert.deepEqual(missing, []);
  const app = fs.readFileSync(path.join(root, 'app.js'), 'utf8');
  assert.match(app, /style: form\.get\('style'\) \|\| 'everyday'/);
  for (const text of ['ふだんの食事とごちそう', 'ごちそう', '写真は準備中']) assert.ok(english.includes(JSON.stringify(text) + ':'), text);
});

// ------------------------------------------------------------ one-dish meals, genres, variety
test('a dish that holds its own starch is planned with no separate staple, and no other dish is', () => {
  assert.equal(evaluate(`
    (() => {
      const base = { limit: 40, stock: new Set(['水']), excluded: new Set() };
      const meals = ['breakfast', 'lunch', 'dinner'].flatMap((period) => candidatesFor({ ...base, period, variant: 3 }));
      const complete = meals.filter((meal) => completeMeals.has(meal.main.id));
      const separate = meals.filter((meal) => !completeMeals.has(meal.main.id));
      const dishes = recipes.main.filter((dish) => completeMeals.has(dish.id));
      return completeMeals.size >= 200 && dishes.length === completeMeals.size
        && complete.length > 100 && complete.every((meal) => meal.staple.id === 'included' && meal.minutes === meal.main.minutes + meal.side.minutes)
        && separate.length > 100 && separate.every((meal) => meal.staple.id !== 'included');
    })()
  `), true);
});

test('the catalog has well over a thousand dishes in Japanese, Western, Chinese, Korean and Asian styles, all priced', () => {
  assert.equal(evaluate(`
    (() => {
      const all = mealRoles.flatMap((role) => recipes[role]).filter((dish) => dish.id !== 'included');
      const styles = new Set(all.map((dish) => cuisineOf(dish.id)));
      const names = new Set(all.map((dish) => dish.title));
      const hasTitle = (word) => all.some((dish) => dish.title.includes(word));
      return all.length >= 1000 && names.size === all.length && ['wa', 'yo', 'chu', 'kr', 'eth', 'any'].every((style) => styles.has(style))
        && ['チャーハン', 'ハンバーグ', 'パスタ', 'カレー', 'オムライス', '餃子', 'ピザトースト'].every(hasTitle);
    })()
  `), true);
});

test('the genre choice keeps a Japanese, Western or Chinese/Asian meal, with neutral dishes allowed everywhere', () => {
  assert.equal(evaluate(`
    (() => {
      const base = { limit: 40, stock: new Set(['水']), excluded: new Set(), period: 'dinner' };
      const allowed = { wa: ['wa', 'any'], yo: ['yo', 'any'], chu: ['chu', 'kr', 'eth', 'any'] };
      return Object.entries(allowed).every(([genre, styles]) => {
        const meals = candidatesFor({ ...base, genre });
        return meals.length > 200 && new Set(meals.map((meal) => meal.main.id)).size > 40
          && meals.every((meal) => mealRoles.every((role) => styles.includes(cuisineOf(meal[role].id))));
      });
    })()
  `), true);
});

test('a one-dish meal never gets a side of another regional style, and bread never goes with a Japanese main', () => {
  assert.equal(evaluate(`
    (() => {
      const base = { limit: 40, stock: new Set(['水']), excluded: new Set() };
      const meals = ['breakfast', 'lunch', 'dinner'].flatMap((period) => [0, 1].flatMap((variant) => candidatesFor({ ...base, period, variant })));
      const fits = { wa: ['wa', 'any'], yo: ['yo', 'any'], chu: ['chu', 'kr', 'any'], kr: ['kr', 'chu', 'any'], eth: ['eth', 'any'] };
      const sidesMatch = meals.filter((meal) => completeMeals.has(meal.main.id) && fits[cuisineOf(meal.main.id)])
        .every((meal) => fits[cuisineOf(meal.main.id)].includes(cuisineOf(meal.side.id)));
      const breadWithJapanese = meals.some((meal) => westernStaples.has(meal.staple.id) && cuisineOf(meal.main.id) === 'wa');
      const misoWithBread = meals.some((meal) => soupDishes.has(meal.side.id) && cuisineOf(meal.side.id) === 'wa' && westernStaples.has(meal.staple.id));
      return meals.length > 500 && sidesMatch && !breadWithJapanese && !misoWithBread;
    })()
  `), true);
});

test('meals are not always rice: a week of dinners and lunches uses several different staples and one-dish meals', () => {
  assert.equal(evaluate(`
    (() => {
      let worst = Infinity;
      for (const style of ['everyday', 'all']) for (const period of ['dinner', 'lunch']) for (let trial = 0; trial < 4; trial += 1) {
        const filters = { period, count: 7, limit: 25, stock: new Set(['水']), excluded: new Set(), budget: null, budgetBasis: 'all', preferFewer: false, noShopping: false, noHeat: false, style };
        const history = Array.from({ length: trial * 3 }, (_, index) => 'rice/x/' + index);
        const [group] = planMealPeriods(filters, prices, history);
        const staples = new Set(group.meals.map((meal) => meal.staple.id));
        const plainRice = group.meals.filter((meal) => meal.staple.id === 'rice').length;
        worst = Math.min(worst, staples.size - (plainRice > 3 ? 3 : 0));
      }
      return worst >= 3;
    })()
  `), true);
});

test('choosing meals stays quick with a catalog of over a thousand dishes', () => {
  assert.equal(evaluate(`
    (() => {
      const start = Date.now();
      const meals = candidatesFor({ limit: 40, stock: new Set(['水']), excluded: new Set(), period: 'dinner', style: 'all' });
      const planned = planMealPeriods({ period: 'day', count: 7, limit: 25, stock: new Set(['水']), excluded: new Set(), budget: 400, budgetBasis: 'all', preferFewer: false, noShopping: false, noHeat: false }, prices, []);
      return meals.length < 20000 && planned.every((group) => group.meals.length === 7) && Date.now() - start < 15000;
    })()
  `), true);
});

test('the side dish note says "mushrooms" only for a side that has some', () => {
  const app = fs.readFileSync(path.join(root, 'app.js'), 'utf8');
  assert.match(app, /mushroomIngredients\.has\(name\)/);
  assert.match(app, /'副菜に使う野菜・きのこは1人分\{0\}gです。' : '副菜に使う野菜は1人分\{0\}gです。'/);
  const english = fs.readFileSync(path.join(root, 'i18n.js'), 'utf8');
  assert.ok(english.includes('"副菜に使う野菜は1人分{0}gです。":'));
  assert.equal(evaluate(`
    (() => {
      const mushroomSides = recipes.side.filter((dish) => dish.ingredients.some(([name]) => mushroomIngredients.has(name)));
      const plainSides = recipes.side.filter((dish) => !dish.ingredients.some(([name]) => mushroomIngredients.has(name)));
      return mushroomSides.length > 10 && plainSides.length > 100 && ['しめじ', 'えのき', 'まいたけ', 'しいたけ'].every((name) => mushroomIngredients.has(name));
    })()
  `), true);
});

test('the genre choice is on the form, defaults to any, and has English texts', () => {
  const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
  const group = html.slice(html.indexOf('<fieldset class="chip-group" id="genre-group">'), html.indexOf('</fieldset>', html.indexOf('id="genre-group"')));
  for (const value of ['all', 'wa', 'yo', 'chu']) assert.match(group, new RegExp('name="genre" value="' + value + '"'));
  assert.match(group, /name="genre" value="all" checked/);
  const english = fs.readFileSync(path.join(root, 'i18n.js'), 'utf8');
  const staticEnd = english.indexOf('const languageChoice');
  for (const text of ['料理のジャンル', 'おまかせ', '和食', '洋食', '中華・アジア']) {
    const at = english.indexOf(JSON.stringify(text) + ':');
    assert.ok(at > 0 && at < staticEnd, text);
  }
  assert.ok(english.includes('"主食と主菜":'));
  const app = fs.readFileSync(path.join(root, 'app.js'), 'utf8');
  assert.match(app, /genre: form\.get\('genre'\) \|\| 'all'/);
});

test('rice-family staples are not most of a plan: one-dish meals, bread and noodles take a fair share', () => {
  assert.equal(evaluate(`
    (() => {
      let one = 0, rice = 0, total = 0;
      for (const style of ['everyday', 'all']) for (const period of ['dinner', 'lunch']) for (let trial = 0; trial < 5; trial += 1) {
        const filters = { period, count: 7, limit: 25, stock: new Set(['水']), excluded: new Set(), budget: null, budgetBasis: 'all', preferFewer: false, noShopping: false, noHeat: false, style };
        const [group] = planMealPeriods(filters, prices, Array.from({ length: trial * 3 }, (_, index) => 'rice/x/' + index));
        for (const meal of group.meals) {
          total += 1;
          if (meal.staple.id === 'included') one += 1;
          else if (stapleFamily(meal.staple.id) === 'rice') rice += 1;
        }
      }
      return total === 140 && one / total >= 0.12 && one / total <= 0.45 && rice / total <= 0.4;
    })()
  `), true);
});

// ------------------------------------------------------------ changing one dish of a meal
test('the staple and the side can each be changed on their own, and every choice still fits the plan', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = { period: 'dinner', count: 7, limit: 20, stock: new Set(['水']), excluded: new Set(), budget: 400, budgetBasis: 'all', preferFewer: false, noShopping: false, noHeat: false, style: 'everyday' };
      const [group] = planMealPeriods(filters, prices, []);
      let separate = 0;
      for (const meal of group.meals) {
        for (const role of ['staple', 'side']) {
          const choices = swapChoices(meal, role, filters, prices, 'dinner');
          const others = ['staple', 'main', 'side'].filter((other) => other !== role);
          const fine = choices.every((choice) => others.every((other) => choice[other] === meal[other]) && choice[role].id !== meal[role].id
            && choice.minutes <= filters.limit && pairsWell(choice.staple, choice.main, choice.side)
            && mealCost(choice, prices) <= filters.budget && (choice.staple.id === 'included') === (meal.staple.id === 'included'));
          if (!fine || new Set(choices.map((choice) => choice[role].id)).size !== choices.length) return false;
          if (role === 'staple' && meal.staple.id === 'included' && choices.length) return false;
          if (role === 'staple' && meal.staple.id !== 'included') {
            separate += 1;
            if (choices.length < 2) return false;
          }
          if (role === 'side' && choices.length < 3) return false;
        }
      }
      return separate >= 2;
    })()
  `), true);
});

test('a staple of the same kind is not offered as the replacement when another kind fits (bread is changed to something else)', () => {
  assert.equal(evaluate(`
    (() => {
      const filters = { period: 'dinner', count: 1, limit: 40, stock: new Set(['水']), excluded: new Set(), budget: null, budgetBasis: 'all', preferFewer: false, noShopping: false, noHeat: false };
      const pick = (list, id) => list.find((dish) => dish.id === id);
      const salad = recipes.side.find((dish) => dish.id.startsWith('salad-') && cuisineOf(dish.id) === 'any');
      const main = recipes.main.find((dish) => cuisineOf(dish.id) === 'yo' && !completeMeals.has(dish.id) && !sharesFood(dish, salad) && pairsWell(pick(recipes.staple, 'bread-roll'), dish, salad));
      const meal = { staple: pick(recipes.staple, 'bread-roll'), main, side: salad, minutes: 0 };
      meal.minutes = meal.staple.minutes + meal.main.minutes + meal.side.minutes;
      const choices = swapChoices(meal, 'staple', filters, prices, 'dinner');
      return choices.length > 3 && choices.every((choice) => stapleFamily(choice.staple.id) !== 'bread')
        && choices.some((choice) => stapleFamily(choice.staple.id) === 'rice');
    })()
  `), true);
});

test('changing the staple respects the no-cooking and budget choices', () => {
  assert.equal(evaluate(`
    (() => {
      const cold = { period: 'lunch', count: 1, limit: 25, stock: new Set(['水']), excluded: new Set(), budget: null, budgetBasis: 'all', preferFewer: false, noShopping: false, noHeat: true };
      const [group] = planMealPeriods(cold, prices, []);
      const meal = group.meals.find((item) => item.staple.id !== 'included');
      const choices = meal ? swapChoices(meal, 'staple', cold, prices, 'lunch') : [];
      const noCooking = choices.every((choice) => noHeatRecipes.has(choice.staple.id));
      const tight = { ...cold, noHeat: false, budget: 120, period: 'dinner' };
      const [dinner] = planMealPeriods(tight, prices, []);
      const cheapMeal = dinner.meals.find((item) => item.staple.id !== 'included');
      const cheap = cheapMeal ? swapChoices(cheapMeal, 'staple', tight, prices, 'dinner') : [];
      return noCooking && cheap.every((choice) => mealCost(choice, prices) <= 120);
    })()
  `), true);
});

test('the page offers both swap buttons, with English texts', () => {
  const app = fs.readFileSync(path.join(root, 'app.js'), 'utf8');
  assert.match(app, /\['staple', '主食を替える', '主食を「\{0\}」に替えました。'\]/);
  assert.match(app, /\['side', '副菜を替える', '副菜を「\{0\}」に替えました。'\]/);
  const english = fs.readFileSync(path.join(root, 'i18n.js'), 'utf8');
  for (const text of ['主食を替える', '主食を「{0}」に替えました。', '副菜を替える', '副菜を「{0}」に替えました。']) assert.ok(english.includes(JSON.stringify(text) + ':'), text);
});

test('a swap redraws only its own card and keeps the pressed button where it was, so the page does not jump', () => {
  const app = fs.readFileSync(path.join(root, 'app.js'), 'utf8');
  const start = app.indexOf('const swap = action(');
  const handler = app.slice(start, app.indexOf('swap.id = swapId;', start));
  assert.ok(start > 0 && handler.length > 100);
  // not the whole list: renderPlan would rebuild every day and every photo
  assert.doesNotMatch(handler, /renderPlan\(/);
  assert.match(handler, /refreshDay\(day, group\.period\)/);
  // the position of the pressed button is read before the change and restored afterwards; focus must not scroll by itself
  assert.match(handler, /swap\.getBoundingClientRect\(\)\.top/);
  assert.match(handler, /focusNode\(target, \{ preventScroll: true \}\)/);
  assert.match(handler, /window\.scrollBy\(0, moved\)/);
  // only the swapped card, the day's summary lines and the shopping list are replaced
  const refresh = app.slice(app.indexOf('function refreshDay('), app.indexOf('function renderBuying('));
  assert.doesNotMatch(refresh, /setChildren\(/);
  assert.match(refresh, /\[data-period="\$\{period\}"\]/);
  assert.match(refresh, /'\.day-total', '\.day-dishes', '\.day-cost'/);
  assert.match(refresh, /renderBuying\(meals, filters\)/);
});

