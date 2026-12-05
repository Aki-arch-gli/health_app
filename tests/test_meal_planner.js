const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.join(__dirname, '..');
const context = vm.createContext({
  prices: JSON.parse(fs.readFileSync(path.join(root, 'data', 'ingredient_prices.json'), 'utf8')),
});
for (const file of ['recipes.js', 'planner.js']) {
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
