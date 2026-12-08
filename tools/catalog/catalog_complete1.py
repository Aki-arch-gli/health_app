"""One-plate dishes that include the starch (the planner pairs them with 'no separate staple'): fried rice, rice bowls, curry, rice dishes."""
from catalog_core import Dish
from catalog_parts import PROT, VEG, fry_clause, cooked_phrase
from catalog_main1 import tidy, cap, group_of, OIL_EN

RICE_TYPES = ['ご飯', 'もち麦ご飯', '玄米ご飯', '雑穀ご飯']
RICE_EN = {'ご飯': 'rice', 'もち麦ご飯': 'barley rice', '玄米ご飯': 'brown rice', '雑穀ご飯': 'multigrain rice'}
RICE_TITLE = {'ご飯': '', 'もち麦ご飯': 'もち麦', '玄米ご飯': '玄米', '雑穀ご飯': '雑穀'}
WARM_RICE = '冷蔵・冷凍のご飯は中心まで十分に温めておく。'
WARM_RICE_EN = 'Reheat chilled or frozen rice thoroughly.'


def complete(d):
    d.flags |= {'complete'}
    return d


# ------------------------------------------------------------------ fried rice
# topping: (ingredients, prep ja, prep en, cook clause ja, cook clause en, title word, title en, group, raw)
FR_TOP = {
    'egg': ([], '', '', '', '', '卵', 'egg', '卵'),
    'ham': ([('ハム', 25, 'g')], 'ハムを角切りにする。', 'Dice the ham.', 'ハムを加えて炒め、', 'Add the ham and stir-fry, then ', 'ハム', 'ham', '肉'),
    'shrimp': ([('むきえび', 50, 'g')], 'えびの水気を拭く。', 'Pat the shrimp dry.', 'えびを炒め、色が変わり中心まで火が通ったら', 'Stir-fry the shrimp until they change color and are cooked through to the center, then ', 'えび', 'shrimp', '魚'),
    'sasami': ([('鶏ささみ', 60, 'g')], '鶏ささみの筋を取り、1cm角に切る。', 'Remove the tendon from the chicken tenderloin and dice it into 1 cm cubes.', '鶏肉を炒め、色が変わり中心まで火が通ったら', 'Stir-fry the chicken until it changes color and is cooked through to the center, then ', '鶏ささみ', 'chicken', '肉'),
    'pork': ([('豚こま肉', 60, 'g')], '豚肉を細かく切る。', 'Chop the pork finely.', '豚肉を炒め、色が変わり中心まで火が通ったら', 'Stir-fry the pork until it changes color and is cooked through to the center, then ', '豚肉', 'pork', '肉'),
    'tuna': ([('ツナ水煮缶', 40, 'g')], 'ツナの汁気を切る。', 'Drain the tuna.', 'ツナを加えて炒め、', 'Add the tuna and stir-fry, then ', 'ツナ', 'tuna', '魚'),
    'mince': ([('鶏ひき肉', 60, 'g')], '', '', '鶏ひき肉をほぐしながら炒め、色が変わり火が通ったら', 'Stir-fry the ground chicken, breaking it up, until it changes color and is cooked through, then ', '鶏ひき肉', 'ground chicken', '肉'),
    'kani': ([('かに風味かまぼこ', 40, 'g')], 'かに風味かまぼこをほぐす。', 'Shred the imitation crab.', 'かに風味かまぼこを加えて炒め、', 'Add the imitation crab and stir-fry, then ', 'かに風味かまぼこ', 'imitation crab', '魚'),
    'bacon': ([('ベーコン', 20, 'g')], 'ベーコンを細切りにする。', 'Cut the bacon into strips.', 'ベーコンを炒めて火を通し、', 'Stir-fry the bacon until cooked through, then ', 'ベーコン', 'bacon', '肉'),
    'shirasu': ([('しらす', 10, 'g')], '', '', 'しらすを加えてさっと炒め、', 'Add the baby sardines and stir-fry briefly, then ', 'しらす', 'baby sardine', '魚'),
}
FR_VEG = {
    'negi': ([('長ねぎ', 20, 'g')], '長ねぎをみじん切りにする。', 'Mince the leek.', '長ねぎ', 'leek'),
    'cab': ([('キャベツ', 50, 'g')], 'キャベツを細かく刻む。', 'Chop the cabbage finely.', 'キャベツ', 'cabbage'),
    'carrot': ([('にんじん', 20, 'g'), ('玉ねぎ', 30, 'g')], 'にんじんと玉ねぎをみじん切りにする。', 'Mince the carrot and onion.', '野菜', 'vegetable'),
    'nira': ([('ニラ', 30, 'g')], 'ニラを小口切りにする。', 'Slice the garlic chives.', 'ニラ', 'garlic chive'),
    'pep': ([('ピーマン', 30, 'g'), ('玉ねぎ', 30, 'g')], 'ピーマンと玉ねぎをみじん切りにする。', 'Mince the green pepper and onion.', 'ピーマン', 'green pepper'),
    'kinoko': ([('しめじ', 30, 'g'), ('長ねぎ', 15, 'g')], 'しめじの石づきを取って刻み、長ねぎをみじん切りにする。', 'Trim and chop the shimeji and mince the leek.', 'きのこ', 'mushroom'),
    'broc': ([('ブロッコリー', 40, 'g')], 'ブロッコリーを粗みじん切りにする。', 'Chop the broccoli coarsely.', 'ブロッコリー', 'broccoli'),
    'spi': ([('ほうれん草', 40, 'g')], 'ほうれん草を細かく刻む。', 'Chop the spinach finely.', 'ほうれん草', 'spinach'),
    'corn': ([('とうもろこし缶', 30, 'g'), ('玉ねぎ', 30, 'g')], 'コーンの汁気を切り、玉ねぎをみじん切りにする。', 'Drain the corn and mince the onion.', 'コーン', 'corn'),
    'moyashi': ([('もやし', 50, 'g'), ('ニラ', 15, 'g')], 'もやしを洗って水気を切り、ニラを小口切りにする。', 'Wash and drain the bean sprouts and slice the garlic chives.', 'もやし', 'bean sprout'),
    'tomato': ([('トマト', 60, 'g'), ('玉ねぎ', 20, 'g')], 'トマトを角切り、玉ねぎをみじん切りにする。', 'Dice the tomato and mince the onion.', 'トマト', 'tomato'),
    'cauli': ([('カリフラワー', 40, 'g')], 'カリフラワーを粗みじん切りにする。', 'Chop the cauliflower coarsely.', 'カリフラワー', 'cauliflower'),
}
FR_SEAS = {
    'shoyu': ('しょうゆ', [('しょうゆ', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], 'しょうゆ、塩、こしょうで味を調える', 'Season with the soy sauce, salt and pepper', 'chu', 'ごま油'),
    'gara': ('中華風', [('鶏がらスープの素', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], '鶏がらスープの素、塩、こしょうで味を調える', 'Season with the stock granules, salt and pepper', 'chu', 'ごま油'),
    'oyster': ('オイスター', [('オイスターソース', 1, '小さじ'), ('しょうゆ', 0.5, '小さじ'), ('こしょう', 1, '振り')], 'オイスターソース、しょうゆ、こしょうで味を調える', 'Season with the oyster sauce, soy sauce and pepper', 'chu', 'ごま油'),
    'garlic': ('ガーリック', [('にんにく', 2, 'g'), ('しょうゆ', 1, '小さじ'), ('こしょう', 1, '振り')], 'すりおろしたにんにく、しょうゆ、こしょうで味を調える', 'Season with the grated garlic, soy sauce and pepper', 'chu', '油'),
    'curry': ('カレー', [('カレー粉', 1, '小さじ'), ('塩', 0.4, 'g')], 'カレー粉と塩で味を調える', 'Season with the curry powder and salt', 'eth', '油'),
    'butter': ('バターしょうゆ', [('バター', 5, 'g'), ('しょうゆ', 1, '小さじ'), ('こしょう', 1, '振り')], 'バター、しょうゆ、こしょうで味を調える', 'Season with the butter, soy sauce and pepper', 'yo', '油'),
    'kimchi': ('キムチ', [('キムチ', 40, 'g'), ('しょうゆ', 0.5, '小さじ')], '刻んだキムチとしょうゆで味を調える', 'Season with chopped kimchi and the soy sauce', 'kr', 'ごま油'),
    'ume': ('梅しらす', [('梅干し', 1, '個'), ('しらす', 8, 'g'), ('しょうゆ', 0.5, '小さじ')], '種を除いてたたいた梅干し、しらす、しょうゆで味を調える', 'Season with mashed pickled plum (stone removed), baby sardines and soy sauce', 'wa', 'ごま油'),
    'ketchup': ('ケチャップ', [('ケチャップ', 1.5, '大さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], 'ケチャップ、塩、こしょうで味を調える', 'Season with the ketchup, salt and pepper', 'yo', '油'),
}
# (topping, vegetable, seasoning, rice index)
FRIED_RICE = [
    ('egg', 'negi', 'gara', 0), ('egg', 'nira', 'shoyu', 0), ('egg', 'carrot', 'shoyu', 1), ('egg', 'kinoko', 'butter', 0),
    ('ham', 'carrot', 'shoyu', 0), ('ham', 'pep', 'ketchup', 0), ('ham', 'negi', 'gara', 2), ('ham', 'corn', 'butter', 0),
    ('shrimp', 'negi', 'gara', 0), ('shrimp', 'broc', 'garlic', 1), ('shrimp', 'nira', 'oyster', 0), ('shrimp', 'cab', 'gara', 3),
    ('sasami', 'broc', 'garlic', 1), ('sasami', 'kinoko', 'shoyu', 2), ('sasami', 'spi', 'gara', 0), ('sasami', 'pep', 'curry', 3),
    ('pork', 'cab', 'oyster', 0), ('pork', 'nira', 'kimchi', 0), ('pork', 'moyashi', 'gara', 1), ('pork', 'tomato', 'garlic', 0),
    ('tuna', 'negi', 'shoyu', 2), ('tuna', 'carrot', 'curry', 0), ('tuna', 'spi', 'butter', 3), ('tuna', 'tomato', 'garlic', 1),
    ('mince', 'pep', 'curry', 1), ('mince', 'moyashi', 'oyster', 0), ('mince', 'kinoko', 'garlic', 2), ('mince', 'cauli', 'gara', 0),
    ('kani', 'negi', 'gara', 0), ('kani', 'spi', 'shoyu', 1), ('bacon', 'broc', 'garlic', 0), ('bacon', 'corn', 'butter', 2),
    ('shirasu', 'nira', 'ume', 0), ('shirasu', 'negi', 'shoyu', 3), ('egg', 'tomato', 'garlic', 0), ('ham', 'broc', 'butter', 1),
]


def fried_rice(top, veg, seas, ri):
    t = FR_TOP[top]
    v = FR_VEG[veg]
    stag, sings, sstep, sstep_en, cuisine, oil = FR_SEAS[seas]
    rice = RICE_TYPES[ri]
    ings = [(rice, 150, 'g'), ('卵', 1, '個')] + t[0] + v[0] + [(oil, 1, '小さじ')] + sings
    prep = t[1] + v[1]
    prep_en = (t[2] + ' ' + v[2]).strip()
    cook = t[3]
    method = (prep + '冷蔵・冷凍のご飯は中心まで十分に温めておく。卵を溶く。' + f'{oil}を熱したフライパンで{cook}{v[3]}を加えて炒める。'
              + 'ご飯を加え、ほぐしながらパラッとするまで炒める。溶き卵を回し入れて、卵に火が通るまで炒め、' + sstep + '。')
    method_en = (prep_en + ' ' + WARM_RICE_EN + ' Beat the egg. ' + f'Heat the {OIL_EN[oil]} in a frying pan. ' + t[4] + f'add the {v[4]} and stir-fry. '
                 + 'Add the rice and stir-fry, breaking it up, until fluffy. Pour in the egg and stir-fry until it is cooked, then ' + sstep_en[0].lower() + sstep_en[1:] + '.')
    method_en = method_en.replace('  ', ' ')
    group = t[7]
    title = f"{RICE_TITLE[rice]}{t[5]}と{v[3]}の{stag}チャーハン" if top != 'egg' else f"{RICE_TITLE[rice]}{v[3]}と卵の{stag}チャーハン"
    title_en = (f"{cap(RICE_EN[rice])} fried rice with {t[6]} and {v[4]}, {sstep_en.split(' with ')[0].replace('Season', 'seasoned').lower()}"
                if False else f"{cap(RICE_EN[rice]) if rice != 'ご飯' else 'Fried rice'}{' fried rice' if rice != 'ご飯' else ''} with {t[6] + ' and ' if top != 'egg' else 'egg and '}{v[4]} ({stag_en(seas)})")
    d = Dish('main', f'friedrice-{top}-{veg}-{seas}-{ri}', title, 10, group, tidy(ings), method, title_en, method_en, cuisine)
    d.flags |= {'lunch'}
    return complete(d)


SEAS_EN = {'shoyu': 'soy sauce', 'gara': 'Chinese style', 'oyster': 'oyster sauce', 'garlic': 'garlic', 'curry': 'curry', 'butter': 'butter and soy sauce',
           'kimchi': 'kimchi', 'ume': 'pickled plum and baby sardines', 'ketchup': 'ketchup'}


def stag_en(seas):
    return SEAS_EN[seas]


def fried_rices():
    return [fried_rice(*c) for c in FRIED_RICE]


# ------------------------------------------------------------------ simmered bowls (donburi)
DON_SAUCE = [('和風だし', 0.5, '小さじ'), ('しょうゆ', 1.5, '小さじ'), ('みりん', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('水', 100, 'mL')]
# (id, title, title_en, protein ings, veg ings, prep ja, prep en, protein ja, protein en, egg count, raw, group)
DONS = [
    ('oyako', '親子丼', 'Chicken and egg rice bowl', [('鶏もも肉', 70, 'g')], [('玉ねぎ', 50, 'g')], '鶏肉を一口大に切り、玉ねぎを薄切りにする。', 'Cut the chicken into bite-size pieces and slice the onion thinly.', '鶏肉', 'chicken', 2, True, '肉'),
    ('gyu', '牛丼', 'Beef rice bowl', [('牛もも肉', 70, 'g')], [('玉ねぎ', 60, 'g'), ('しょうが', 3, 'g')], '牛肉を食べやすく切り、玉ねぎを薄切り、しょうがをせん切りにする。', 'Cut the beef into bite-size pieces, slice the onion thinly and shred the ginger.', '牛肉', 'beef', 0, True, '肉'),
    ('buta', '豚丼', 'Pork rice bowl', [('豚ロース薄切り肉', 70, 'g')], [('玉ねぎ', 50, 'g')], '豚肉を食べやすく切り、玉ねぎを薄切りにする。', 'Cut the pork into bite-size pieces and slice the onion thinly.', '豚肉', 'pork', 0, True, '肉'),
    ('tanin', '他人丼', 'Pork and egg rice bowl', [('豚こま肉', 60, 'g')], [('玉ねぎ', 50, 'g')], '豚肉を食べやすく切り、玉ねぎを薄切りにする。', 'Cut the pork into bite-size pieces and slice the onion thinly.', '豚肉', 'pork', 2, True, '肉'),
    ('sasami', '鶏ささみと長ねぎの卵とじ丼', 'Chicken tenderloin and leek egg rice bowl', [('鶏ささみ', 70, 'g')], [('長ねぎ', 30, 'g')], '鶏ささみの筋を取って薄いそぎ切りにし、長ねぎを斜め切りにする。', 'Remove the tendon from the chicken, slice it thinly, and slice the leek diagonally.', '鶏肉', 'chicken', 1, True, '肉'),
    ('atsuage', '厚揚げの卵とじ丼', 'Thick fried tofu and egg rice bowl', [('厚揚げ', 100, 'g')], [('玉ねぎ', 40, 'g')], '厚揚げを一口大に切り、玉ねぎを薄切りにする。', 'Cut the thick fried tofu into bite-size pieces and slice the onion thinly.', '厚揚げ', 'thick fried tofu', 1, False, '豆'),
    ('tofu', '豆腐の卵とじ丼', 'Tofu and egg rice bowl', [('木綿豆腐', 100, 'g')], [('長ねぎ', 20, 'g')], '豆腐を食べやすく切り、長ねぎを小口切りにする。', 'Cut the tofu into pieces and slice the leek.', '豆腐', 'tofu', 1, False, '豆'),
    ('ebi', 'えび玉丼', 'Shrimp and egg rice bowl', [('むきえび', 50, 'g')], [('玉ねぎ', 40, 'g')], 'えびの水気を拭き、玉ねぎを薄切りにする。', 'Pat the shrimp dry and slice the onion thinly.', 'えび', 'shrimp', 2, True, '魚'),
    ('kakitama', 'かき玉丼', 'Egg drop rice bowl', [], [('長ねぎ', 30, 'g'), ('しいたけ', 20, 'g')], 'しいたけを薄切り、長ねぎを小口切りにする。', 'Slice the shiitake and the leek.', '', '', 2, False, '卵'),
    ('tuna', 'ツナの卵とじ丼', 'Tuna and egg rice bowl', [('ツナ水煮缶', 50, 'g')], [('玉ねぎ', 40, 'g')], 'ツナの汁気を切り、玉ねぎを薄切りにする。', 'Drain the tuna and slice the onion thinly.', 'ツナ', 'tuna', 2, False, '魚'),
    ('chikuwa', 'ちくわの卵とじ丼', 'Chikuwa and egg rice bowl', [('ちくわ', 40, 'g')], [('玉ねぎ', 40, 'g')], 'ちくわを斜め切り、玉ねぎを薄切りにする。', 'Slice the chikuwa diagonally and the onion thinly.', 'ちくわ', 'chikuwa', 2, False, '魚'),
    ('kani', 'かに風味かまぼこの卵とじ丼', 'Imitation crab and egg rice bowl', [('かに風味かまぼこ', 40, 'g')], [('長ねぎ', 20, 'g')], 'かに風味かまぼこをほぐし、長ねぎを小口切りにする。', 'Shred the imitation crab and slice the leek.', 'かに風味かまぼこ', 'imitation crab', 2, False, '魚'),
    ('sukiyaki', '牛肉と豆腐のすき焼き丼', 'Sukiyaki-style beef and tofu rice bowl', [('牛もも肉', 60, 'g'), ('木綿豆腐', 60, 'g')], [('長ねぎ', 30, 'g'), ('白菜', 50, 'g')], '牛肉を食べやすく切り、豆腐を切り、長ねぎを斜め切り、白菜をざく切りにする。', 'Cut the beef and tofu into pieces, slice the leek diagonally and chop the Chinese cabbage.', '牛肉', 'beef', 0, True, '肉'),
    ('buta-negi', '豚と長ねぎの煮丼', 'Pork and leek simmered rice bowl', [('豚こま肉', 70, 'g')], [('長ねぎ', 40, 'g')], '豚肉を食べやすく切り、長ねぎを斜め切りにする。', 'Cut the pork into bite-size pieces and slice the leek diagonally.', '豚肉', 'pork', 0, True, '肉'),
    ('saba', 'さば缶と玉ねぎの卵とじ丼', 'Canned mackerel and egg rice bowl', [('さば水煮缶', 80, 'g')], [('玉ねぎ', 40, 'g')], 'さばの汁気を軽く切り、玉ねぎを薄切りにする。', 'Lightly drain the mackerel and slice the onion thinly.', 'さば', 'mackerel', 1, False, '魚'),
]


def don(spec, rice='ご飯'):
    id_, title, title_en, prot, veg, prep, prep_en, pja, pen, eggs, raw, group = spec
    ings = [(rice, 150, 'g')] + prot + veg + ([('卵', eggs, '個')] if eggs else []) + DON_SAUCE
    done = '中心まで火が通る' if raw else '温まる'
    done_en = 'cooked through to the center' if raw else 'heated through'
    vnames = '、'.join(n for n, _, _ in veg)
    method = (WARM_RICE + prep + '鍋に水、和風だし、しょうゆ、みりん、砂糖を入れて煮立て、' + f'{vnames}を加えてやわらかくなるまで煮る。'
              + (f'{pja}を加え、{done}まで煮る。' if pja else '') + ('溶き卵を回し入れ、卵に火が通ったら火を止める。' if eggs else '')
              + '温かいご飯にのせる。')
    method_en = (WARM_RICE_EN + ' ' + prep_en + ' Bring the water, dashi granules, soy sauce, mirin and sugar to a boil, add the vegetables and simmer until tender. '
                 + (f'Add the {pen} and simmer until {done_en}. ' if pja else '') + ('Pour in the beaten egg in a circle and turn off the heat once the egg is cooked. ' if eggs else '')
                 + 'Serve over warm rice.')
    d = Dish('main', f'don-{id_}', title, 14, group, tidy(ings), method, title_en, method_en, 'wa')
    d.flags |= {'lunch'}
    return complete(d)


def dons():
    return [don(s) for s in DONS]


# ------------------------------------------------------------------ bowls cooked in a pan with a Chinese or Korean flavor, and cold toppings
STIR_DON = [
    # id, title, en, ingredient list (besides rice), method ja (after "ご飯は温めておく"), en, cuisine, group, extra flags
    ('chuka-pork', '豚肉と白菜の中華丼', 'Chinese-style pork and cabbage rice bowl',
     [('豚こま肉', 60, 'g'), ('白菜', 100, 'g'), ('にんじん', 20, 'g'), ('ごま油', 1, '小さじ'), ('鶏がらスープの素', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('酒', 1, '小さじ'), ('片栗粉', 1, '小さじ'), ('水', 100, 'mL')],
     '豚肉を食べやすく切り、白菜をざく切り、にんじんを短冊切りにする。ごま油を熱したフライパンで豚肉を炒め、色が変わり中心まで火が通ったら、にんじんと白菜を加えて炒める。水、鶏がらスープの素、しょうゆ、酒を加え、野菜がやわらかくなるまで煮る。水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）でとろみをつけ、ご飯にかける。',
     'Cut the pork into bite-size pieces, chop the Chinese cabbage and cut the carrot into strips. Stir-fry the pork in hot sesame oil until it changes color and is cooked through to the center, then add the carrot and cabbage and stir-fry. Add the water, stock granules, soy sauce and sake and simmer until the vegetables are tender. Thicken with potato starch mixed with an equal amount of water and pour over the rice.',
     'chu', '肉'),
    ('chuka-shrimp', 'えびとチンゲン菜の中華丼', 'Chinese-style shrimp and bok choy rice bowl',
     [('むきえび', 60, 'g'), ('チンゲン菜', 80, 'g'), ('しいたけ', 30, 'g'), ('ごま油', 1, '小さじ'), ('鶏がらスープの素', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('酒', 1, '小さじ'), ('片栗粉', 1, '小さじ'), ('水', 100, 'mL')],
     'えびの水気を拭き、チンゲン菜をざく切り、しいたけを薄切りにする。ごま油を熱したフライパンでしいたけとチンゲン菜を炒め、水、鶏がらスープの素、しょうゆ、酒を加える。えびを加え、色が変わり中心まで火が通るまで煮る。水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）でとろみをつけ、ご飯にかける。',
     'Pat the shrimp dry, chop the bok choy and slice the shiitake. Stir-fry the shiitake and bok choy in hot sesame oil, then add the water, stock granules, soy sauce and sake. Add the shrimp and simmer until they change color and are cooked through to the center. Thicken with potato starch mixed with an equal amount of water and pour over the rice.',
     'chu', '魚'),
    ('chuka-chicken', '鶏肉ときのこの中華丼', 'Chinese-style chicken and mushroom rice bowl',
     [('鶏むね肉', 70, 'g'), ('しめじ', 40, 'g'), ('白菜', 80, 'g'), ('ごま油', 1, '小さじ'), ('鶏がらスープの素', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('酒', 1, '小さじ'), ('片栗粉', 1, '小さじ'), ('水', 100, 'mL')],
     '鶏肉を一口大のそぎ切りにし、しめじをほぐし、白菜をざく切りにする。ごま油を熱したフライパンで鶏肉を炒め、色が変わり中心まで火が通ったら、しめじと白菜を加えて炒める。水、鶏がらスープの素、しょうゆ、酒を加えて煮る。水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）でとろみをつけ、ご飯にかける。',
     'Cut the chicken into bite-size slices, separate the shimeji and chop the Chinese cabbage. Stir-fry the chicken in hot sesame oil until it changes color and is cooked through to the center, then add the shimeji and cabbage and stir-fry. Add the water, stock granules, soy sauce and sake and simmer. Thicken with potato starch mixed with an equal amount of water and pour over the rice.',
     'chu', '肉'),
    ('tenshin', '天津飯', 'Tenshin-han (crab omelet rice with sauce)',
     [('卵', 2, '個'), ('かに風味かまぼこ', 30, 'g'), ('長ねぎ', 15, 'g'), ('ごま油', 1, '小さじ'), ('鶏がらスープの素', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('酢', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('片栗粉', 1, '小さじ'), ('水', 80, 'mL')],
     'かに風味かまぼこをほぐし、長ねぎをみじん切りにする。卵を溶き、かに風味かまぼこと長ねぎを混ぜる。ごま油を熱したフライパンに流し入れ、半熟状に火を通して、卵に火が通ったらご飯にのせる。小鍋に水、鶏がらスープの素、しょうゆ、酢、砂糖を入れて煮立て、水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）でとろみをつけ、かける。',
     'Shred the imitation crab and mince the leek. Beat the eggs and mix in the crab and leek. Pour into a hot, oiled frying pan with sesame oil, cook until set, and slide it onto the rice. In a small pot, bring the water, stock granules, soy sauce, vinegar and sugar to a boil, thicken with potato starch mixed with an equal amount of water, and pour it over.',
     'chu', '卵'),
    ('mabo-don', '麻婆豆腐丼（辛さ控えめ）', 'Mild mapo tofu rice bowl',
     [('豚ひき肉', 50, 'g'), ('木綿豆腐', 120, 'g'), ('長ねぎ', 20, 'g'), ('ごま油', 1, '小さじ'), ('豆板醤', 0.5, '小さじ'), ('みそ', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('鶏がらスープの素', 0.5, '小さじ'), ('片栗粉', 1, '小さじ'), ('水', 80, 'mL')],
     '豆腐の水気を切って2cm角に切り、長ねぎをみじん切りにする。ごま油を熱したフライパンでひき肉をほぐしながら炒め、色が変わり火が通ったら、長ねぎと豆板醤、みそを加えて炒める。水、砂糖、鶏がらスープの素を加え、豆腐を入れて温める。水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）でとろみをつけ、ご飯にかける。',
     'Drain the tofu and cut it into 2 cm cubes and mince the leek. Stir-fry the ground pork in hot sesame oil, breaking it up, until it changes color and is cooked through, then add the leek, chili bean paste and miso and stir-fry. Add the water, sugar and stock granules and warm the tofu through. Thicken with potato starch mixed with an equal amount of water and pour over the rice.',
     'chu', '肉'),
    ('buta-kimchi', '豚キムチ丼', 'Pork and kimchi rice bowl',
     [('豚こま肉', 70, 'g'), ('キムチ', 50, 'g'), ('ニラ', 20, 'g'), ('ごま油', 1, '小さじ'), ('しょうゆ', 0.5, '小さじ')],
     '豚肉を食べやすく切り、ニラを3cmに切り、キムチを刻む。ごま油を熱したフライパンで豚肉を炒め、色が変わり中心まで火が通ったら、キムチとニラを加えて炒める。しょうゆで味を調え、ご飯にのせる。',
     'Cut the pork into bite-size pieces, cut the garlic chives into 3 cm lengths and chop the kimchi. Stir-fry the pork in hot sesame oil until it changes color and is cooked through to the center, then add the kimchi and garlic chives and stir-fry. Season with the soy sauce and serve over the rice.',
     'kr', '肉'),
    ('tori-mayo', '鶏マヨ丼', 'Chicken and mayonnaise rice bowl',
     [('鶏むね肉', 80, 'g'), ('片栗粉', 1, '小さじ'), ('油', 1, '小さじ'), ('マヨネーズ', 1, '大さじ'), ('しょうゆ', 1, '小さじ'), ('こしょう', 1, '振り'), ('キャベツ', 40, 'g')],
     '鶏肉を一口大のそぎ切りにして片栗粉をまぶし、キャベツをせん切りにする。油を熱したフライパンで鶏肉を両面焼き、ふたをして中心まで火が通るまで蒸し焼きにする。マヨネーズ、しょうゆ、こしょうを加えて絡め、せん切りのキャベツと一緒にご飯にのせる。',
     'Cut the chicken into bite-size slices and coat with potato starch, and shred the cabbage. Brown both sides of the chicken in a hot, oiled frying pan, then cover and steam-fry until cooked through to the center. Add the mayonnaise, soy sauce and pepper and coat, and serve over the rice with the shredded cabbage.',
     'yo', '肉'),
    ('buta-shoga', '豚しょうが焼き丼', 'Ginger pork rice bowl',
     [('豚ロース薄切り肉', 80, 'g'), ('しょうが', 5, 'g'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('酒', 1, '小さじ'), ('油', 1, '小さじ'), ('キャベツ', 40, 'g')],
     '豚肉を食べやすく切り、キャベツをせん切りにする。油を熱したフライパンで豚肉を炒め、色が変わり中心まで火が通ったら、すりおろしたしょうが、しょうゆ、みりん、酒を加えて絡める。せん切りのキャベツと一緒にご飯にのせる。',
     'Cut the pork into bite-size pieces and shred the cabbage. Stir-fry the pork in a hot, oiled frying pan until it changes color and is cooked through to the center, then add the grated ginger, soy sauce, mirin and sake and coat. Serve over the rice with the shredded cabbage.',
     'wa', '肉'),
    ('sake-teri', '鮭の照り焼き丼', 'Salmon teriyaki rice bowl',
     [('生鮭', 90, 'g'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('酒', 1, '小さじ'), ('油', 1, '小さじ'), ('ブロッコリー', 40, 'g')],
     'ブロッコリーを小房に分け、電子レンジでやわらかくなるまで加熱する。鮭を一口大に切る。油を熱したフライパンで鮭を焼き、中心まで火が通ったら、しょうゆ、みりん、酒を加えて絡める。ブロッコリーと一緒にご飯にのせる。',
     'Break the broccoli into florets and microwave until tender. Cut the salmon into bite-size pieces. Cook the salmon in a hot, oiled frying pan until cooked through to the center, then add the soy sauce, mirin and sake and coat. Serve over the rice with the broccoli.',
     'wa', '魚'),
    ('saba-miso', 'さば缶のみそ丼', 'Canned mackerel and miso rice bowl',
     [('さば水煮缶', 80, 'g'), ('長ねぎ', 30, 'g'), ('みそ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('しょうが', 3, 'g')],
     'さばの汁気を軽く切り、長ねぎを斜め切り、しょうがをせん切りにする。さば、長ねぎ、しょうが、みそ、みりんを鍋に入れ、温まるまで煮る。ご飯にのせる。',
     'Lightly drain the mackerel, slice the leek diagonally and shred the ginger. Put the mackerel, leek, ginger, miso and mirin in a pot and simmer until heated through. Serve over the rice.',
     'wa', '魚'),
]


def stir_don(spec, rice='ご飯'):
    id_, title, title_en, ings, method, method_en, cuisine, group = spec
    ings = [(rice, 150, 'g')] + ings
    d = Dish('main', f'stirdon-{id_}', title, 14, group, tidy(ings), WARM_RICE + method, title_en, WARM_RICE_EN + ' ' + method_en, cuisine)
    d.flags |= {'lunch'}
    return complete(d)


# cold or no-cook toppings
COLD_DON = [
    ('tunamayo', 'ツナマヨ丼', 'Tuna mayonnaise rice bowl', [('ツナ水煮缶', 60, 'g'), ('マヨネーズ', 1, '大さじ'), ('焼きのり', 1, '枚'), ('小ねぎ', 10, 'g'), ('しょうゆ', 0.5, '小さじ')],
     'ツナの汁気を切り、小ねぎを小口切りにする。ツナとマヨネーズ、しょうゆを混ぜ、ご飯にのせて、ちぎった焼きのりと小ねぎを散らす。',
     'Drain the tuna and slice the small green onion. Mix the tuna with the mayonnaise and soy sauce, put it on the rice and scatter with torn nori and green onion.', 'any', '魚'),
    ('natto', '納豆丼', 'Natto rice bowl', [('納豆', 45, 'g'), ('焼きのり', 1, '枚'), ('小ねぎ', 10, 'g'), ('しょうゆ', 0.5, '小さじ')],
     '小ねぎを小口切りにする。納豆としょうゆを混ぜ、ご飯にのせて、ちぎった焼きのりと小ねぎを散らす。',
     'Slice the small green onion. Mix the natto with the soy sauce, put it on the rice and scatter with torn nori and green onion.', 'wa', '豆'),
    ('shirasu', 'しらす丼', 'Baby sardine rice bowl', [('しらす', 15, 'g'), ('焼きのり', 1, '枚'), ('小ねぎ', 10, 'g'), ('しょうゆ', 1, '小さじ'), ('白ごま', 0.5, '小さじ')],
     '小ねぎを小口切りにする。ご飯にしらすをのせ、ちぎった焼きのり、小ねぎ、白ごまを散らして、しょうゆをかける。',
     'Slice the small green onion. Put the baby sardines on the rice, scatter with torn nori, green onion and sesame seeds, and drizzle with the soy sauce.', 'wa', '魚'),
    ('kimchi-natto', 'キムチ納豆丼', 'Kimchi and natto rice bowl', [('納豆', 45, 'g'), ('キムチ', 30, 'g'), ('ごま油', 0.5, '小さじ'), ('焼きのり', 1, '枚')],
     'キムチを刻む。納豆とキムチ、ごま油を混ぜ、ご飯にのせて、ちぎった焼きのりを散らす。',
     'Chop the kimchi. Mix the natto, kimchi and sesame oil, put it on the rice and scatter with torn nori.', 'kr', '豆'),
    ('avocado-tuna', 'アボカドツナ丼', 'Avocado and tuna rice bowl', [('アボカド', 50, 'g'), ('ツナ水煮缶', 50, 'g'), ('しょうゆ', 1, '小さじ'), ('白ごま', 0.5, '小さじ'), ('焼きのり', 1, '枚')],
     'アボカドを角切りにし、ツナの汁気を切る。ご飯にアボカドとツナをのせ、しょうゆをかけて、白ごまとちぎった焼きのりを散らす。',
     'Dice the avocado and drain the tuna. Put the avocado and tuna on the rice, drizzle with the soy sauce and scatter with sesame seeds and torn nori.', 'wa', '魚'),
    ('mushichicken', '蒸し鶏のごまだれ丼', 'Cooked chicken rice bowl with sesame sauce', [('加熱済み蒸し鶏', 70, 'g'), ('きゅうり', 40, 'g'), ('白ごま', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('酢', 0.5, '小さじ'), ('砂糖', 0.5, '小さじ')],
     'きゅうりを細切りにし、蒸し鶏を食べやすく裂く。白ごま、しょうゆ、酢、砂糖を混ぜてたれを作る。ご飯に蒸し鶏ときゅうりをのせ、たれをかける。',
     'Cut the cucumber into thin strips and shred the cooked chicken. Mix the sesame seeds, soy sauce, vinegar and sugar into a sauce. Put the chicken and cucumber on the rice and pour over the sauce.', 'wa', '肉'),
    ('kani-egg', 'かに風味かまぼこと卵の彩り丼', 'Colorful imitation crab and egg rice bowl', [('かに風味かまぼこ', 40, 'g'), ('卵', 1, '個'), ('きゅうり', 30, 'g'), ('マヨネーズ', 1, '大さじ'), ('こしょう', 1, '振り')],
     '卵を耐熱容器で溶きほぐし、ふんわりラップをして、固まるまで電子レンジで加熱し、ほぐす。かに風味かまぼこをほぐし、きゅうりを薄切りにする。ご飯に具をのせ、マヨネーズとこしょうをかける。',
     'Beat the egg in a heatproof bowl, cover loosely with plastic wrap and microwave until set, then break it up. Shred the imitation crab and slice the cucumber. Put the toppings on the rice and add the mayonnaise and pepper.', 'wa', '卵'),
    ('sabacan-tomato', 'さば缶とトマトの丼', 'Canned mackerel and tomato rice bowl', [('さば水煮缶', 80, 'g'), ('トマト', 60, 'g'), ('小ねぎ', 10, 'g'), ('しょうゆ', 0.5, '小さじ'), ('酢', 1, '小さじ')],
     'さばの汁気を軽く切り、トマトを角切りにし、小ねぎを小口切りにする。ご飯にさばとトマトをのせ、しょうゆと酢をかけて、小ねぎを散らす。',
     'Lightly drain the mackerel, dice the tomato and slice the small green onion. Put the mackerel and tomato on the rice, drizzle with the soy sauce and vinegar, and scatter with the green onion.', 'wa', '魚'),
]


def cold_don(spec):
    id_, title, title_en, ings, method, method_en, cuisine, group = spec
    ings = [('ご飯', 150, 'g')] + ings
    d = Dish('main', f'colddon-{id_}', title, 5, group, tidy(ings), WARM_RICE + method if 'ご飯' in method else method, title_en, WARM_RICE_EN + ' ' + method_en, cuisine)
    d.flags |= {'lunch', 'noheat'} if id_ not in ('kani-egg',) else {'lunch'}
    return complete(d)
