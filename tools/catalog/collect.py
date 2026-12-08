"""Collects every generated dish and validates it the way the repository tests do."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

from catalog_core import NEW_INGREDIENTS, EXTRA_UNITS, SEASONINGS, COOKED_THROUGH, Dish  # noqa: E402
import catalog_main1 as m1  # noqa: E402
import catalog_main2 as m2  # noqa: E402
import catalog_main3 as m3  # noqa: E402
import catalog_complete1 as c1  # noqa: E402
import catalog_complete1b as c1b  # noqa: E402
import catalog_complete2 as c2  # noqa: E402
import catalog_side as sd  # noqa: E402

FEAST_COST = 300  # a main dish whose own ingredients cost this much per serving or more counts as a feast dish


def all_dishes():
    d = []
    d += m1.stir_fries() + m1.sautes() + m1.grills() + m1.steams() + m1.simmers()
    d += m2.stews() + m2.foils() + m2.patties() + m2.coateds() + m2.rolls()
    d += m3.egg_dishes() + m3.soy_and_dumplings()
    d += c1.fried_rices() + c1.dons()
    d += [c1.stir_don(s) for s in c1.STIR_DON] + [c1.cold_don(s) for s in c1.COLD_DON]
    d += c1b.curries() + c1b.other_rice()
    d += c2.pasta_dishes() + c2.noodle_dishes() + c2.bread_dishes()
    d += sd.salads() + sd.dressed() + sd.sautes() + sd.soups() + sd.pickles() + sd.staples()
    for dish in d:
        dish.id = dish.id.replace('_', '-')
    return d


def validate(dishes, prices, existing_ids, existing_titles, veg_names):
    errors = []
    ids, titles = set(existing_ids), set(existing_titles)
    for d in dishes:
        tag = d.id
        if not re.fullmatch(r'[a-z0-9-]+', d.id):
            errors.append(f'{tag}: bad id')
        if d.id in ids:
            errors.append(f'{tag}: duplicate id')
        ids.add(d.id)
        if d.title in titles:
            errors.append(f'{tag}: duplicate title {d.title}')
        titles.add(d.title)
        for text in (d.title, d.method, d.title_en, d.method_en):
            if "'" in text or '\\' in text or '\n' in text:
                errors.append(f'{tag}: forbidden character in text')
        names = [n for n, _, _ in d.ings]
        for name, qty, unit in d.ings:
            if not (qty > 0):
                errors.append(f'{tag}: bad quantity {name}')
            if name not in prices or unit not in prices[name]:
                errors.append(f'{tag}: no price for {name}/{unit}')
        if len({(n, u) for n, _, u in d.ings}) != len(d.ings):
            errors.append(f'{tag}: repeated ingredient row')
        steps = d.method.replace('油揚げ', '').replace('オリーブ油', '').replace('ポン酢', '')
        for s in SEASONINGS + ['油']:
            listed = s in names or (s == '油' and 'ごま油' in names)
            if s in names and not (s in d.method or (s == '油' and re.search('炒|焼|熱', steps)) or '調味料' in steps):
                errors.append(f'{tag}: lists {s} but the method never uses it')
            if s in steps and not listed:
                if s == '油' and 'オリーブ油' in names and 'オリーブ油' in d.method.replace('ごま油', ''):
                    pass
                errors.append(f'{tag}: method names {s} but it is not listed')
        raw = any(re.search('鶏(?!がら)|豚|牛(?!乳)|ひき肉|生鮭|生たら|生さば|生あじ|ぶり|真鯛|めかじき|えび|いか|ほたて|あさり', n) for n in names) and not any('加熱済み' in n for n in names)
        if raw and not re.search(COOKED_THROUGH, d.method):
            errors.append(f'{tag}: raw protein without a cooked-through step')
        if d.role == 'side':
            grams = sum(q for n, q, u in d.ings if u == 'g' and n in veg_names)
            if grams <= 0:
                errors.append(f'{tag}: side without a measurable vegetable')
        if d.minutes <= 0 and d.role != 'staple':
            errors.append(f'{tag}: bad minutes')
    return errors


def cost_of(d, prices):
    total = 0.0
    for name, qty, unit in d.ings:
        total += qty * prices[name][unit]
    return total


if __name__ == '__main__':
    root = Path(sys.argv[1])
    prices = json.loads((root / 'data' / 'ingredient_prices.json').read_text(encoding='utf-8'))
    for name, (en, unit_prices, kind) in NEW_INGREDIENTS.items():
        prices.setdefault(name, unit_prices)
    for name, units in EXTRA_UNITS.items():
        prices[name].update(units)
    dishes = all_dishes()
    print('total generated:', len(dishes))
    from collections import Counter
    print(Counter(d.role for d in dishes))
    print('complete:', sum(1 for d in dishes if 'complete' in d.flags))
    veg = {n for n, (_, _, k) in NEW_INGREDIENTS.items() if k == 'veg'} | {'長ねぎ'}
    veg |= {'冷凍ブロッコリー', '小松菜', 'にんじん', 'きゅうり', 'キャベツ', 'しめじ', 'トマト', '冷凍ほうれん草', 'そのまま食べられるカット野菜', '玉ねぎ', 'もやし', '白菜', 'かぼちゃ',
            '大根', 'なす', 'ピーマン', 'ニラ', 'えのき', 'レタス', 'ブロッコリー', 'まいたけ', 'しいたけ', 'ミニトマト', 'パプリカ', 'れんこん', 'ごぼう'}
    errs = validate(dishes, prices, [], [], veg)
    print('errors:', len(errs))
    for e in errs[:60]:
        print('  ', e)
    print(Counter(d.cuisine for d in dishes))
