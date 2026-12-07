const mealRoles = ['staple', 'main', 'side'];
const mealLabels = { staple: '主食', main: '主菜', side: '副菜' };
const mealPeriodLabels = { breakfast: '朝食', lunch: '昼食', dinner: '夕食' };
const timeOptions = [10, 15, 20, 25, 40];

// A missing unit price makes the whole estimate unknown (null); it is never treated as 0 yen.
function estimateCost(items, prices) {
  if (!prices) return null;
  let total = 0;
  for (const { name, quantity, unit } of items) {
    const unitPrice = prices[name]?.[unit];
    if (!Number.isFinite(unitPrice) || unitPrice < 0) return null;
    total += quantity * unitPrice;
  }
  return Math.max(0, Math.ceil(total - 1e-8));
}

function mealCost(meal, prices, stock = emptyStock) {
  return estimateCost(groceryItems([meal], 1, stock), prices);
}

// One place decides every total shown on screen and in print: all ingredients used, and
// only the ingredients still to buy (stock is the set of foods already at home).
function planCosts(meals, people, stock, prices) {
  return {
    all: estimateCost(groceries(meals, people), prices),
    extra: stock ? estimateCost(groceries(meals, people, stock), prices) : null,
  };
}

function mealKey(meal) {
  return mealRoles.map((role) => meal[role].id).join('/');
}

function sideVegetableGrams(meal) {
  return meal.side.ingredients
    .filter(([name, , unit]) => unit === 'g' && vegetableIngredients.has(name))
    .reduce((sum, [, grams]) => sum + grams, 0);
}

const emptyStock = new Set();

function groceryItems(meals, people, stock = emptyStock) {
  const list = new Map();
  for (const meal of meals) {
    for (const role of mealRoles) {
      for (const [name, quantity, unit] of meal[role].ingredients) {
        if (stock.has(name)) continue;
        const key = `${name}/${unit}`;
        const previous = list.get(key)?.quantity ?? 0;
        list.set(key, { name, quantity: previous + quantity * people, unit });
      }
    }
  }
  return [...list.values()];
}

// The shopping list is sorted for reading; cost and variety checks use the cheaper unsorted list.
function groceries(meals, people, stock = emptyStock) {
  return groceryItems(meals, people, stock).sort((a, b) => a.name.localeCompare(b.name, 'ja'));
}

// Keeps odd combinations out: two soups in one meal, or a yogurt side next to rice and fish.
function pairsWell(staple, main, side) {
  if (soupDishes.has(main.id) && soupDishes.has(side.id)) return false;
  if (side.id === 'tomato-yogurt') return westernStaples.has(staple.id);
  if (staple.id === 'oatmeal' && soupDishes.has(side.id)) return false;
  return true;
}

// "everyday" keeps the usual plan (no feast dishes at all); "feast" needs a feast main dish, while the staple and
// side may be anything; any other value (or none) allows every dish. Breakfast is always everyday food.
function styleAllows(style, role, id, period) {
  if (style === 'everyday' || period === 'breakfast') return !feastRecipes.has(id);
  if (style === 'feast') return role !== 'main' || feastRecipes.has(id);
  return true;
}

function candidatesFor({ limit, stock, excluded, noShopping, noHeat, style, period = 'dinner' }) {
  const choices = Object.fromEntries(mealRoles.map((role) => [role, recipes[role].filter((dish) =>
    styleAllows(style, role, dish.id, period) &&
    (!noHeat || noHeatRecipes.has(dish.id)) &&
    (noHeat || !readyToEatStaples.has(dish.id)) &&
    (period !== 'dinner' || !daytimeOnlyRecipes.has(dish.id)) &&
    (period !== 'breakfast' || !noBreakfastRecipes.has(dish.id)) &&
    (period === 'breakfast' || !breakfastOnlyRecipes.has(dish.id)) &&
    (role !== 'main' || period === 'dinner' || (period === 'breakfast' ? breakfastMains : lunchMains).has(dish.id)) &&
    dish.ingredients.every(([name]) => !excluded.has(name) && (!noShopping || stock.has(name))),
  )]));
  const candidates = [];
  for (const staple of choices.staple) {
    for (const main of choices.main) {
      for (const side of choices.side) {
        const minutes = staple.minutes + main.minutes + side.minutes;
        if (minutes > limit || !pairsWell(staple, main, side)) continue;
        const mainIngredients = new Set(main.ingredients.map(([name]) => name));
        const repeatsVegetable = side.ingredients.some(([name]) =>
          mainIngredients.has(name) && !pantryStaples.includes(name),
        );
        if (repeatsVegetable) continue;
        const meal = { staple, main, side, minutes };
        meal.missing = new Set(groceryItems([meal], 1, stock).map(({ name }) => name)).size;
        candidates.push(meal);
      }
    }
  }
  return candidates;
}

// Picks `count` meals. Different main dishes come first; only when the filters leave fewer
// main dishes than days does a main repeat (with a different staple or side), so a week is
// filled instead of silently stopping early. `dayAvoid[day]` lists mains already planned for
// that day in an earlier meal period.
// `usage` counts how often each ingredient is already planned (shared across the meal periods
// of one plan), so a week does not lean on the same vegetable or protein again and again.
function selectMeals(candidates, count, history, preferFewer, previous = [], dayAvoid = [], usage = new Map()) {
  const selected = [];
  const usedMains = new Map();
  const usedKeys = new Set();
  const sides = new Set();
  const groups = new Set();
  const recentMains = new Set(history.slice(-14).map((key) => key.split('/')[1]));
  const recentMeals = new Set(history);
  const previousMeals = new Set(previous.map(mealKey));
  const unusedMain = (meal) => !usedMains.has(meal.main.id);
  for (let index = 0; index < count; index += 1) {
    const avoid = dayAvoid[index];
    const score = (meal) => (
      (usedMains.get(meal.main.id) ?? 0) * 20
      + (groups.has(meal.main.group) ? 6 : 0)
      + (sides.has(meal.side.id) ? 4 : 0)
      + (avoid?.has(meal.main.id) ? 25 : 0)
      + (recentMeals.has(mealKey(meal)) ? 30 : 0)
      + (recentMains.has(meal.main.id) ? (previous.length ? 35 : 7) : 0)
      + (preferFewer ? meal.missing * 5 : 0)
      + 2 * variedIngredients(meal).reduce((sum, name) => sum + (usage.get(name) ?? 0), 0)
    );
    const open = candidates.filter((meal) => !usedKeys.has(mealKey(meal)));
    const fresh = previous.length ? open.filter((meal) => !previousMeals.has(mealKey(meal))) : open;
    const pool = [fresh.filter(unusedMain), open.filter(unusedMain), fresh, open].find((list) => list.length) ?? [];
    const pick = pool.reduce((best, meal) => !best || score(meal) < score(best) ? meal : best, null);
    if (!pick) break;
    selected.push(pick);
    usedMains.set(pick.main.id, (usedMains.get(pick.main.id) ?? 0) + 1);
    usedKeys.add(mealKey(pick));
    sides.add(pick.side.id);
    groups.add(pick.main.group);
    for (const name of variedIngredients(pick)) usage.set(name, (usage.get(name) ?? 0) + 1);
  }
  return selected;
}

// Ingredients that make a meal feel different: the main and side, minus pantry basics and water.
function variedIngredients(meal) {
  meal.varied ??= [...new Set([...meal.main.ingredients, ...meal.side.ingredients].map(([name]) => name))]
    .filter((name) => name !== '水' && !pantryStaples.includes(name));
  return meal.varied;
}

function repeatedMainCount(meals) {
  return meals.length - new Set(meals.map((meal) => meal.main.id)).size;
}

function withinBudget(meals, prices, { budget, budgetBasis, stock }) {
  if (budget === null) return meals;
  return meals.filter((meal) => {
    const cost = mealCost(meal, prices, budgetBasis === 'extra' ? stock : undefined);
    return cost !== null && cost <= budget;
  });
}

function planMealPeriods(filters, prices, history, previous = []) {
  const { period, stock, budget, budgetBasis, count, preferFewer } = filters;
  const periods = period === 'day' ? Object.keys(mealPeriodLabels) : [period];
  let selectionHistory = history;
  const dayMains = Array.from({ length: count }, () => new Set());
  const usage = new Map();
  return periods.map((period) => {
    let minimum = Infinity;
    const candidates = candidatesFor({ ...filters, period }).filter((meal) => {
      if (budget === null) return true;
      const cost = mealCost(meal, prices, budgetBasis === 'extra' ? stock : undefined);
      if (cost === null) return false;
      minimum = Math.min(minimum, cost);
      return cost <= budget;
    });
    const previousMeals = previous.find((group) => group.period === period)?.meals ?? [];
    const meals = selectMeals(candidates, count, selectionHistory, preferFewer, previousMeals, dayMains, usage);
    meals.forEach((meal, day) => dayMains[day]?.add(meal.main.id));
    selectionHistory = [...selectionHistory, ...meals.map(mealKey)];
    return { period, candidates, meals, minimum };
  });
}

// How many meals the current filters could give for one meal period (up to `count`).
function reachableMeals(filters, prices, period, overrides = {}) {
  const next = { ...filters, ...overrides, period };
  const pool = withinBudget(candidatesFor(next), prices, next);
  return selectMeals(pool, filters.count, [], false).length;
}

// Single changes that would add meals to a period that has none (or too few). Nothing is
// applied automatically: the page offers each as a button, and food exclusions are only
// ever pointed out, never cleared for the user.
function relaxSuggestions(filters, prices, period) {
  const { budget, budgetBasis, stock, limit, noHeat, noShopping, excluded, count } = filters;
  const current = reachableMeals(filters, prices, period);
  if (current >= count) return [];
  const suggestions = [];
  const basisStock = budgetBasis === 'extra' ? stock : undefined;
  if (budget !== null) {
    const priced = candidatesFor({ ...filters, period })
      .map((meal) => ({ meal, cost: mealCost(meal, prices, basisStock) }))
      .filter(({ cost }) => cost !== null);
    const reach = (ceiling) => selectMeals(priced.filter(({ cost }) => cost <= ceiling).map(({ meal }) => meal), count, [], false).length;
    const costs = [...new Set(priced.map(({ cost }) => cost).filter((cost) => cost > budget))].sort((a, b) => a - b);
    const target = Math.min(count, reach(Infinity));
    // How many meals a ceiling reaches only grows as the ceiling rises, so bisect for the lowest one.
    const lowestReaching = (needed) => {
      let low = 0;
      let high = costs.length;
      while (low < high) {
        const middle = (low + high) >> 1;
        if (reach(costs[middle]) >= needed) high = middle;
        else low = middle + 1;
      }
      return costs[low];
    };
    const value = lowestReaching(Math.max(target, current + 1)) ?? lowestReaching(current + 1);
    if (value !== undefined) suggestions.push({ type: 'budget', value, meals: reach(value) });
  }
  const longer = timeOptions.filter((minutes) => minutes > limit);
  const reached = new Map();
  const reachedAt = (minutes) => {
    if (!reached.has(minutes)) reached.set(minutes, reachableMeals(filters, prices, period, { limit: minutes }));
    return reached.get(minutes);
  };
  const bestTime = Math.max(0, ...longer.map(reachedAt));
  const minutes = longer.find((option) => reachedAt(option) >= Math.min(count, bestTime) && reachedAt(option) > current);
  if (minutes !== undefined) suggestions.push({ type: 'time', value: minutes, meals: reachedAt(minutes) });
  const toggles = [['heat', noHeat, { noHeat: false }], ['shopping', noShopping, { noShopping: false }],
    ['excluded', excluded.size > 0, { excluded: new Set() }]];
  for (const [type, active, overrides] of toggles) {
    if (!active) continue;
    const meals = reachableMeals(filters, prices, period, overrides);
    if (meals > current) suggestions.push({ type, meals });
  }
  if (budget !== null && budgetBasis === 'all') {
    const meals = reachableMeals(filters, prices, period, { budgetBasis: 'extra' });
    if (meals > current) suggestions.push({ type: 'basis', meals });
  }
  return suggestions;
}

// Foods are listed under a few headings so a long catalog stays easy to scan.
const foodGroupTitles = ['主食・パン・麺', '肉・魚・卵', '豆腐・大豆・納豆', '野菜・きのこ・いも・海藻', '乳製品', '調味料・その他'];
const foodGroupMembers = {
  '主食・パン・麺': ['ご飯', 'もち麦ご飯', '玄米ご飯', '雑穀ご飯', '全粒粉パン', '冷凍うどん', 'ゆでそば', 'オートミール', '市販のおにぎり'],
  '肉・魚・卵': ['生鮭', '生たら', '真鯛', 'ぶり', '生さば', '生あじ', 'めかじき', 'むきえび', 'ほたて貝柱', 'いか', 'あさり',
    'さば水煮缶', 'ツナ水煮缶', 'ちくわ', '鶏むね肉', '鶏もも肉', '鶏ささみ', '鶏手羽元', '鶏ひき肉', '豚こま肉', '豚ロース薄切り肉', '豚ヒレ肉',
    '豚ひき肉', '牛もも肉', '加熱済み蒸し鶏', '卵'],
  '豆腐・大豆・納豆': ['木綿豆腐', '厚揚げ', '油揚げ', '納豆', 'ひよこ豆水煮', '大豆水煮', '冷凍むき枝豆'],
  '野菜・きのこ・いも・海藻': ['じゃがいも', 'さつまいも', '長ねぎ', 'しょうが', 'にんにく', 'ホールトマト缶', 'レモン', 'アボカド', '乾燥わかめ', '焼きのり'],
  '乳製品': ['スライスチーズ', '無糖ヨーグルト', '牛乳'],
};
function foodGroupOf(food) {
  if (vegetableIngredients.has(food)) return '野菜・きのこ・いも・海藻';
  return foodGroupTitles.find((title) => foodGroupMembers[title]?.includes(food)) ?? '調味料・その他';
}

// The shopping list follows the same food groups, so it reads like the sections of a store.
function groupedGroceries(items) {
  return foodGroupTitles.flatMap((title) => {
    const members = items.filter(({ name }) => foodGroupOf(name) === title);
    return members.length ? [[title, members]] : [];
  });
}

function formatQuantity(quantity, unit) {
  const amount = Math.round(quantity * 100) / 100;
  return `${amount}${t(unit, amount)}`;
}
