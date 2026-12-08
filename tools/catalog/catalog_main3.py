"""Main-dish patterns, part 3: egg dishes, tofu and bean dishes, dumplings and steamed patties."""
from catalog_core import Dish
from catalog_parts import PROT, VEG
from catalog_main1 import tidy, cap, group_of

# ------------------------------------------------------------------ J. egg dishes
# filling: (ingredients, prep ja, prep en, cook ja (in the pan before the eggs), cook en, title, title en)
FILLINGS = {
    'cheese': ([('スライスチーズ', 1, '枚')], 'チーズをちぎる。', 'Tear the cheese.', '', '', 'チーズ', 'cheese'),
    'kinoko': ([('しめじ', 40, 'g')], 'しめじの石づきを取り、ほぐす。', 'Trim the shimeji and separate them.', 'しめじを炒めてしんなりさせ、', 'Sauté the shimeji until soft.', 'きのこ', 'mushroom'),
    'tomato': ([('トマト', 60, 'g')], 'トマトを角切りにする。', 'Dice the tomato.', 'トマトをさっと炒め、', 'Sauté the tomato briefly.', 'トマト', 'tomato'),
    'spinach': ([('ほうれん草', 50, 'g')], 'ほうれん草を3cmに切る。', 'Cut the spinach into 3 cm lengths.', 'ほうれん草を炒めてしんなりさせ、', 'Sauté the spinach until wilted.', 'ほうれん草', 'spinach'),
    'tuna': ([('ツナ水煮缶', 40, 'g')], 'ツナの汁気を切る。', 'Drain the tuna.', '', '', 'ツナ', 'tuna'),
    'ham': ([('ハム', 20, 'g')], 'ハムを角切りにする。', 'Dice the ham.', '', '', 'ハム', 'ham'),
    'onion': ([('玉ねぎ', 40, 'g')], '玉ねぎをみじん切りにする。', 'Mince the onion.', '玉ねぎを炒めて透き通らせ、', 'Sauté the onion until translucent.', '玉ねぎ', 'onion'),
    'corn': ([('とうもろこし缶', 40, 'g')], 'コーンの汁気を切る。', 'Drain the corn.', '', '', 'コーン', 'corn'),
    'shirasu': ([('しらす', 8, 'g'), ('小ねぎ', 5, 'g')], '小ねぎを小口切りにする。', 'Slice the small green onion.', '', '', 'しらすとねぎ', 'baby sardine and green onion'),
    'nira': ([('ニラ', 30, 'g')], 'ニラを3cmに切る。', 'Cut the garlic chives into 3 cm lengths.', 'ニラをさっと炒め、', 'Sauté the garlic chives briefly.', 'ニラ', 'garlic chive'),
    'kani': ([('かに風味かまぼこ', 30, 'g'), ('小ねぎ', 5, 'g')], 'かに風味かまぼこをほぐし、小ねぎを小口切りにする。', 'Shred the imitation crab and slice the small green onion.', '', '', 'かに風味かまぼこ', 'imitation crab'),
    'broc': ([('ブロッコリー', 40, 'g')], 'ブロッコリーを小さく分け、電子レンジでやわらかくなるまで加熱する。', 'Break the broccoli into small pieces and microwave until tender.', '', '', 'ブロッコリー', 'broccoli'),
    'bacon': ([('ベーコン', 15, 'g')], 'ベーコンを細切りにする。', 'Cut the bacon into strips.', 'ベーコンを炒めて火を通し、', 'Cook the bacon through.', 'ベーコン', 'bacon'),
    'asparagus': ([('アスパラガス', 40, 'g')], 'アスパラガスを2cmに切る。', 'Cut the asparagus into 2 cm lengths.', 'アスパラガスを炒めてやわらかくし、', 'Sauté the asparagus until tender.', 'アスパラガス', 'asparagus'),
}


def omelet(fid, style):
    fill, prep, prep_en, cook, cook_en, title, title_en = FILLINGS[fid]
    if style in ('butter', 'scramble'):
        fat = ('バター', 5, 'g')
        fat_ja, fat_en = 'バター', 'butter'
    else:
        fat = ('油', 1, '小さじ')
        fat_ja, fat_en = '油', 'oil'
    ings = [('卵', 2, '個'), ('牛乳', 20, 'mL')] + fill + [fat, ('塩', 0.3, 'g'), ('こしょう', 1, '振り')]
    if style == 'ketchup':
        ings.append(('ケチャップ', 1, '大さじ'))
    method = (prep + '卵を溶き、牛乳、塩、こしょうを混ぜる。'
              + (f'{fat_ja}を熱したフライパンで' + (cook if cook else '') + '卵液を流し入れ、' if style != 'scramble' else f'{fat_ja}を熱したフライパンで' + (cook if cook else '') + '卵液を流し入れ、')
              + ('大きく混ぜて、半熟に火が通ったら火を止める。' if style == 'scramble' else '半熟状になったら具をのせて半分に折り、中まで火が通るまで焼く。')
              + ('ケチャップを添える。' if style == 'ketchup' else ''))
    en_ing = 'Beat the eggs and mix in the milk, salt and pepper. '
    method_en = (prep_en + ' ' + en_ing
                 + (f'Heat the {fat_en} in a frying pan. ' + (cook_en + ' ' if cook_en else '') + 'Pour in the egg mixture. ')
                 + ('Stir gently in large folds and take it off the heat while still soft but set. ' if style == 'scramble'
                    else 'When it is half set, add the filling, fold it in half, and cook until set all the way through. ')
                 + ('Serve with the ketchup.' if style == 'ketchup' else ''))
    kind = {'omelet': 'オムレツ', 'butter': 'バターオムレツ', 'ketchup': 'オムレツ ケチャップ添え', 'scramble': 'スクランブルエッグ'}[style]
    kind_en = {'omelet': 'omelet', 'butter': 'butter omelet', 'ketchup': 'omelet with ketchup', 'scramble': 'scrambled eggs'}[style]
    d = Dish('main', f'egg-{style}-{fid}', f'{title}の{kind}', 10, '卵', tidy(ings), method.replace('  ', ' '),
             f'{cap(title_en)} {kind_en}', method_en.replace('  ', ' '), 'yo')
    d.flags |= {'lunch', 'breakfast'}
    return d


OMELETS = [('cheese', 'omelet'), ('kinoko', 'butter'), ('tomato', 'ketchup'), ('spinach', 'butter'), ('tuna', 'omelet'), ('ham', 'ketchup'),
           ('onion', 'ketchup'), ('corn', 'butter'), ('shirasu', 'omelet'), ('nira', 'omelet'), ('kani', 'omelet'), ('broc', 'butter'),
           ('bacon', 'omelet'), ('asparagus', 'butter'),
           ('cheese', 'scramble'), ('tomato', 'scramble'), ('bacon', 'scramble'), ('spinach', 'scramble'), ('kinoko', 'scramble'), ('ham', 'scramble'),
           ('asparagus', 'scramble'), ('corn', 'scramble')]

# egg stir-fries (Chinese style): (id, vegetable-ish ingredients, prep ja, prep en, title, title en, seasoning ings, step ja, step en, cuisine)
EGG_STIRS = [
    ('negi', [('長ねぎ', 30, 'g')], '長ねぎを小口切りにする。', 'Slice the leek.', '長ねぎと卵の中華風炒め', 'Chinese-style stir-fried egg with leek',
     [('鶏がらスープの素', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('ごま油', 1, '小さじ')], 'chu'),
    ('cho', [('チンゲン菜', 70, 'g')], 'チンゲン菜をざく切りにする。', 'Chop the bok choy.', 'チンゲン菜と卵の炒め物', 'Stir-fried egg with bok choy',
     [('鶏がらスープの素', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('ごま油', 1, '小さじ')], 'chu'),
    ('tou', [('豆苗', 50, 'g')], '豆苗の根元を切り、半分に切る。', 'Cut off the roots of the pea shoots and halve them.', '豆苗と卵の炒め物', 'Stir-fried egg with pea shoots',
     [('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('ごま油', 1, '小さじ')], 'chu'),
    ('shii', [('しいたけ', 40, 'g')], 'しいたけを薄切りにする。', 'Slice the shiitake.', 'しいたけと卵のオイスター炒め', 'Stir-fried egg and shiitake with oyster sauce',
     [('オイスターソース', 1, '小さじ'), ('こしょう', 1, '振り'), ('ごま油', 1, '小さじ')], 'chu'),
    ('kani', [('かに風味かまぼこ', 40, 'g'), ('長ねぎ', 15, 'g')], 'かに風味かまぼこをほぐし、長ねぎを小口切りにする。', 'Shred the imitation crab and slice the leek.', 'かに玉風の卵焼き', 'Crab-style egg omelet',
     [('鶏がらスープの素', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('ごま油', 1, '小さじ')], 'chu'),
    ('pap', [('パプリカ', 50, 'g')], 'パプリカの種を取り、細切りにする。', 'Remove the seeds from the bell pepper and cut it into strips.', 'パプリカと卵の炒め物', 'Stir-fried egg with bell pepper',
     [('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('油', 1, '小さじ')], 'chu'),
    ('hakusai', [('白菜', 100, 'g')], '白菜をざく切りにする。', 'Chop the Chinese cabbage.', '白菜と卵のとろみ炒め', 'Stir-fried egg with Chinese cabbage in a light sauce',
     [('鶏がらスープの素', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('片栗粉', 1, '小さじ'), ('ごま油', 1, '小さじ')], 'chu'),
    ('oku', [('オクラ', 40, 'g')], 'オクラのへたを取り、小口切りにする。', 'Trim the okra and slice it into rounds.', 'オクラと卵の炒め物', 'Stir-fried egg with okra',
     [('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('油', 1, '小さじ')], 'chu'),
]


def egg_stir(spec):
    id_, fill, prep, prep_en, title, title_en, seas, cuisine = spec
    oil = 'ごま油' if any(n == 'ごま油' for n, _, _ in seas) else '油'
    ings = [('卵', 2, '個')] + fill + seas
    thick = any(n == '片栗粉' for n, _, _ in seas)
    names = [n for n, _, _ in seas if n not in ('ごま油', '油', '片栗粉')]
    ja_seas = 'と'.join(names)
    method = (prep + '卵を溶き、' + (ja_seas + 'を混ぜる。') + f'{oil}を熱したフライパンで具を炒め、火が通ったら卵液を回し入れ、'
              + ('水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）を加えてとろみをつけ、' if thick else '') + '卵に火が通るまで大きく混ぜる。')
    method_en = (prep_en + f' Beat the eggs and mix in the seasoning. Heat the {"sesame oil" if oil == "ごま油" else "oil"} in a frying pan and stir-fry the filling until cooked, '
                 'then pour in the egg mixture' + (' and add potato starch mixed with an equal amount of water to thicken' if thick else '')
                 + ', and stir in large folds until the egg is set.')
    d = Dish('main', f'eggstir-{id_}', title, 9, '卵', tidy(ings), method, title_en, method_en, cuisine)
    d.flags |= {'lunch', 'breakfast'}
    return d


# simmered egg: (id, ingredients, prep ja, prep en, title, title en)
EGG_TOJI = [
    ('negi', [('長ねぎ', 40, 'g')], '長ねぎを斜め切りにする。', 'Slice the leek diagonally.', '長ねぎの卵とじ', 'Leek simmered in egg'),
    ('shii', [('しいたけ', 40, 'g'), ('長ねぎ', 15, 'g')], 'しいたけを薄切り、長ねぎを小口切りにする。', 'Slice the shiitake and the leek.', 'しいたけの卵とじ', 'Shiitake simmered in egg'),
    ('hakusai', [('白菜', 100, 'g')], '白菜をざく切りにする。', 'Chop the Chinese cabbage.', '白菜の卵とじ', 'Chinese cabbage simmered in egg'),
    ('komatsuna', [('小松菜', 60, 'g')], '小松菜を3cmに切る。', 'Cut the komatsuna into 3 cm lengths.', '小松菜の卵とじ', 'Komatsuna simmered in egg'),
    ('kani', [('かに風味かまぼこ', 40, 'g'), ('玉ねぎ', 40, 'g')], '玉ねぎを薄切りにし、かに風味かまぼこをほぐす。', 'Slice the onion and shred the imitation crab.', 'かに風味かまぼこと玉ねぎの卵とじ', 'Imitation crab and onion simmered in egg'),
    ('abura', [('油揚げ', 0.5, '枚'), ('長ねぎ', 20, 'g')], '油揚げを細切り、長ねぎを小口切りにする。', 'Slice the fried tofu into strips and the leek into rounds.', '油揚げと長ねぎの卵とじ', 'Fried tofu and leek simmered in egg'),
    ('spinach', [('ほうれん草', 60, 'g')], 'ほうれん草を3cmに切る。', 'Cut the spinach into 3 cm lengths.', 'ほうれん草の卵とじ', 'Spinach simmered in egg'),
    ('enoki', [('えのき', 50, 'g'), ('小ねぎ', 10, 'g')], 'えのきの石づきを取って半分に切り、小ねぎを小口切りにする。', 'Trim the enoki and halve them, and slice the small green onion.', 'えのきの卵とじ', 'Enoki simmered in egg'),
]


def egg_toji(spec):
    id_, fill, prep, prep_en, title, title_en = spec
    ings = [('卵', 2, '個')] + fill + [('和風だし', 0.5, '小さじ'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('水', 80, 'mL')]
    method = (prep + '鍋に水、和風だし、しょうゆ、みりんを入れて煮立て、具を入れてやわらかくなるまで煮る。溶き卵を回し入れ、卵に火が通ったら火を止める。')
    method_en = (prep_en + ' Bring the water, dashi granules, soy sauce and mirin to a boil, add the main ingredient and simmer until tender. '
                 'Pour in the beaten eggs in a circle and turn off the heat once the egg is cooked.')
    d = Dish('main', f'eggtoji-{id_}', title, 9, '卵', tidy(ings), method, title_en, method_en, 'wa')
    d.flags |= {'lunch', 'breakfast'}
    return d


# rolled omelets (tamagoyaki)
TAMAGOYAKI = [
    ('dashi', 'だし巻き卵風', 'Dashi-rolled omelet', [('和風だし', 0.5, '小さじ'), ('水', 2, '大さじ'), ('しょうゆ', 0.5, '小さじ')], '', ''),
    ('negi', 'ねぎ入り卵焼き', 'Rolled omelet with green onion', [('小ねぎ', 10, 'g'), ('砂糖', 0.5, '小さじ'), ('塩', 0.3, 'g')], '小ねぎを小口切りにする。', 'Slice the small green onion.'),
    ('shirasu', 'しらす入り卵焼き', 'Rolled omelet with baby sardines', [('しらす', 8, 'g'), ('しょうゆ', 0.5, '小さじ')], '', ''),
    ('cheese', 'チーズ入り卵焼き', 'Rolled omelet with cheese', [('スライスチーズ', 1, '枚'), ('塩', 0.3, 'g')], 'チーズを細切りにする。', 'Cut the cheese into strips.'),
    ('spinach', 'ほうれん草の卵焼き', 'Rolled omelet with spinach', [('ほうれん草', 40, 'g'), ('和風だし', 0.5, '小さじ'), ('しょうゆ', 0.5, '小さじ')], 'ほうれん草をゆでるか電子レンジで加熱し、水気を絞って刻む。', 'Cook the spinach in boiling water or the microwave, squeeze it dry and chop.'),
    ('hijiki', 'ひじき入り卵焼き', 'Rolled omelet with hijiki', [('ひじき', 3, 'g'), ('しょうゆ', 0.5, '小さじ'), ('砂糖', 0.5, '小さじ')], 'ひじきを水で戻し、水気を切る。', 'Rehydrate the hijiki in water and drain.'),
]


def tamagoyaki(spec):
    id_, title, title_en, seas, prep, prep_en = spec
    ings = [('卵', 2, '個')] + seas + [('油', 1, '小さじ')]
    names = [n for n, _, _ in seas if n in ('和風だし', 'しょうゆ', '砂糖', '塩')]
    method = (prep + '卵を溶き、' + 'と'.join(names) + 'を混ぜる。' + ('具も加える。' if prep else '')
              + '油を熱した卵焼き器またはフライパンに卵液を少しずつ流し入れ、巻きながら、中まで火が通るまで焼く。')
    method_en = (prep_en + ' Beat the eggs and mix in the seasoning' + (' and the other ingredients' if prep else '')
                 + '. Pour the egg mixture a little at a time into a hot, oiled rolled-omelet pan or frying pan and roll it up, cooking until set all the way through.')
    d = Dish('main', f'tamagoyaki-{id_}', title, 8, '卵', tidy(ings), method.replace('  ', ' '), title_en, method_en.replace('  ', ' '), 'wa')
    d.flags |= {'lunch', 'breakfast'}
    return d


def egg_dishes():
    out = [omelet(f, s) for f, s in OMELETS]
    out += [egg_stir(s) for s in EGG_STIRS]
    out += [egg_toji(s) for s in EGG_TOJI]
    out += [tamagoyaki(s) for s in TAMAGOYAKI]
    return out


# ------------------------------------------------------------------ K. tofu and beans
def mabo(pid, base, mild):
    """Mapo-style dishes with tofu (or fried tofu, eggplant), seasoned mildly."""
    p = PROT[pid]
    b = {'tf': ('木綿豆腐', 150, '豆腐', 'tofu', 'tofu'), 'at': ('厚揚げ', 120, '厚揚げ', 'thick fried tofu', 'fried tofu'),
         'nas': ('なす', 100, 'なす', 'eggplant', 'eggplant')}[base]
    ings = [(p['name'], p['qty'] - 20, p['unit']), (b[0], b[1], 'g'), ('長ねぎ', 20, 'g'), ('ごま油', 1, '小さじ'), ('豆板醤', 0.5 if mild else 1, '小さじ'),
            ('みそ', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('鶏がらスープの素', 0.5, '小さじ'), ('片栗粉', 1, '小さじ'), ('水', 80, 'mL')]
    prep = {'tf': '豆腐の水気を切り、2cm角に切る。', 'at': '厚揚げを2cm角に切る。', 'nas': 'なすを乱切りにして水にさらし、水気を切る。'}[base]
    prep_en = {'tf': 'Drain the tofu and cut it into 2 cm cubes.', 'at': 'Cut the thick fried tofu into 2 cm cubes.',
               'nas': 'Cut the eggplant into chunks, soak in water and drain.'}[base]
    method = (prep + '長ねぎをみじん切りにする。ごま油を熱したフライパンでひき肉をほぐしながら炒め、色が変わり火が通ったら、長ねぎと豆板醤、みそを加えて炒める。'
              '水、砂糖、鶏がらスープの素を加え、' + ('なすがやわらかくなるまで煮る。' if base == 'nas' else '豆腐を入れて温める。')
              + '水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）を回し入れ、とろみをつける。')
    method_en = (prep_en + ' Mince the leek. Heat the sesame oil in a frying pan and stir-fry the ground meat, breaking it up, until it changes color and is cooked through. '
                 'Add the leek, chili bean paste and miso and stir-fry. Add the water, sugar and stock granules and ' + ('simmer until the eggplant is tender. ' if base == 'nas' else f'warm the {b[3]} through. ')
                 + 'Stir in potato starch mixed with an equal amount of water to thicken.')
    spice = '辛さ控えめ' if mild else 'ぴり辛'
    d = Dish('main', f'mabo-{pid}-{base}-{"mild" if mild else "hot"}', f"{b[2]}と{p['title']}の麻婆風（{spice}）", 14, '肉', tidy(ings), method,
             f"Mapo-style {b[4]} with {p['en']} ({'mild' if mild else 'spicy'})", method_en, 'chu')
    d.flags |= {'lunch'}
    return d


MABO = [('mg', 'tf', True), ('mg', 'tf', False), ('tg', 'tf', True), ('ag', 'at', True), ('mg', 'nas', True), ('tg', 'nas', False), ('mg', 'at', False), ('tg', 'at', True)]

# cold toppings for tofu and natto (no cooking)
COLD_TOFU = [
    ('kimchi', [('キムチ', 30, 'g'), ('ごま油', 0.5, '小さじ')], 'キムチを刻む。', 'Chop the kimchi.', 'キムチ冷奴', 'Chilled tofu with kimchi', 'ごま油をかける。', 'Drizzle with the sesame oil.', 'kr'),
    ('tunaneg', [('ツナ水煮缶', 40, 'g'), ('小ねぎ', 10, 'g'), ('しょうゆ', 1, '小さじ')], 'ツナの汁気を切り、小ねぎを小口切りにする。', 'Drain the tuna and slice the small green onion.', 'ツナねぎ冷奴', 'Chilled tofu with tuna and green onion', 'しょうゆをかける。', 'Drizzle with the soy sauce.', 'wa'),
    ('shirasu', [('しらす', 10, 'g'), ('小ねぎ', 10, 'g'), ('しょうゆ', 1, '小さじ')], '小ねぎを小口切りにする。', 'Slice the small green onion.', 'しらすねぎ冷奴', 'Chilled tofu with baby sardines and green onion', 'しょうゆをかける。', 'Drizzle with the soy sauce.', 'wa'),
    ('tomato', [('トマト', 60, 'g'), ('オリーブ油', 1, '小さじ'), ('塩', 0.3, 'g')], 'トマトを角切りにする。', 'Dice the tomato.', 'トマトオリーブ冷奴', 'Chilled tofu with tomato and olive oil', 'オリーブ油と塩をかける。', 'Drizzle with the olive oil and sprinkle with salt.', 'yo'),
    ('avocado', [('アボカド', 40, 'g'), ('しょうゆ', 1, '小さじ')], 'アボカドを角切りにする。', 'Dice the avocado.', 'アボカド冷奴', 'Chilled tofu with avocado', 'しょうゆをかける。', 'Drizzle with the soy sauce.', 'any'),
    ('okra', [('オクラ', 30, 'g'), ('しょうゆ', 1, '小さじ')], 'オクラを電子レンジで加熱して小口切りにする。', 'Microwave the okra and slice it into rounds.', 'オクラ冷奴', 'Chilled tofu with okra', 'しょうゆをかける。', 'Drizzle with the soy sauce.', 'wa'),
    ('umeshiso', [('梅干し', 1, '個'), ('しらす', 8, 'g')], '梅干しの種を除き、たたく。', 'Remove the stone from the pickled plum and mash it.', '梅しらす冷奴', 'Chilled tofu with pickled plum and baby sardines', '梅干しとしらすをのせる。', 'Top with the plum and baby sardines.', 'wa'),
    ('negigoma', [('長ねぎ', 15, 'g'), ('ごま油', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('白ごま', 0.5, '小さじ')], '長ねぎをみじん切りにする。', 'Mince the leek.', 'ねぎごま油冷奴', 'Chilled tofu with leek and sesame oil', '長ねぎをのせ、ごま油、しょうゆ、白ごまをかける。', 'Top with the leek and drizzle with the sesame oil, soy sauce and sesame seeds.', 'chu'),
    ('ham', [('ハム', 20, 'g'), ('マヨネーズ', 1, '大さじ')], 'ハムを細切りにする。', 'Cut the ham into strips.', 'ハムマヨ冷奴', 'Chilled tofu with ham and mayonnaise', 'ハムをのせ、マヨネーズをかける。', 'Top with the ham and mayonnaise.', 'yo'),
]


def cold_tofu(spec):
    id_, fill, prep, prep_en, title, title_en, step, step_en, cuisine = spec
    ings = [('絹ごし豆腐', 150, 'g')] + fill
    method = prep + '絹ごし豆腐を器に盛り、具をのせる。' + step
    method_en = prep_en + ' Put the silken tofu in a dish and add the toppings. ' + step_en
    d = Dish('main', f'coldtofu-{id_}', title, 4, '豆', tidy(ings), method.replace('  ', ' '), title_en, method_en.replace('  ', ' '), cuisine)
    d.flags |= {'lunch', 'breakfast', 'noheat'}
    return d


NATTO = [
    ('kimchi', [('キムチ', 25, 'g')], 'キムチを刻み、', 'Chop the kimchi and ', 'キムチ納豆', 'Natto with kimchi'),
    ('okra', [('オクラ', 30, 'g')], 'オクラを電子レンジで加熱して小口切りにし、', 'Microwave the okra, slice it into rounds and ', 'オクラ納豆', 'Natto with okra'),
    ('avocado', [('アボカド', 40, 'g')], 'アボカドを角切りにし、', 'Dice the avocado and ', 'アボカド納豆', 'Natto with avocado'),
    ('tuna', [('ツナ水煮缶', 30, 'g')], 'ツナの汁気を切り、', 'Drain the tuna and ', 'ツナ納豆', 'Natto with tuna'),
    ('shirasu', [('しらす', 8, 'g'), ('小ねぎ', 10, 'g')], '小ねぎを小口切りにし、', 'Slice the small green onion and ', 'しらす納豆', 'Natto with baby sardines'),
    ('kani', [('かに風味かまぼこ', 30, 'g')], 'かに風味かまぼこをほぐし、', 'Shred the imitation crab and ', 'かに風味かまぼこ納豆', 'Natto with imitation crab'),
    ('tomato', [('トマト', 60, 'g')], 'トマトを角切りにし、', 'Dice the tomato and ', 'トマト納豆', 'Natto with tomato'),
    ('nori', [('焼きのり', 1, '枚')], '焼きのりをちぎり、', 'Tear the nori and ', 'のり納豆', 'Natto with nori'),
]


def natto(spec):
    id_, fill, prep, prep_en, title, title_en = spec
    ings = [('納豆', 45, 'g')] + fill + [('しょうゆ', 0.5, '小さじ')]
    method = prep + '納豆としょうゆを混ぜ、器に盛る。'
    method_en = prep_en + 'mix them with the natto and soy sauce, and serve in a dish.'
    d = Dish('main', f'natto-{id_}', title, 3, '豆', tidy(ings), method, title_en, method_en[:1].upper() + method_en[1:], 'wa')
    d.flags |= {'lunch', 'breakfast', 'noheat'}
    return d


# beans and other soy dishes: handwritten
def other_soy():
    out = []
    out.append(Dish('main', 'soy-hijiki-daizu', '大豆とひじきの煮物', 15, '豆',
                    tidy([('大豆水煮', 80, 'g'), ('ひじき', 4, 'g'), ('にんじん', 30, 'g'), ('油', 1, '小さじ'), ('しょうゆ', 1.5, '小さじ'), ('みりん', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('水', 100, 'mL')]),
                    'ひじきを水で戻して水気を切り、にんじんを細切りにする。油を熱した鍋でにんじんとひじきを炒め、大豆水煮、水、しょうゆ、みりん、砂糖を加えて、汁気が少なくなるまで煮る。',
                    'Simmered soybeans and hijiki', 'Rehydrate the hijiki in water and drain, and cut the carrot into thin strips. Stir-fry the carrot and hijiki in a hot, oiled pot, add the cooked soybeans, water, soy sauce, mirin and sugar, and simmer until the liquid has reduced.', 'wa'))
    out.append(Dish('main', 'soy-chili-beans', 'ミックスビーンズのチリ風煮込み', 20, '豆',
                    tidy([('ミックスビーンズ', 80, 'g'), ('合いびき肉', 50, 'g'), ('玉ねぎ', 40, 'g'), ('ホールトマト缶', 100, 'g'), ('カレー粉', 0.5, '小さじ'), ('油', 1, '小さじ'), ('塩', 0.4, 'g'), ('こしょう', 1, '振り')]),
                    '玉ねぎをみじん切りにする。油を熱した鍋で玉ねぎとひき肉を、色が変わり火が通るまで炒める。ホールトマト、ミックスビーンズ、カレー粉、塩を加え、崩しながら煮詰め、こしょうで味を調える。',
                    'Mixed bean chili', 'Mince the onion. Stir-fry the onion and ground meat in a hot, oiled pot until the meat changes color and is cooked through. Add the whole tomatoes, mixed beans, curry powder and salt, simmer down while breaking up the tomatoes, and season with pepper.', 'eth'))
    out.append(Dish('main', 'soy-kouya-toji', '高野豆腐の卵とじ', 15, '豆',
                    tidy([('高野豆腐', 1, '枚'), ('卵', 1, '個'), ('長ねぎ', 20, 'g'), ('和風だし', 0.5, '小さじ'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('水', 120, 'mL')]),
                    '高野豆腐を表示どおりに戻し、水気を絞って食べやすく切り、長ねぎを小口切りにする。鍋に水、和風だし、しょうゆ、みりんを入れて煮立て、高野豆腐を入れて5分ほど煮る。長ねぎと溶き卵を回し入れ、卵に火が通ったら火を止める。',
                    'Freeze-dried tofu simmered in egg', 'Rehydrate the freeze-dried tofu as directed, squeeze it dry and cut it into pieces, and slice the leek. Bring the water, dashi granules, soy sauce and mirin to a boil, add the tofu and simmer for about 5 minutes. Add the leek and pour in the beaten egg, and turn off the heat once the egg is cooked.', 'wa'))
    out.append(Dish('main', 'soy-kouya-nimono', '高野豆腐と野菜の含め煮', 20, '豆',
                    tidy([('高野豆腐', 1, '枚'), ('にんじん', 30, 'g'), ('小松菜', 40, 'g'), ('和風だし', 0.5, '小さじ'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('水', 150, 'mL')]),
                    '高野豆腐を表示どおりに戻し、水気を絞って食べやすく切る。にんじんを短冊切り、小松菜を3cmに切る。鍋に水、和風だし、しょうゆ、みりん、砂糖を入れて煮立て、にんじんと高野豆腐を入れてやわらかくなるまで煮る。小松菜を加えてさっと煮る。',
                    'Freeze-dried tofu simmered with vegetables', 'Rehydrate the freeze-dried tofu as directed, squeeze it dry and cut it into pieces. Cut the carrot into strips and the komatsuna into 3 cm lengths. Bring the water, dashi granules, soy sauce, mirin and sugar to a boil, add the carrot and tofu and simmer until tender, then add the komatsuna and cook briefly.', 'wa'))
    out.append(Dish('main', 'soy-agedashi', '揚げ出し豆腐風', 12, '豆',
                    tidy([('木綿豆腐', 150, 'g'), ('片栗粉', 1, '大さじ'), ('油', 3, '小さじ'), ('めんつゆ', 1, '大さじ'), ('大根', 40, 'g'), ('小ねぎ', 5, 'g'), ('水', 2, '大さじ')]),
                    '豆腐の水気をよく切り、食べやすく切って片栗粉をまぶす。大根をすりおろし、小ねぎを小口切りにする。油を熱したフライパンで豆腐の全面をこんがり焼く。器に盛り、めんつゆと水を混ぜてかけ、大根おろしと小ねぎをのせる。',
                    'Pan-fried tofu in broth', 'Drain the tofu well, cut it into pieces and coat with potato starch. Grate the daikon and slice the small green onion. Brown all sides of the tofu in a hot, oiled frying pan. Put it in a dish, pour over the noodle soup base mixed with the water, and top with the grated daikon and green onion.', 'wa'))
    out.append(Dish('main', 'soy-tofu-picatta', '豆腐のチーズ焼き', 12, '豆',
                    tidy([('木綿豆腐', 150, 'g'), ('片栗粉', 1, '小さじ'), ('油', 1, '小さじ'), ('スライスチーズ', 1, '枚'), ('粉チーズ', 1, '小さじ'), ('こしょう', 1, '振り')]),
                    '豆腐の水気をよく切り、厚めに切って片栗粉をまぶす。油を熱したフライパンで両面に焼き色をつけ、スライスチーズをのせてふたをし、溶けるまで温める。粉チーズとこしょうを振る。',
                    'Pan-fried tofu with cheese', 'Drain the tofu well, cut it into thick slices and coat with potato starch. Brown both sides in a hot, oiled frying pan, top with the sliced cheese, cover, and heat until it melts. Sprinkle with the Parmesan and pepper.', 'yo'))
    return out


# ------------------------------------------------------------------ M. dumplings and steamed patties
GYOZA = [  # (id, protein, vegetables, title, title_en)
    ('pork-cabbage', 'mg', [('キャベツ', 60, 'g'), ('ニラ', 15, 'g')], '豚とキャベツの焼き餃子', 'Pan-fried pork and cabbage dumplings'),
    ('pork-hakusai', 'mg', [('白菜', 60, 'g'), ('長ねぎ', 15, 'g')], '豚と白菜の焼き餃子', 'Pan-fried pork and Chinese cabbage dumplings'),
    ('chicken-shiitake', 'tg', [('しいたけ', 30, 'g'), ('長ねぎ', 15, 'g')], '鶏としいたけの焼き餃子', 'Pan-fried chicken and shiitake dumplings'),
    ('chicken-cabbage', 'tg', [('キャベツ', 60, 'g'), ('しょうが', 3, 'g')], '鶏とキャベツの焼き餃子', 'Pan-fried chicken and cabbage dumplings'),
    ('pork-nira', 'mg', [('ニラ', 40, 'g'), ('しょうが', 3, 'g')], '豚とニラの焼き餃子', 'Pan-fried pork and garlic chive dumplings'),
    ('shrimp-nira', 'sh', [('ニラ', 30, 'g'), ('長ねぎ', 10, 'g')], 'えびとニラの焼き餃子', 'Pan-fried shrimp and garlic chive dumplings'),
    ('beef-onion', 'ag', [('玉ねぎ', 40, 'g'), ('スライスチーズ', 1, '枚')], '合いびきと玉ねぎのチーズ餃子', 'Pan-fried beef, pork and onion dumplings with cheese'),
    ('tofu-nira', 'tg', [('木綿豆腐', 60, 'g'), ('ニラ', 20, 'g')], '豆腐とニラの焼き餃子', 'Pan-fried tofu and garlic chive dumplings'),
]


def gyoza(spec):
    id_, pid, veg, title, title_en = spec
    p = PROT[pid]
    qty = p['qty'] - (20 if pid in ('tg', 'mg') else 10)
    ings = [(p['name'], qty, p['unit'])] + veg + [('餃子の皮', 6, '枚'), ('ごま油', 1, '小さじ'), ('しょうゆ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('油', 1, '小さじ'), ('水', 50, 'mL')]
    vegnames = '、'.join(n for n, _, _ in veg)
    method = (f'{vegnames}をみじん切りにする。ボウルに{p["noun"]}、刻んだ具、ごま油、しょうゆ、塩を入れて粘りが出るまで混ぜる。'
              '餃子の皮に具をのせて包む。油を熱したフライパンに並べて底に焼き色をつけ、水を加えてふたをし、蒸し焼きにして中心まで火が通ったら、ふたを取って水気を飛ばす。')
    method_en = ('Mince the vegetables. In a bowl, mix the filling meat, chopped vegetables, sesame oil, soy sauce and salt until sticky. Put a spoonful of filling in each wrapper and fold. '
                 'Arrange them in a hot, oiled frying pan, brown the bottoms, add the water, cover, and steam-fry until cooked through to the center, then uncover to cook off the moisture.')
    d = Dish('main', f'gyoza-{id_}', title, 20, group_of(p), tidy(ings), method, title_en, method_en, 'chu')
    return d


SHUMAI = [
    ('pork-onion', 'mg', [('玉ねぎ', 40, 'g')], '玉ねぎ入りの皮なしシュウマイ', 'Wrapper-free pork and onion shumai'),
    ('chicken-shiitake', 'tg', [('しいたけ', 30, 'g'), ('長ねぎ', 15, 'g')], '鶏としいたけの皮なしシュウマイ', 'Wrapper-free chicken and shiitake shumai'),
    ('shrimp-hakusai', 'sh', [('白菜', 40, 'g'), ('長ねぎ', 10, 'g')], 'えびと白菜のしゅうまい風', 'Shrimp and Chinese cabbage shumai-style bites'),
    ('beef-cabbage', 'ag', [('キャベツ', 50, 'g')], 'キャベツ入りの皮なしシュウマイ', 'Wrapper-free beef, pork and cabbage shumai'),
]


def shumai(spec):
    id_, pid, veg, title, title_en = spec
    p = PROT[pid]
    ings = [(p['name'], p['qty'], p['unit'])] + veg + [('片栗粉', 1, '大さじ'), ('しょうゆ', 0.5, '小さじ'), ('ごま油', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('水', 1, '大さじ')]
    vegnames = '、'.join(n for n, _, _ in veg)
    method = (f'{vegnames}をみじん切りにする。ボウルに{p["noun"]}、刻んだ具、片栗粉、しょうゆ、ごま油、塩を入れて粘りが出るまで混ぜ、一口大に丸める。'
              '耐熱皿に並べて水を振り、ふんわりラップをして、中心まで火が通るまで電子レンジで加熱する。')
    method_en = ('Mince the vegetables. Mix the filling meat, chopped vegetables, potato starch, soy sauce, sesame oil and salt in a bowl until sticky and roll into bite-size balls. '
                 'Arrange them on a heatproof plate, sprinkle with the water, cover loosely with plastic wrap and microwave until cooked through to the center.')
    return Dish('main', f'shumai-{id_}', title, 12, group_of(p), tidy(ings), method, title_en, method_en, 'chu')


def soy_and_dumplings():
    out = [mabo(*m) for m in MABO]
    out += [cold_tofu(s) for s in COLD_TOFU]
    out += [natto(s) for s in NATTO]
    out += other_soy()
    out += [gyoza(s) for s in GYOZA]
    out += [shumai(s) for s in SHUMAI]
    return out
