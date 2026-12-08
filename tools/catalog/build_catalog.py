"""Applies the generated dishes to the project: recipes.js (a generated block), unit prices, English texts, photo lists.

Usage: python build_catalog.py <project root>
Running it again replaces the earlier generated block, so the generated dishes can be changed and rebuilt.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import collect  # noqa: E402
from catalog_core import NEW_INGREDIENTS, EXTRA_UNITS  # noqa: E402

BEGIN, END = '// generated:begin', '// generated:end'
FEAST_MAIN, FEAST_COMPLETE = 300, 380

# Cuisine of the hand-written dishes (everything else stays 'any', which pairs with anything).
EXISTING_CUISINE = {
    'yo': ['bread', 'bread-ready', 'cheese-toast', 'oatmeal', 'tomato-yogurt', 'meatball-tomato', 'cabbage-roll-tomato', 'chicken-tomato-stew', 'chicken-milk-stew', 'salmon-cream-stew',
           'tai-acqua', 'salmon-herb', 'pork-hire-herb', 'beef-steak-onion', 'kajiki-tomato', 'shrimp-tomato', 'scallop-saute', 'seafood-saute', 'shrimp-garlic', 'chicken-herb-roast',
           'tofu-tomato-cheese', 'broccoli-garlic', 'tomato-cheese', 'kinoko-marinade', 'pumpkin-yogurt', 'nasu-tomato-marinade', 'avocado-tomato', 'carrot-marinade', 'mushroom-rice',
           'cod-tomato', 'chickpeas', 'egg-spinach', 'hamburg-tofu', 'edamame-rice'],
    'wa': ['miso-wakame', 'miso-cabbage', 'miso-daikon', 'miso-enoki', 'miso-hakusai', 'tonjiru', 'kakitama-tofu', 'kinoko-suimono', 'chawanmushi-full', 'tamago-yaki', 'natto-scallion',
           'kenchin-style', 'chicken-chikuzen', 'saba-miso', 'buri-teriyaki', 'buri-daikon', 'teba-sappari', 'beef-sukiyaki', 'salmon-teriyaki', 'ika-daikon', 'kinpira-gobo', 'renkon-amazu',
           'mackerel-miso', 'abura-komatsuna', 'torisoboro', 'tofu-egg-toji', 'chikuwa-egg', 'daikon-carrot-nimono', 'tofu-wakame', 'natto-tofu', 'natto-omelet', 'salmon-chanchan'],
    'eth': ['chicken-chickpea-spice', 'soy-curry', 'pork-cabbage-curry'],
    'chu': ['nira-tama', 'mince-tofu', 'moyashi-nira-namul'],
}
FOOD_GROUP = {  # kind -> food group title used by the planner
    'staple': '主食・パン・麺', 'protein': '肉・魚・卵', 'soy': '豆腐・大豆・納豆', 'food': '野菜・きのこ・いも・海藻', 'dairy': '乳製品',
}


def q(text):
    assert "'" not in text and '\\' not in text, text
    return "'" + text + "'"


def number(value):
    return str(int(value)) if float(value).is_integer() else str(value)


def tuple_line(d):
    rows = ', '.join(f'[{q(n)}, {number(a)}, {q(u)}]' for n, a, u in d.ings)
    return f'  [{q(d.id)}, {q(d.title)}, {d.minutes}, {q(d.group)}, [{rows}], {q(d.method)}],'


def read(path):
    text = Path(path).read_text(encoding='utf-8')
    newline = '\r\n' if '\r\n' in text else '\n'
    return text.replace('\r\n', '\n'), newline


def write(path, text, newline):
    Path(path).write_bytes(text.replace('\n', newline).encode('utf-8'))


def id_list(ids, indent='  ', width=118):
    lines, line = [], indent
    for i in ids:
        piece = q(i) + ', '
        if len(line) + len(piece) > width:
            lines.append(line.rstrip())
            line = indent
        line += piece
    lines.append(line.rstrip())
    return '\n'.join(lines)


def main(root):
    root = Path(root)
    prices = json.loads((root / 'data' / 'ingredient_prices.json').read_text(encoding='utf-8'))
    for name, (en, units, kind) in NEW_INGREDIENTS.items():
        assert name not in prices or prices[name] == units, name
        prices[name] = units
    for name, units in EXTRA_UNITS.items():
        prices[name].update(units)

    dishes = collect.all_dishes()
    # existing ids and titles come from recipes.js (outside the generated block)
    text, newline = read(root / 'recipes.js')
    if BEGIN in text:
        head, rest = text.split(BEGIN, 1)
        tail = rest.split(END, 1)[1]
        text = head.rstrip('\n') + '\n' + tail.lstrip('\n')
    existing_ids = re.findall(r"^\s+\['([a-z0-9-]+)', '", text, re.M)
    existing_titles = re.findall(r"^\s+\['[a-z0-9-]+', '([^']*)'", text, re.M)
    dropped = [d.id for d in dishes if d.title in existing_titles]
    dishes = [d for d in dishes if d.title not in existing_titles]
    if dropped:
        print('dropped (same name as a hand-written dish):', ', '.join(dropped))
    veg_names = {n for n, (_, _, k) in NEW_INGREDIENTS.items() if k == 'veg'} | {'長ねぎ'}
    m = re.search(r"const vegetableIngredients = new Set\(\[(.*?)\]\);", text, re.S)
    veg_names |= set(re.findall(r"'([^']+)'", m.group(1)))
    errors = collect.validate(dishes, prices, existing_ids, existing_titles, veg_names)
    if errors:
        print('\n'.join(errors[:40]))
        raise SystemExit(f'{len(errors)} validation errors')

    # feast dishes by their own ingredient cost
    feast = []
    for d in dishes:
        if d.role == 'main':
            limit = FEAST_COMPLETE if 'complete' in d.flags else FEAST_MAIN
            if collect.cost_of(d, prices) >= limit:
                feast.append(d.id)
    by_role = {role: [d for d in dishes if d.role == role] for role in ('staple', 'main', 'side')}
    complete_ids = [d.id for d in dishes if 'complete' in d.flags]
    flag_ids = {f: [d.id for d in dishes if f in d.flags] for f in ('lunch', 'breakfast', 'breakfast_only', 'soup', 'noheat', 'western')}
    cuisine = {d.id: d.cuisine for d in dishes if d.cuisine != 'any'}
    # hand-written dishes: judged from their ingredients unless listed above (soy sauce, miso, mirin ... = Japanese; curry
    # powder = Asian; olive oil, butter, ketchup, cheese, milk ... = Western; otherwise neutral)
    for line in re.findall(r"^\s+\['([a-z0-9-]+)', '[^']*', \d+, '[^']*', \[(.*?)\], '", text, re.M):
        dish_id, rows = line
        names = set(re.findall(r"\['([^']+)', [\d.]+, '", rows))
        if names & {'みそ', 'みりん', 'しょうゆ', '乾燥わかめ', '焼きのり', '油揚げ', '納豆', 'ちくわ', '和風だし'}:
            cuisine[dish_id] = 'wa'
        elif names & {'カレー粉'}:
            cuisine[dish_id] = 'eth'
        elif names & {'オリーブ油', 'バター', 'ケチャップ', 'スライスチーズ', '牛乳', '無糖ヨーグルト', 'ホールトマト缶', 'ドライハーブ', '全粒粉パン'}:
            cuisine[dish_id] = 'yo'
    for dish_id in ('udon', 'soba', 'onigiri-ready'):
        cuisine[dish_id] = 'wa'
    for c, ids in EXISTING_CUISINE.items():
        for i in ids:
            assert i in existing_ids, i
            cuisine[i] = c
    extra_groups = {title: [] for title in FOOD_GROUP.values()}
    for name, (en, units, kind) in NEW_INGREDIENTS.items():
        if kind in FOOD_GROUP:
            extra_groups[FOOD_GROUP[kind]].append(name)

    block = [BEGIN + ' (tools/catalog/build_catalog.py builds this block; edit the generator, not the block)']
    block.append("recipes.staple.push(\n  ['included', '主食は主菜に含まれます', 0, '主食', [], '主菜にご飯・麺・パンが含まれます。'],")
    block.append('\n'.join(tuple_line(d) for d in by_role['staple']) + '\n);')
    block.append('recipes.main.push(\n' + '\n'.join(tuple_line(d) for d in by_role['main']) + '\n);')
    block.append('recipes.side.push(\n' + '\n'.join(tuple_line(d) for d in by_role['side']) + '\n);')
    block.append('// Dishes that already include the starch (rice, noodles or bread): they are planned with no separate staple.\n'
                 'const completeMeals = new Set([\n' + id_list(complete_ids) + '\n]);')
    block.append('// Regional style of each dish (wa, yo, chu, kr, eth); dishes not listed are neutral ("any") and pair with anything.\n'
                 'const dishCuisine = {\n' + '\n'.join(f'  {q(i)}: {q(c)},' for i, c in sorted(cuisine.items())) + '\n};')
    block.append('const extraFoodGroupMembers = {\n' + '\n'.join(f'  {q(t)}: [{", ".join(q(n) for n in names)}],' for t, names in extra_groups.items()) + '\n};')
    adds = [('lunchMains', flag_ids['lunch']), ('breakfastMains', flag_ids['breakfast']), ('breakfastOnlyRecipes', flag_ids['breakfast_only']),
            ('soupDishes', flag_ids['soup']), ('noHeatRecipes', flag_ids['noheat'] + ['included']), ('westernStaples', flag_ids['western']),
            ('feastRecipes', feast)]
    for name, ids in adds:
        block.append(f'for (const id of [\n{id_list(ids)}\n]) {name}.add(id);')
    block.append(END)
    marker = '\nfor (const role of Object.keys(recipes)) {'
    assert marker in text
    text = text.replace(marker, '\n' + '\n'.join(block) + '\n' + marker, 1)
    # new vegetables count as side-dish vegetables
    new_veg = sorted(n for n, (_, _, k) in NEW_INGREDIENTS.items() if k == 'veg')
    if '長ねぎ' not in m.group(1):
        new_veg = ['長ねぎ'] + new_veg
    mm = re.search(r"(const vegetableIngredients = new Set\(\[)(.*?)(\]\);)", text, re.S)
    inner = mm.group(2)
    have = set(re.findall(r"'([^']+)'", inner))
    extra = [v for v in new_veg if v not in have]
    if extra:
        text = text[:mm.end(2)].rstrip() + (' ' if not inner.rstrip().endswith(',') else ' ') + ', '.join(q(v) for v in extra) + ',\n' + text[mm.end(2):]
    write(root / 'recipes.js', text, newline)

    # unit prices
    keys = sorted(prices)
    lines = [f'  "{name}": {{{", ".join(f"""\"{u}\": {number(v)}""" for u, v in prices[name].items())}}}' for name in keys]
    path = root / 'data' / 'ingredient_prices.json'
    original = path.read_bytes().decode('utf-8')
    nl = '\r\n' if '\r\n' in original else '\n'
    path.write_bytes(('{' + nl + (',' + nl).join(lines) + nl + '}' + (nl if original.endswith('\n') else '')).encode('utf-8'))
    json.loads(path.read_text(encoding='utf-8'))

    # English texts
    text, newline = read(root / 'i18n.js')
    if BEGIN in text:
        head, rest = text.split(BEGIN, 1)
        tail = rest.split(END, 1)[1]
        text = head.rstrip('\n') + '\n' + tail.lstrip('\n')
    en_lines = [BEGIN + ' (tools/catalog/build_catalog.py)', 'Object.assign(englishDishes, {',
                '  "included": ["Starch is part of the main dish", "The rice, noodles or bread is included in the main dish."],']
    en_lines += [f'  {json.dumps(d.id)}: [{json.dumps(d.title_en, ensure_ascii=False)},{json.dumps(d.method_en, ensure_ascii=False)}],' for d in dishes]
    en_lines += ['});', 'Object.assign(englishText, {']
    en_lines += [f'  {json.dumps(n, ensure_ascii=False)}: {json.dumps(en, ensure_ascii=False)},' for n, (en, _, _) in NEW_INGREDIENTS.items()]
    en_lines += ['});', END]
    marker = '\nfunction dishCopy('
    assert marker in text
    # ingredient names that an earlier build or hand edit already defined stay as they are
    block_text = '\n'.join(en_lines)
    text = text.replace(marker, '\n' + block_text + '\n' + marker, 1)
    write(root / 'i18n.js', text, newline)

    # photo lists
    ids = [d.id for d in dishes]
    (root / 'tests' / 'awaiting_photos.txt').write_text('\n'.join(ids) + '\n', encoding='utf-8', newline='\n')
    print('generated', len(dishes), 'dishes;', len(complete_ids), 'complete;', len(feast), 'feast mains')
    from collections import Counter
    print(Counter(d.role for d in dishes), 'cuisine', Counter(d.cuisine for d in dishes))
    return dishes


if __name__ == '__main__':
    main(sys.argv[1])
