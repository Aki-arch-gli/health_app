const mealRoles = ['staple', 'main', 'side'];
const mealLabels = { staple: '主食', main: '主菜', side: '副菜' };
const mealPeriodLabels = { breakfast: '朝食', lunch: '昼食', dinner: '夕食' };
const timeOptions = [10, 15, 20, 25, 40];

// A missing unit price makes the whole estimate unknown (null); it is never treated as 0 yen.
function estimateCost(items, prices) {
  if (!prices) return null;
  let total = 0;
  for (const { name, quantity, unit } of items) {
    const unitPrices = prices[name];
    const unitPrice = unitPrices ? unitPrices[unit] : undefined;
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
        const previous = list.has(key) ? list.get(key).quantity : 0;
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

// ---------------------------------------------------------------- what goes with what
function cuisineOf(id) {
  return dishCuisine[id] || 'any';
}

// "genre" is the person's choice of Japanese, Western or Chinese/Asian food; neutral dishes fit every genre.
const genreCuisines = { wa: ['wa', 'any'], yo: ['yo', 'any'], chu: ['chu', 'kr', 'eth', 'any'] };
function genreAllows(genre, id) {
  const allowed = genreCuisines[genre];
  return !allowed || allowed.includes(cuisineOf(id));
}

// A dish that already holds the rice, noodles or bread takes a side dish of its own kind or a neutral one.
const completeSides = { wa: ['wa', 'any'], yo: ['yo', 'any'], chu: ['chu', 'kr', 'any'], kr: ['kr', 'chu', 'any'], eth: ['eth', 'any'] };

// Keeps odd combinations out: two soups in one meal, a yogurt side next to rice and fish, bread beside a Japanese
// main, a miso-style soup beside bread, or a separate staple next to a dish that already contains one.
function pairsWell(staple, main, side) {
  const complete = completeMeals.has(main.id);
  if ((staple.id === 'included') !== complete) return false;
  if (soupDishes.has(main.id) && soupDishes.has(side.id)) return false;
  if (side.id === 'tomato-yogurt' && !westernStaples.has(staple.id)) return false;
  if (staple.id === 'oatmeal' && soupDishes.has(side.id)) return false;
  const mainStyle = cuisineOf(main.id);
  const sideStyle = cuisineOf(side.id);
  if (complete) return !completeSides[mainStyle] || completeSides[mainStyle].includes(sideStyle);
  if (westernStaples.has(staple.id) && mainStyle !== 'yo' && mainStyle !== 'any') return false;
  if (soupDishes.has(side.id)) {
    if (sideStyle === 'wa' && westernStaples.has(staple.id)) return false;
    if (sideStyle !== 'any' && mainStyle !== 'any' && sideStyle !== mainStyle && !(sideStyle === 'wa' && mainStyle === 'yo')) return false;
  }
  return true;
}

// "everyday" keeps the usual plan (no feast dishes at all); "feast" needs a feast main dish, while the staple and
// side may be anything; any other value (or none) allows every dish. Breakfast is always everyday food.
function styleAllows(style, role, id, period) {
  if (style === 'everyday' || period === 'breakfast') return !feastRecipes.has(id);
  if (style === 'feast') return role !== 'main' || feastRecipes.has(id);
  return true;
}

// Rice dishes are the largest group of staples, so staples are also spread by kind (rice, bread, noodles, other).
function stapleFamily(id) {
  if (id === 'included') return 'one-dish';
  if (/^(rice|barley|brown-rice|millet|edamame-rice|mushroom-rice|corn-steamed-rice)/.test(id)) return 'rice';
  if (westernStaples.has(id)) return 'bread';
  return id === 'udon' || id === 'soba' ? 'noodle' : id;
}

function hashText(text) {
  let hash = 2166136261;
  for (let index = 0; index < text.length; index += 1) {
    hash ^= text.charCodeAt(index);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

function rotated(list, offset) {
  return list.length ? list.slice(offset % list.length).concat(list.slice(0, offset % list.length)) : list;
}

// Ingredients that make two dishes feel alike (everything except seasonings and water); a side never repeats the main's.
const foodFactCache = new Map();
function foodFacts(dish) {
  let facts = foodFactCache.get(dish);
  if (!facts) {
    facts = new Set(dish.ingredients.map(([name]) => name).filter((name) => name !== '水' && !pantryStaples.includes(name) && foodGroupOf(name) !== '調味料・その他'));
    foodFactCache.set(dish, facts);
  }
  return facts;
}

function sharesFood(main, side) {
  const mainFacts = foodFacts(main);
  for (const name of foodFacts(side)) if (mainFacts.has(name)) return true;
  return false;
}

// The dishes that pass every filter that does not depend on the other dishes of the meal.
function dishPools({ stock, excluded, noShopping, noHeat, style, genre, period = 'dinner' }) {
  const pools = {};
  for (const role of mealRoles) {
    pools[role] = recipes[role].filter((dish) =>
      styleAllows(style, role, dish.id, period) &&
      genreAllows(genre, dish.id) &&
      (!noHeat || noHeatRecipes.has(dish.id)) &&
      (noHeat || !readyToEatStaples.has(dish.id)) &&
      (period !== 'dinner' || !daytimeOnlyRecipes.has(dish.id)) &&
      (period !== 'breakfast' || !noBreakfastRecipes.has(dish.id)) &&
      (period === 'breakfast' || !breakfastOnlyRecipes.has(dish.id)) &&
      (role !== 'main' || period === 'dinner' || (period === 'breakfast' ? breakfastMains : lunchMains).has(dish.id)) &&
      dish.ingredients.every(([name]) => !excluded.has(name) && (!noShopping || stock.has(name))),
    );
  }
  return pools;
}

// Raw cost of one dish (before rounding): ingredients already at home are left out when the budget counts only
// what is to be bought. null when any price is missing, so an unknown price is never read as 0 yen.
function costTable(prices, basisStock) {
  const table = new Map();
  return (dish) => {
    if (!table.has(dish)) {
      let total = 0;
      for (const [name, quantity, unit] of dish.ingredients) {
        if (basisStock.has(name)) continue;
        const unitPrices = prices[name];
        const price = unitPrices ? unitPrices[unit] : undefined;
        if (!Number.isFinite(price) || price < 0) {
          total = null;
          break;
        }
        total += quantity * price;
      }
      table.set(dish, total);
    }
    return table.get(dish);
  };
}

const roundedCost = (total) => Math.max(0, Math.ceil(total - 1e-8));

// The meals the filters allow. With a large catalog the complete list would be huge, so every main dish contributes
// up to `perMain` meals (at most `perStaple` sides for each staple), chosen from a starting point that depends on the
// dish and on `variant`; a main dish with at least one possible meal is therefore never lost. With a budget and unit
// prices the budget is applied here, so the cap is spent on meals that fit.
function candidatesFor({ limit, stock, excluded, noShopping, noHeat, style, genre, period = 'dinner', variant = 0, budget = null, budgetBasis = 'all', prices = null, perMain = 12, perStaple = 3 }) {
  const choices = dishPools({ stock, excluded, noShopping, noHeat, style, genre, period });
  const budgeted = budget !== null && budget !== undefined && Boolean(prices);
  const costOf = budgeted ? costTable(prices, budgetBasis === 'extra' ? stock : emptyStock) : () => 0;
  const usable = (list) => (budgeted ? list.filter((dish) => costOf(dish) !== null) : list);
  const included = choices.staple.find((dish) => dish.id === 'included');
  const plainStaples = usable(choices.staple.filter((dish) => dish.id !== 'included'));
  const mains = usable(choices.main);
  const sides = usable(choices.side);
  const cheapest = (list) => list.reduce((low, dish) => Math.min(low, costOf(dish)), Infinity);
  const minSide = cheapest(sides);
  const minPlain = cheapest(plainStaples);
  const minSideMinutes = Math.min(...sides.map((dish) => dish.minutes));
  const candidates = [];
  for (const main of mains) {
    const complete = completeMeals.has(main.id);
    const staples = complete ? (included ? [included] : []) : plainStaples;
    const room = limit - main.minutes;
    if (!staples.length || !sides.length || room < 0) continue;
    const mainCost = costOf(main);
    if (budgeted && roundedCost(mainCost + (complete ? 0 : minPlain) + minSide) > budget) continue;
    let found = 0;
    stapleLoop: for (const staple of rotated(staples, hashText('s' + main.id + variant))) {
      if (staple.minutes + minSideMinutes > room) continue;
      const stapleCost = costOf(staple);
      let forThisStaple = 0;
      for (const side of rotated(sides, hashText('d' + main.id + staple.id + variant))) {
        if (staple.minutes + side.minutes > room || !pairsWell(staple, main, side) || sharesFood(main, side)) continue;
        if (budgeted && roundedCost(mainCost + stapleCost + costOf(side)) > budget) continue;
        const meal = { staple, main, side, minutes: staple.minutes + main.minutes + side.minutes };
        meal.missing = new Set(groceryItems([meal], 1, stock).map(({ name }) => name)).size;
        candidates.push(meal);
        found += 1;
        forThisStaple += 1;
        if (found >= perMain) break stapleLoop;
        // A one-dish meal has only one "staple", so it gets as many sides as a main dish gets across all its staples.
        if (forThisStaple >= (complete ? perMain : perStaple)) break;
      }
    }
  }
  return candidates;
}

// The meals that keep the main dish and one of the other two dishes and change the remaining one, for the "change the
// staple / change the side" buttons. Each follows the plan's own filters, so the new meal still fits the time limit, the
// budget and the food choices, and it pairs well. `role` is 'staple' or 'side'. A staple of the same kind as the
// current one (bread for bread) is only offered when nothing of another kind fits, since the change is asked for
// when the pairing felt wrong.
function swapChoices(meal, role, filters, prices, period) {
  if (role === 'staple' && meal.staple.id === 'included') return [];
  const { limit, stock, budget = null, budgetBasis = 'all' } = filters;
  const budgeted = budget !== null && budget !== undefined && Boolean(prices);
  const costOf = costTable(prices || {}, budgetBasis === 'extra' ? stock : emptyStock);
  const choices = [];
  for (const dish of dishPools({ ...filters, period })[role]) {
    if (dish.id === meal[role].id || dish.id === 'included') continue;
    const next = { staple: meal.staple, main: meal.main, side: meal.side, [role]: dish };
    next.minutes = next.staple.minutes + next.main.minutes + next.side.minutes;
    if (next.minutes > limit || !pairsWell(next.staple, next.main, next.side) || sharesFood(next.main, next.side)) continue;
    if (budgeted) {
      const parts = [next.staple, next.main, next.side].map(costOf);
      if (parts.includes(null) || roundedCost(parts.reduce((sum, part) => sum + part, 0)) > budget) continue;
    }
    next.missing = new Set(groceryItems([next], 1, stock).map(({ name }) => name)).size;
    choices.push(next);
  }
  if (role !== 'staple') return choices;
  const another = choices.filter((choice) => stapleFamily(choice.staple.id) !== stapleFamily(meal.staple.id));
  return another.length ? another : choices;
}

// The lowest cost of any meal the filters allow (null when there is none), ignoring the budget. It is only used to
// tell the person how low a budget could still work, so it looks for the cheapest valid pairing of each main dish.
function cheapestMealCost(filters, prices) {
  const { limit, stock, budgetBasis = 'all' } = filters;
  const choices = dishPools(filters);
  const costOf = costTable(prices, budgetBasis === 'extra' ? stock : emptyStock);
  const byCost = (list) => list.filter((dish) => costOf(dish) !== null).sort((a, b) => costOf(a) - costOf(b));
  const included = choices.staple.find((dish) => dish.id === 'included');
  const plainStaples = byCost(choices.staple.filter((dish) => dish.id !== 'included'));
  const sides = byCost(choices.side);
  let best = null;
  for (const main of byCost(choices.main)) {
    const complete = completeMeals.has(main.id);
    const staples = complete ? (included ? [included] : []) : plainStaples;
    if (!staples.length || !sides.length) continue;
    const mainCost = costOf(main);
    if (best !== null && roundedCost(mainCost) >= best) break;
    for (const staple of staples) {
      const base = mainCost + costOf(staple);
      if (best !== null && roundedCost(base + costOf(sides[0])) >= best) break;
      const side = sides.find((dish) => main.minutes + staple.minutes + dish.minutes <= limit && pairsWell(staple, main, dish) && !sharesFood(main, dish));
      if (side) {
        const total = roundedCost(base + costOf(side));
        if (best === null || total < best) best = total;
        break;
      }
    }
  }
  return best;
}

// Picks `count` meals. Different main dishes come first; only when the filters leave fewer
// main dishes than days does a main repeat (with a different staple or side), so a week is
// filled instead of silently stopping early. `dayAvoid[day]` lists mains already planned for
// that day in an earlier meal period.
// `usage` counts how often each ingredient is already planned (shared across the meal periods
// of one plan), so a week does not lean on the same vegetable or protein again and again.
// Staples and regional styles are also spread out, and a small repeatable jitter keeps equal choices from always
// falling on the first dish of the catalog (which used to make every meal start with plain rice).
function selectMeals(candidates, count, history, preferFewer, previous = [], dayAvoid = [], usage = new Map()) {
  const selected = [];
  const usedMains = new Map();
  const usedKeys = new Set();
  const usedStaples = new Map();
  const usedFamilies = new Map();
  const usedStyles = new Map();
  const sides = new Set();
  const groups = new Set();
  const recentMains = new Set(history.slice(-14).map((key) => key.split('/')[1]));
  const recentStaples = new Set(history.slice(-8).map((key) => key.split('/')[0]));
  const recentMeals = new Set(history);
  const previousMeals = new Set(previous.map(mealKey));
  const unusedMain = (meal) => !usedMains.has(meal.main.id);
  for (let index = 0; index < count; index += 1) {
    const avoid = dayAvoid[index];
    const score = (meal) => (
      (usedMains.get(meal.main.id) || 0) * 20
      + (groups.has(meal.main.group) ? 6 : 0)
      + (sides.has(meal.side.id) ? 4 : 0)
      + (avoid && avoid.has(meal.main.id) ? 25 : 0)
      + (recentMeals.has(mealKey(meal)) ? 30 : 0)
      + (recentMains.has(meal.main.id) ? (previous.length ? 35 : 7) : 0)
      + (preferFewer ? meal.missing * 5 : 0)
      + 2 * variedIngredients(meal).reduce((sum, name) => sum + (usage.get(name) || 0), 0)
      + (meal.staple.id === 'included' ? 0 : (usedStaples.get(meal.staple.id) || 0) * 5 + (recentStaples.has(meal.staple.id) ? 4 : 0))
      + (usedFamilies.get(stapleFamily(meal.staple.id)) || 0) * 4 + (stapleFamily(meal.staple.id) === 'rice' ? 2 : 0)
      + (cuisineOf(meal.main.id) === 'any' ? 0 : (usedStyles.get(cuisineOf(meal.main.id)) || 0) * 2)
      + (hashText(mealKey(meal) + ':' + history.length + ':' + index) % 1000) / 1000 * 3
    );
    const open = candidates.filter((meal) => !usedKeys.has(mealKey(meal)));
    const fresh = previous.length ? open.filter((meal) => !previousMeals.has(mealKey(meal))) : open;
    const pool = [fresh.filter(unusedMain), open.filter(unusedMain), fresh, open].find((list) => list.length) || [];
    const pick = pool.reduce((best, meal) => !best || score(meal) < score(best) ? meal : best, null);
    if (!pick) break;
    selected.push(pick);
    usedMains.set(pick.main.id, (usedMains.get(pick.main.id) || 0) + 1);
    usedKeys.add(mealKey(pick));
    usedStaples.set(pick.staple.id, (usedStaples.get(pick.staple.id) || 0) + 1);
    usedFamilies.set(stapleFamily(pick.staple.id), (usedFamilies.get(stapleFamily(pick.staple.id)) || 0) + 1);
    usedStyles.set(cuisineOf(pick.main.id), (usedStyles.get(cuisineOf(pick.main.id)) || 0) + 1);
    sides.add(pick.side.id);
    groups.add(pick.main.group);
    for (const name of variedIngredients(pick)) usage.set(name, (usage.get(name) || 0) + 1);
  }
  return selected;
}

// Ingredients that make a meal feel different: the main and side, minus pantry basics and water.
function variedIngredients(meal) {
  if (!meal.varied) {
    meal.varied = [...new Set([...meal.main.ingredients, ...meal.side.ingredients].map(([name]) => name))]
      .filter((name) => name !== '水' && !pantryStaples.includes(name));
  }
  return meal.varied;
}

function repeatedMainCount(meals) {
  return meals.length - new Set(meals.map((meal) => meal.main.id)).size;
}

function planMealPeriods(filters, prices, history, previous = []) {
  const { period, budget, count, preferFewer } = filters;
  const periods = period === 'day' ? Object.keys(mealPeriodLabels) : [period];
  let selectionHistory = history;
  const dayMains = Array.from({ length: count }, () => new Set());
  const usage = new Map();
  return periods.map((period) => {
    const candidates = candidatesFor({ ...filters, period, prices, variant: history.length });
    const earlier = previous.find((group) => group.period === period);
    const previousMeals = earlier ? earlier.meals : [];
    const meals = selectMeals(candidates, count, selectionHistory, preferFewer, previousMeals, dayMains, usage);
    meals.forEach((meal, day) => {
      if (dayMains[day]) dayMains[day].add(meal.main.id);
    });
    selectionHistory = [...selectionHistory, ...meals.map(mealKey)];
    // Only when a budget leaves too few meals does the page need to say how low a budget could still work.
    let minimum = Infinity;
    if (budget !== null && candidates.length < count) {
      const cheapest = cheapestMealCost({ ...filters, period }, prices);
      if (cheapest !== null && cheapest !== undefined) minimum = cheapest;
    }
    return { period, candidates, meals, minimum };
  });
}

// How many meals the current filters could give for one meal period (up to `count`).
function reachableMeals(filters, prices, period, overrides = {}) {
  const next = { ...filters, ...overrides, period, prices };
  return selectMeals(candidatesFor(next), filters.count, [], false).length;
}

// Single changes that would add meals to a period that has none (or too few). Nothing is
// applied automatically: the page offers each as a button, and food exclusions are only
// ever pointed out, never cleared for the user.
function relaxSuggestions(filters, prices, period) {
  const { budget, budgetBasis, stock, limit, noHeat, noShopping, excluded, count } = filters;
  const current = reachableMeals(filters, prices, period);
  if (current >= count) return [];
  const suggestions = [];
  if (budget !== null) {
    const ceiling = 5000;
    const reach = (value) => reachableMeals(filters, prices, period, { budget: value });
    const target = Math.min(count, reach(ceiling));
    // How many meals a budget reaches only grows as the budget rises, so bisect for the lowest whole-yen one.
    const lowestReaching = (needed) => {
      if (needed > target || reach(ceiling) < needed) return undefined;
      let low = budget + 1;
      let high = ceiling;
      while (low < high) {
        const middle = (low + high) >> 1;
        if (reach(middle) >= needed) high = middle;
        else low = middle + 1;
      }
      return low;
    };
    const best = lowestReaching(Math.max(target, current + 1));
    const value = best !== undefined ? best : lowestReaching(current + 1);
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
// Ingredients of the generated part of the catalog are added to their food groups here.
for (const [title, names] of Object.entries(extraFoodGroupMembers)) foodGroupMembers[title].push(...names);
function foodGroupOf(food) {
  if (vegetableIngredients.has(food)) return '野菜・きのこ・いも・海藻';
  return foodGroupTitles.find((title) => (foodGroupMembers[title] || []).includes(food)) || '調味料・その他';
}

// The shopping list follows the same food groups, so it reads like the sections of a store.
function groupedGroceries(items) {
  const groups = [];
  for (const title of foodGroupTitles) {
    const members = items.filter(({ name }) => foodGroupOf(name) === title);
    if (members.length) groups.push([title, members]);
  }
  return groups;
}

function formatQuantity(quantity, unit) {
  const amount = Math.round(quantity * 100) / 100;
  return `${amount}${t(unit, amount)}`;
}
