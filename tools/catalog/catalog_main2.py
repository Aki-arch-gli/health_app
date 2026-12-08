"""Main-dish patterns, part 2: Western stews, foil-baked fish, hamburger-style patties, coated pan-fried dishes, meat rolls."""
from catalog_core import Dish
from catalog_parts import PROT, VEG
from catalog_main1 import (group_of, cap, tidy, OIL_EN, cooked_phrase, GRILL_STYLES, SAUTE, SAUTE_SAUCES, STEAM, STEAM_SAUCES)

# ------------------------------------------------------------------ F. Western stews
# sauce: (tag, tag_en, with_en, extra ingredients, water mL, method clause after browning, English clause)
STEW_SAUCES = {
    'tomato': ('トマト煮', 'stewed in tomato sauce', [('ホールトマト缶', 100, 'g'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], 80, 'オリーブ油',
               'ホールトマトを加えて崩し、水、コンソメ、塩を加える。ふたをして、{done}まで煮込み、こしょうで味を調える。',
               'Add the whole tomatoes, breaking them up, then the water, bouillon and salt. Cover and simmer until {done_en}, and season with pepper.'),
    'cream': ('クリーム煮', 'in a creamy milk sauce', [('牛乳', 150, 'mL'), ('小麦粉', 1, '大さじ'), ('バター', 5, 'g'), ('塩', 0.4, 'g'), ('こしょう', 1, '振り')], 60, '油',
              '小麦粉を振ってなじませ、水を加えて、ふたをして{done}まで煮る。牛乳とバターを加えて温め、塩とこしょうで味を調える。沸騰させすぎない。',
              'Sprinkle in the flour and mix it in, add the water, cover, and simmer until {done_en}. Add the milk and butter, heat through without boiling hard, and season with salt and pepper.'),
    'curry': ('カレー煮', 'simmered with curry', [('カレー粉', 1, '小さじ'), ('ケチャップ', 1, '大さじ'), ('塩', 0.3, 'g')], 120, '油',
              'カレー粉を加えて炒め、水、ケチャップ、塩を加える。ふたをして、{done}まで煮る。',
              'Add the curry powder and stir-fry, then add the water, ketchup and salt. Cover and simmer until {done_en}.'),
    'pot': ('ポトフ風', 'pot-au-feu style', [('コンソメ', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], 250, '油',
            '水とコンソメを加え、ふたをして、野菜がやわらかくなり{done}まで煮る。塩とこしょうで味を調える。',
            'Add the water and bouillon, cover, and simmer until the vegetables are tender and {done_en}. Season with salt and pepper.'),
    'hayashi': ('ハヤシ風煮込み', 'in a Hayashi-style sauce', [('ケチャップ', 1, '大さじ'), ('ウスターソース', 1, '小さじ'), ('小麦粉', 1, '小さじ'), ('こしょう', 1, '振り')], 120, '油',
                '小麦粉を振ってなじませ、水、ケチャップ、ウスターソースを加える。ふたをして、{done}まで煮て、こしょうで味を調える。',
                'Sprinkle in the flour and mix it in, then add the water, ketchup and Worcestershire sauce. Cover and simmer until {done_en}, and season with pepper.'),
}
STEW = {  # protein: [(vegetable, sauce)]
    'cm': [('zuc', 'tomato'), ('mush', 'cream'), ('cab', 'pot'), ('nas', 'tomato'), ('car', 'curry'), ('oni_s', 'hayashi')],
    'cb': [('pap', 'tomato'), ('bro', 'cream'), ('car', 'pot'), ('mush', 'hayashi')],
    'pk': [('cab', 'pot'), ('nas', 'curry'), ('mush', 'hayashi'), ('zuc', 'tomato')],
    'pl': [('mush', 'cream'), ('car', 'pot'), ('oni_s', 'hayashi')],
    'bf': [('mush', 'hayashi'), ('car', 'pot'), ('pap', 'tomato')],
    'sk': [('bro', 'cream'), ('mush', 'cream'), ('zuc', 'tomato'), ('cab', 'pot')],
    'cod': [('mush', 'cream'), ('zuc', 'tomato'), ('cab', 'pot')],
    'sh': [('bro', 'cream'), ('pap', 'tomato'), ('zuc', 'curry')],
    'tg': [('pap', 'tomato'), ('car', 'curry'), ('cab', 'pot')],
}


def stew(pid, vid, sid):
    p, v = PROT[pid], VEG[vid]
    tag, with_en, seas, water, oil, clause, clause_en = STEW_SAUCES[sid]
    done, done_en = cooked_phrase(p)
    onion = ('玉ねぎ', 40, 'g')
    ings = [(p['name'], p['qty'], p['unit']), (v['name'], v['qty'], 'g'), onion, (oil, 1, '小さじ')] + seas + [('水', water, 'mL')]
    if sid == 'pot':
        ings = [(p['name'], p['qty'], p['unit']), (v['name'], v['qty'] + 40, 'g'), onion, (oil, 1, '小さじ')] + seas + [('水', water, 'mL')]
    method = (p['prep'] + v['prep'] + '玉ねぎを薄切りにする。' + f'{oil}で玉ねぎと{v["name"]}を炒め、{p["noun"]}を加えて表面の色が変わるまで焼く。'
              + clause.format(done=done))
    method_en = (f"{p['prep_en']} {v['prep_en']} Slice the onion thinly. Sauté the onion and {v['en']} in the {OIL_EN[oil]}, add the {p['noun_en']} and brown the surface. "
                 + clause_en.format(done_en=done_en))
    cuisine = 'eth' if sid == 'curry' else 'yo'
    return Dish('main', f'stew-{pid}-{vid}-{sid}', f"{p['title']}と{v['title']}の{tag}", 25, group_of(p), tidy(ings), method,
                f"{cap(p['en'])} and {v['en']} {with_en}", method_en, cuisine)


def stews():
    return [stew(pid, vid, sid) for pid, combos in STEW.items() for vid, sid in combos]


# ------------------------------------------------------------------ G. foil-baked fish
FOIL_TOP = {
    'butter': ('バターしょうゆ', 'with butter and soy sauce', 'wa', [('バター', 5, 'g'), ('しょうゆ', 1, '小さじ'), ('こしょう', 1, '振り')],
               'バター、しょうゆ、こしょうをのせる。', 'Top with the butter, soy sauce and pepper.'),
    'miso': ('みそバター風', 'with miso', 'wa', [('みそ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('酒', 1, '小さじ')],
             'みそ、みりん、酒を混ぜてのせる。', 'Mix the miso, mirin and sake and spread it on top.'),
    'ponzu': ('ポン酢', 'with ponzu', 'wa', [('ポン酢', 1, '大さじ')], 'ポン酢をかける。', 'Pour the ponzu over.'),
    'herb': ('レモンハーブ', 'with lemon and herbs', 'yo', [('レモン', 15, 'g'), ('ドライハーブ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
             'スライスしたレモンをのせ、ドライハーブ、塩、こしょうを振る。', 'Top with sliced lemon and sprinkle with dried herbs, salt and pepper.'),
    'cheese': ('トマトチーズ', 'with tomato and cheese', 'yo', [('トマト', 50, 'g'), ('ピザ用チーズ', 15, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
               '輪切りのトマトとチーズをのせ、塩とこしょうを振る。', 'Top with sliced tomato and cheese and sprinkle with salt and pepper.'),
}
FOIL = {  # protein: [(vegetable, topping)]
    'sk': [('shi', 'butter'), ('eno', 'miso'), ('cab', 'ponzu'), ('mai', 'herb'), ('zuc', 'cheese'), ('oni_s', 'butter')],
    'cod': [('shi', 'ponzu'), ('mai', 'butter'), ('cab', 'miso'), ('zuc', 'herb'), ('pap', 'cheese')],
    'bu': [('eno', 'ponzu'), ('neg', 'miso'), ('shi', 'butter')],
    'mk': [('pap', 'herb'), ('zuc', 'cheese'), ('shi', 'butter'), ('mai', 'ponzu')],
    'sh': [('mai', 'butter'), ('zuc', 'herb'), ('shi', 'ponzu')],
    'cb': [('shi', 'butter'), ('cab', 'cheese'), ('mai', 'ponzu')],
}


def foil(pid, vid, tid):
    p, v = PROT[pid], VEG[vid]
    tag, with_en, cuisine, seas, step, step_en = FOIL_TOP[tid]
    ings = [(p['name'], p['qty'], p['unit']), (v['name'], v['qty'], 'g')] + seas + [('水', 2, '大さじ')]
    method = (p['prep'] + v['prep'] + f'広げたアルミホイルに{v["name"]}と{p["noun"]}をのせ、' + step
              + 'ホイルをしっかり包む。フライパンに水を入れてホイルをのせ、ふたをして、' + p['noun'] + 'に中心まで火が通るまで蒸し焼きにする。')
    method_en = (f"{p['prep_en']} {v['prep_en']} Put the {v['en']} and {p['noun_en']} on a sheet of aluminum foil. {step_en} Wrap the foil tightly. "
                 f"Set the packet in a frying pan with the water, cover, and steam-fry until the {p['noun_en']} is cooked through to the center.")
    return Dish('main', f'foil-{pid}-{vid}-{tid}', f"{p['title']}と{v['title']}のホイル焼き {tag}", 15, group_of(p), tidy(ings), method,
                f"Foil-baked {p['en']} and {v['en']} {with_en}", method_en, cuisine)


def foils():
    return [foil(pid, vid, tid) for pid, combos in FOIL.items() for vid, tid in combos]


# ------------------------------------------------------------------ H. patties (hamburger, tsukune, meatballs, meatloaf-like)
ADDINS = {  # id: (ingredients, prep ja, prep en, title word, title en)
    'tofu': ([('木綿豆腐', 80, 'g')], '豆腐の水気をよく切る。', 'Drain the tofu well.', '豆腐入り', 'tofu'),
    'onion': ([('玉ねぎ', 40, 'g')], '玉ねぎをみじん切りにする。', 'Mince the onion.', '玉ねぎ入り', 'onion'),
    'renkon': ([('れんこん', 40, 'g')], 'れんこんを粗みじん切りにする。', 'Chop the lotus root coarsely.', 'れんこん入り', 'lotus root'),
    'shii': ([('しいたけ', 30, 'g')], 'しいたけをみじん切りにする。', 'Mince the shiitake.', 'きのこ入り', 'mushroom'),
    'hijiki': ([('ひじき', 3, 'g'), ('玉ねぎ', 30, 'g')], 'ひじきを水で戻して水気を切り、玉ねぎをみじん切りにする。', 'Rehydrate the hijiki in water and drain, and mince the onion.', 'ひじき入り', 'hijiki'),
    'nira': ([('ニラ', 20, 'g'), ('長ねぎ', 15, 'g')], 'ニラと長ねぎをみじん切りにする。', 'Mince the garlic chives and leek.', 'ニラ入り', 'garlic chive'),
    'cabbage': ([('キャベツ', 50, 'g')], 'キャベツをみじん切りにする。', 'Mince the cabbage.', 'キャベツ入り', 'cabbage'),
    'carrot': ([('にんじん', 30, 'g'), ('玉ねぎ', 30, 'g')], 'にんじんと玉ねぎをみじん切りにする。', 'Mince the carrot and onion.', '野菜入り', 'vegetable'),
}
PATTY_SAUCES = {
    'demi': ('デミ風ソース', 'with a demi-glace style sauce', 'yo', [('ケチャップ', 1, '大さじ'), ('ウスターソース', 1, '小さじ')],
             'ケチャップとウスターソースを加え、煮立てて軽く煮詰め、ソースにしてかける。', 'Add the ketchup and Worcestershire sauce, simmer briefly into a sauce and pour it over.'),
    'oroshi': ('おろしポン酢', 'with grated daikon and ponzu', 'wa', [('大根', 60, 'g'), ('ポン酢', 1, '大さじ')],
               'すりおろした大根にポン酢を混ぜ、のせる。', 'Mix grated daikon with the ponzu and spoon it on top.'),
    'teri': ('照り焼きだれ', 'in a teriyaki glaze', 'wa', [('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('砂糖', 0.5, '小さじ')],
             'しょうゆ、みりん、砂糖を加え、とろみが出るまで絡める。', 'Add the soy sauce, mirin and sugar and coat until slightly thickened.'),
    'tomato': ('トマトソース', 'in tomato sauce', 'yo', [('ホールトマト缶', 80, 'g'), ('コンソメ', 0.5, '小さじ')],
               'ホールトマトとコンソメを加え、崩しながら煮詰めてソースにする。', 'Add the whole tomatoes and bouillon and simmer, breaking up the tomatoes, into a sauce.'),
    'cheese': ('チーズのせ', 'topped with cheese', 'yo', [('スライスチーズ', 1, '枚'), ('ケチャップ', 1, '大さじ')],
               'ケチャップをかけ、チーズをのせてふたをし、チーズが溶けるまで温める。', 'Spoon over the ketchup, top with the cheese, cover, and heat until the cheese melts.'),
    'mushroom': ('きのこソース', 'with a mushroom sauce', 'yo', [('しめじ', 40, 'g'), ('しょうゆ', 1, '小さじ'), ('バター', 5, 'g')],
                 '同じフライパンで、ほぐしたしめじ、バター、しょうゆを炒めてソースにし、かける。', 'In the same pan, stir-fry separated shimeji with the butter and soy sauce into a sauce and pour it over.'),
}
PATTIES = [  # (protein, addin, shape, sauce)
    ('ag', 'onion', 'hamburg', 'demi'), ('ag', 'tofu', 'hamburg', 'oroshi'), ('ag', 'carrot', 'hamburg', 'tomato'), ('ag', 'shii', 'hamburg', 'mushroom'),
    ('ag', 'onion', 'hamburg', 'cheese'), ('mg', 'tofu', 'hamburg', 'demi'), ('mg', 'cabbage', 'hamburg', 'oroshi'), ('mg', 'renkon', 'hamburg', 'teri'),
    ('tg', 'tofu', 'hamburg', 'oroshi'), ('tg', 'shii', 'hamburg', 'mushroom'), ('tg', 'carrot', 'hamburg', 'tomato'), ('tg', 'hijiki', 'hamburg', 'teri'),
    ('tg', 'nira', 'tsukune', 'teri'), ('tg', 'renkon', 'tsukune', 'teri'), ('tg', 'onion', 'tsukune', 'oroshi'), ('tg', 'tofu', 'tsukune', 'teri'),
    ('mg', 'nira', 'tsukune', 'oroshi'), ('mg', 'hijiki', 'tsukune', 'teri'),
    ('ag', 'onion', 'meatball', 'tomato'), ('ag', 'carrot', 'meatball', 'demi'), ('tg', 'tofu', 'meatball', 'tomato'), ('mg', 'cabbage', 'meatball', 'teri'),
    ('tg', 'carrot', 'meatball', 'demi'), ('ag', 'shii', 'meatball', 'mushroom'),
]
SHAPES = {
    'hamburg': ('ハンバーグ', 'hamburger steak', 'yo', '小判形に成形し、真ん中を軽くくぼませる。', 'Shape into oval patties with a slight dip in the center.', 18),
    'tsukune': ('つくね', 'tsukune patties', 'wa', '平たい小判形に成形する。', 'Shape into flat oval patties.', 15),
    'meatball': ('ミートボール', 'meatballs', 'yo', '一口大の丸形に成形する。', 'Roll into bite-size balls.', 18),
}


def patty(pid, aid, shape, sid):
    p = PROT[pid]
    add, add_ja, add_en, add_title, add_title_en = ADDINS[aid]
    stag, with_en, scuis, sseas, sstep, sstep_en = PATTY_SAUCES[sid]
    ttag, ttag_en, tcuis, shape_ja, shape_en, minutes = SHAPES[shape]
    binder = ('パン粉', 2, '大さじ') if aid != 'tofu' else ('片栗粉', 1, '小さじ')
    ings = [(p['name'], p['qty'], p['unit'])] + add + [binder, ('塩', 0.4, 'g'), ('こしょう', 1, '振り'), ('油', 1, '小さじ')] + sseas
    method = (add_ja + f'ボウルに{p["noun"]}、' + ''.join([f'{n}、' for n, _, _ in add]) + f'{binder[0]}、塩、こしょうを入れ、粘りが出るまで混ぜる。'
              + shape_ja + '油を熱したフライパンで両面に焼き色をつけ、ふたをして弱火で中心まで火が通るまで蒸し焼きにする。' + sstep)
    method_en = (f"{add_en} Put the {p['noun_en']}, the prepared ingredients, the {'bread crumbs' if aid != 'tofu' else 'potato starch'}, salt and pepper in a bowl and mix until sticky. "
                 f"{shape_en} Brown both sides in a hot, oiled frying pan, then cover and steam-fry over low heat until cooked through to the center. {sstep_en}")
    cuisine = tcuis if tcuis == scuis or scuis == 'any' else ('yo' if 'yo' in (tcuis, scuis) else tcuis)
    return Dish('main', f'patty-{pid}-{aid}-{shape}-{sid}', f"{add_title}{p['title']}の{ttag} {stag}", minutes, '肉', tidy(ings), method,
                f"{cap(ttag_en)} of {p['en']} with {add_title_en} {with_en}", method_en, cuisine)


def patties():
    return [patty(*combo) for combo in PATTIES]


# ------------------------------------------------------------------ I. coated and pan-fried ("fried-style" with little oil)
COATS = {
    'karaage': ('唐揚げ風', 'karaage-style', 'wa', [('しょうゆ', 1, '小さじ'), ('酒', 1, '小さじ'), ('しょうが', 3, 'g'), ('片栗粉', 1, '大さじ'), ('油', 3, '小さじ')],
                '下味のしょうゆ、酒、すりおろしたしょうがをもみ込み、10分ほどおく。片栗粉をまぶし、油を熱したフライパンで、揚げ焼きにする。',
                'Rub in the soy sauce, sake and grated ginger and leave for about 10 minutes. Coat with potato starch and pan-fry in hot oil, turning, until golden.'),
    'panko': ('パン粉焼き', 'bread-crumb baked', 'yo', [('パン粉', 3, '大さじ'), ('粉チーズ', 1, '小さじ'), ('オリーブ油', 2, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
              '塩とこしょうを振る。パン粉、粉チーズ、オリーブ油を混ぜ、表面につける。トースターで、焼き色がつくまで焼く。',
              'Sprinkle with salt and pepper. Mix the bread crumbs, Parmesan and olive oil and press them onto the surface. Bake in a toaster oven until golden.'),
    'goma': ('ごま衣焼き', 'sesame-coated', 'wa', [('しょうゆ', 1, '小さじ'), ('白ごま', 2, '小さじ'), ('片栗粉', 1, '小さじ'), ('油', 2, '小さじ')],
             'しょうゆをもみ込み、片栗粉と白ごまを全体につける。油を熱したフライパンで両面をこんがり焼く。',
             'Rub in the soy sauce and coat with potato starch and sesame seeds. Brown both sides in hot oil in a frying pan.'),
    'curry': ('カレー竜田', 'curry tatsuta-style', 'eth', [('カレー粉', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('片栗粉', 1, '大さじ'), ('油', 3, '小さじ')],
              'カレー粉としょうゆをもみ込み、片栗粉をまぶす。油を熱したフライパンで、揚げ焼きにする。',
              'Rub in the curry powder and soy sauce and coat with potato starch. Pan-fry in hot oil, turning, until golden.'),
    'nanban': ('南蛮酢漬け', 'in nanban sweet-and-sour sauce', 'wa', [('片栗粉', 1, '小さじ'), ('油', 2, '小さじ'), ('酢', 2, '小さじ'), ('しょうゆ', 1, '小さじ'), ('砂糖', 1, '小さじ'), ('玉ねぎ', 40, 'g')],
               '酢、しょうゆ、砂糖を混ぜ、薄切りの玉ねぎを漬ける。片栗粉をまぶし、油を熱したフライパンで両面をこんがり焼き、熱いうちに漬け汁に加える。',
               'Mix the vinegar, soy sauce and sugar and marinate thinly sliced onion in it. Coat with potato starch, brown both sides in hot oil, and add to the marinade while hot.'),
    'mayopanko': ('マヨパン粉焼き', 'mayonnaise bread-crumb baked', 'yo', [('マヨネーズ', 1, '大さじ'), ('パン粉', 2, '大さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
                  '塩とこしょうを振り、マヨネーズを塗ってパン粉をのせる。トースターで、焼き色がつくまで焼く。',
                  'Sprinkle with salt and pepper, spread with the mayonnaise and top with the bread crumbs. Bake in a toaster oven until golden.'),
}
COATED = {
    'cb': ['karaage', 'panko', 'goma', 'curry', 'nanban', 'mayopanko'],
    'cm': ['karaage', 'panko', 'curry', 'nanban', 'mayopanko'],
    'cs': ['karaage', 'panko', 'goma', 'curry', 'mayopanko'],
    'pl': ['karaage', 'panko', 'goma', 'curry'],
    'ph': ['panko', 'karaage', 'mayopanko', 'goma'],
    'sk': ['panko', 'nanban', 'karaage', 'mayopanko'],
    'cod': ['panko', 'karaage', 'nanban', 'mayopanko'],
    'bu': ['karaage', 'nanban', 'goma'],
    'mk': ['panko', 'karaage', 'curry'],
    'sh': ['karaage', 'panko', 'mayopanko'],
    'sq': ['karaage', 'curry'],
}


def coated(pid, cid):
    p = PROT[pid]
    tag, tag_en, cuisine, seas, step, step_en = COATS[cid]
    done, done_en = cooked_phrase(p)
    ings = [(p['name'], p['qty'], p['unit'])] + seas
    bake = '中心まで火が通ったら取り出す。'
    method = p['prep'] + step + ('' if '焼き色がつくまで焼く' in step and 'トースター' in step else '') + f'{p["noun"]}の{bake}'
    method_en = f"{p['prep_en']} {step_en} Take it out when the {p['noun_en']} is cooked through to the center."
    minutes = 15 if cid in ('karaage', 'curry', 'goma') else 18
    return Dish('main', f'coat-{pid}-{cid}', f"{p['title']}の{tag}", minutes, group_of(p), tidy(ings), method,
                f"{cap(tag_en)} {p['en']}", method_en, cuisine)


def coateds():
    return [coated(pid, cid) for pid, cids in COATED.items() for cid in cids]


# ------------------------------------------------------------------ N. meat rolls
ROLL_VEG = {
    'asp': ('アスパラガス', 50, 'g', 'アスパラガスの根元を切り、半分に切る。', 'Trim the asparagus and cut it in half.', 'アスパラ巻き', 'asparagus'),
    'ing': ('さやいんげん', 50, 'g', 'さやいんげんのへたを取り、半分に切る。', 'Trim the green beans and cut them in half.', 'いんげん巻き', 'green bean'),
    'eno': ('えのき', 50, 'g', 'えのきの石づきを取り、ほぐす。', 'Trim the enoki and separate them.', 'えのき巻き', 'enoki'),
    'neg': ('長ねぎ', 40, 'g', '長ねぎを肉の幅に合わせて切る。', 'Cut the leek to the width of the meat.', 'ねぎ巻き', 'leek'),
    'oku': ('オクラ', 40, 'g', 'オクラのへたを取る。', 'Trim the okra.', 'オクラ巻き', 'okra'),
    'car': ('にんじん', 40, 'g', 'にんじんを細切りにする。', 'Cut the carrot into thin strips.', 'にんじん巻き', 'carrot'),
}
ROLL_STYLES = ['teri', 'ponzu', 'miso', 'shio']
ROLLS = [('pl', 'asp', 'teri'), ('pl', 'ing', 'ponzu'), ('pl', 'eno', 'miso'), ('pl', 'neg', 'shio'), ('pl', 'oku', 'teri'), ('pl', 'car', 'ponzu'),
         ('pk', 'asp', 'miso'), ('pk', 'eno', 'teri'), ('pk', 'ing', 'shio'), ('pk', 'neg', 'ponzu'), ('pk', 'oku', 'miso'), ('pk', 'car', 'teri'),
         ('cb', 'asp', 'shio'), ('cb', 'eno', 'ponzu'), ('cb', 'ing', 'teri'), ('cb', 'oku', 'miso')]


def roll(pid, vid, gid):
    p = PROT[pid]
    vname, vqty, vunit, vprep, vprep_en, vtitle, ven = ROLL_VEG[vid]
    tag, tag_en, cuisine, seas, step, step_en = GRILL_STYLES[gid]
    ings = [(p['name'], p['qty'], p['unit']), (vname, vqty, 'g'), ('油', 1, '小さじ')] + seas
    method = (p['prep'].replace('切る', '広げる').replace('そぎ切りにする', '薄く広げる') if False else '')
    method = (vprep + f'{p["noun"]}を広げ、{vname}をのせて巻く。油を熱したフライパンに巻き終わりを下にして入れ、転がしながら焼き、中心まで火が通るまで焼く。' + step)
    method_en = (f"{vprep_en} Lay out the {p['noun_en']} slices, put the {ven} on them and roll them up. Place the rolls seam side down in a hot, oiled frying pan "
                 f"and cook, turning, until cooked through to the center. {step_en}")
    pt = {'pl': '豚ロース', 'pk': '豚こま', 'cb': '鶏むね'}[pid]
    return Dish('main', f'roll-{pid}-{vid}-{gid}', f"{pt}肉の{vtitle} {tag}", 14, '肉', tidy(ings), method,
                f"{cap(p['en'])} rolls with {ven}, {tag_en.replace('-', ' ')} style", method_en, cuisine)


def rolls():
    return [roll(*combo) for combo in ROLLS]
