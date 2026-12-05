const mealRoles = ['staple', 'main', 'side'];
const mealLabels = { staple: '主食', main: '主菜', side: '副菜' };
const mealPeriodLabels = { breakfast: '朝食', lunch: '昼食', dinner: '夕食' };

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
  return estimateCost(groceries([meal], 1, stock), prices);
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

function groceries(meals, people, stock = emptyStock) {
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
  return [...list.values()].sort((a, b) => a.name.localeCompare(b.name, 'ja'));
}

function candidatesFor({ limit, stock, excluded, noShopping, noHeat, period = 'dinner' }) {
  const choices = Object.fromEntries(mealRoles.map((role) => [role, recipes[role].filter((dish) =>
    (!noHeat || noHeatRecipes.has(dish.id)) &&
    (noHeat || dish.id !== 'bread-ready') &&
    (period !== 'dinner' || !daytimeOnlyRecipes.has(dish.id)) &&
    (period !== 'breakfast' || dish.id !== 'udon') &&
    (role !== 'main' || period === 'dinner' || (period === 'breakfast' ? breakfastMains : lunchMains).has(dish.id)) &&
    dish.ingredients.every(([name]) => !excluded.has(name) && (!noShopping || stock.has(name))),
  )]));
  const candidates = [];
  for (const staple of choices.staple) {
    for (const main of choices.main) {
      for (const side of choices.side) {
        const minutes = staple.minutes + main.minutes + side.minutes;
        if (minutes > limit) continue;
        const mainIngredients = new Set(main.ingredients.map(([name]) => name));
        const repeatsVegetable = side.ingredients.some(([name]) =>
          mainIngredients.has(name) && !pantryStaples.includes(name),
        );
        if (repeatsVegetable) continue;
        const meal = { staple, main, side, minutes };
        meal.missing = new Set(groceries([meal], 1, stock).map(({ name }) => name)).size;
        candidates.push(meal);
      }
    }
  }
  return candidates;
}

function selectMeals(candidates, count, history, preferFewer, previous = []) {
  const selected = [];
  const usedMains = new Set();
  const sides = new Set();
  const groups = new Set();
  const recentMains = new Set(history.slice(-14).map((key) => key.split('/')[1]));
  const recentMeals = new Set(history);
  const previousMeals = new Set(previous.map(mealKey));
  for (let index = 0; index < count; index += 1) {
    const score = (meal) => (
      (groups.has(meal.main.group) ? 6 : 0)
      + (sides.has(meal.side.id) ? 4 : 0)
      + (recentMeals.has(mealKey(meal)) ? 30 : 0)
      + (recentMains.has(meal.main.id) ? (previous.length ? 35 : 7) : 0)
      + (preferFewer ? meal.missing * 5 : 0)
    );
    const remaining = candidates.filter((meal) => !usedMains.has(meal.main.id));
    const newChoices = previous.length ? remaining.filter((meal) => !previousMeals.has(mealKey(meal))) : remaining;
    const pick = (newChoices.length ? newChoices : remaining)
      .reduce((best, meal) => !best || score(meal) < score(best) ? meal : best, null);
    if (!pick) break;
    selected.push(pick);
    usedMains.add(pick.main.id);
    sides.add(pick.side.id);
    groups.add(pick.main.group);
  }
  return selected;
}

function planMealPeriods(filters, prices, history, previous = []) {
  const { period, stock, budget, budgetBasis, count, preferFewer } = filters;
  const periods = period === 'day' ? Object.keys(mealPeriodLabels) : [period];
  let selectionHistory = history;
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
    const meals = selectMeals(candidates, count, selectionHistory, preferFewer, previousMeals);
    selectionHistory = [...selectionHistory, ...meals.map(mealKey)];
    return { period, candidates, meals, minimum };
  });
}

function formatQuantity(quantity, unit) {
  return `${Math.round(quantity * 100) / 100}${t(unit)}`;
}
