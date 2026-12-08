"""One-plate dishes, part 2: curry rice, omelet rice, pilaf, risotto, gratin, tacos rice, gapao, bibimbap."""
from catalog_core import Dish
from catalog_parts import PROT, VEG, fry_clause, cooked_phrase
from catalog_main1 import tidy, cap, group_of, OIL_EN
from catalog_complete1 import complete, WARM_RICE, WARM_RICE_EN, RICE_TYPES, RICE_EN, RICE_TITLE

# ------------------------------------------------------------------ curry rice (roux-free: curry powder, flour and ketchup)
CURRY_VEG = {
    'nas': ('なす', 70, 'なす', 'eggplant', 'なすを乱切りにして水にさらし、水気を切る。', 'Cut the eggplant into chunks, soak in water and drain.'),
    'zuc': ('ズッキーニ', 70, 'ズッキーニ', 'zucchini', 'ズッキーニを半月切りにする。', 'Cut the zucchini into half-moons.'),
    'tom': ('トマト', 100, 'トマト', 'tomato', 'トマトをざく切りにする。', 'Chop the tomato.'),
    'spi': ('ほうれん草', 60, 'ほうれん草', 'spinach', 'ほうれん草を3cmに切る。', 'Cut the spinach into 3 cm lengths.'),
    'kab': ('かぼちゃ', 80, 'かぼちゃ', 'pumpkin', 'かぼちゃを一口大に切る。', 'Cut the pumpkin into bite-size pieces.'),
    'car': ('にんじん', 40, 'にんじん', 'carrot', 'にんじんを乱切りにする。', 'Cut the carrot into chunks.'),
    'mush': ('しめじ', 50, 'きのこ', 'mushroom', 'しめじの石づきを取り、ほぐす。', 'Trim the shimeji and separate them.'),
    'pap': ('パプリカ', 60, 'パプリカ', 'bell pepper', 'パプリカを角切りにする。', 'Dice the bell pepper.'),
    'oku': ('オクラ', 40, 'オクラ', 'okra', 'オクラのへたを取り、斜めに切る。', 'Trim the okra and cut it diagonally.'),
    'jag': ('じゃがいも', 80, 'じゃがいも', 'potato', 'じゃがいもを一口大に切って水にさらす。', 'Cut the potato into bite-size pieces and soak in water.'),
    'cab': ('キャベツ', 80, 'キャベツ', 'cabbage', 'キャベツをざく切りにする。', 'Chop the cabbage.'),
    'bro': ('ブロッコリー', 50, 'ブロッコリー', 'broccoli', 'ブロッコリーを小房に分ける。', 'Break the broccoli into small florets.'),
}
CURRY_PROT = {  # protein: (ingredients, prep ja, prep en, fry ja, fry en, done ja, done en, title, title en, group)
    'cm': ([('鶏もも肉', 70, 'g')], '鶏肉を一口大に切る。', 'Cut the chicken into bite-size pieces.', '鶏肉を加えて炒め、色が変わるまで焼き、', 'Add the chicken and brown it until it changes color. ', '中心まで火が通る', 'cooked through to the center', 'チキン', 'Chicken', '肉'),
    'cb': ([('鶏むね肉', 70, 'g')], '鶏肉を一口大のそぎ切りにする。', 'Cut the chicken into bite-size slices.', '鶏肉を加えて炒め、色が変わるまで焼き、', 'Add the chicken and brown it until it changes color. ', '中心まで火が通る', 'cooked through to the center', 'チキン', 'Chicken', '肉'),
    'pk': ([('豚こま肉', 70, 'g')], '豚肉を食べやすく切る。', 'Cut the pork into bite-size pieces.', '豚肉を加えて炒め、色が変わるまで焼き、', 'Add the pork and brown it until it changes color. ', '中心まで火が通る', 'cooked through to the center', 'ポーク', 'Pork', '肉'),
    'ag': ([('合いびき肉', 70, 'g')], '', '', 'ひき肉を加えてほぐしながら炒め、色が変わり火が通るまで焼き、', 'Add the ground meat and stir-fry, breaking it up, until it changes color and is cooked through. ', '火が通る', 'cooked through', 'キーマ', 'Keema', '肉'),
    'tg': ([('鶏ひき肉', 70, 'g')], '', '', 'ひき肉を加えてほぐしながら炒め、色が変わり火が通るまで焼き、', 'Add the ground chicken and stir-fry, breaking it up, until it changes color and is cooked through. ', '火が通る', 'cooked through', 'キーマ', 'Keema', '肉'),
    'sh': ([('むきえび', 60, 'g')], 'えびの水気を拭く。', 'Pat the shrimp dry.', '', '', '色が変わり中心まで火が通る', 'cooked through to the center', 'えび', 'Shrimp', '魚'),
    'tn': ([('ツナ水煮缶', 60, 'g')], 'ツナの汁気を切る。', 'Drain the tuna.', '', '', '温まる', 'heated through', 'ツナ', 'Tuna', '魚'),
    'sa': ([('さば水煮缶', 80, 'g')], 'さばの汁気を軽く切る。', 'Lightly drain the mackerel.', '', '', '温まる', 'heated through', 'さば缶', 'Canned mackerel', '魚'),
    'bean': ([('ひよこ豆水煮', 80, 'g')], '', '', '', '', '温まる', 'heated through', '豆', 'Chickpea', '豆'),
    'mixbean': ([('ミックスビーンズ', 80, 'g')], '', '', '', '', '温まる', 'heated through', 'ビーンズ', 'Mixed bean', '豆'),
    'tofu': ([('木綿豆腐', 120, 'g')], '豆腐の水気を切り、一口大に切る。', 'Drain the tofu and cut it into bite-size pieces.', '', '', '温まる', 'heated through', '豆腐', 'Tofu', '豆'),
}
CURRIES = [('cm', 'nas'), ('cm', 'tom'), ('cm', 'spi'), ('cm', 'kab'), ('cb', 'zuc'), ('cb', 'mush'), ('cb', 'bro'), ('pk', 'car'), ('pk', 'cab'),
           ('pk', 'jag'), ('ag', 'nas'), ('ag', 'tom'), ('ag', 'pap'), ('tg', 'oku'), ('tg', 'spi'), ('sh', 'tom'), ('sh', 'zuc'), ('tn', 'nas'),
           ('tn', 'spi'), ('sa', 'tom'), ('sa', 'oku'), ('bean', 'kab'), ('bean', 'spi'), ('mixbean', 'tom'), ('mixbean', 'zuc'), ('tofu', 'nas'), ('tofu', 'mush')]


def curry(pid, vid, ri=0):
    pi, pprep, pprep_en, fry, fry_en, done, done_en, ptitle, ptitle_en, group = CURRY_PROT[pid]
    vname, vqty, vtitle, ven, vprep, vprep_en = CURRY_VEG[vid]
    rice = RICE_TYPES[ri]
    keema = pid in ('ag', 'tg')
    ings = [(rice, 150, 'g')] + pi + [(vname, vqty, 'g'), ('玉ねぎ', 50, 'g'), ('油', 1, '小さじ'), ('カレー粉', 1.5, '小さじ'), ('小麦粉', 1, '大さじ'),
                                      ('ケチャップ', 1, '大さじ'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('水', 150, 'mL')]
    method = (WARM_RICE + pprep + vprep + '玉ねぎを薄切りにする。' + '油を熱した鍋で玉ねぎを炒め、' + fry + f'{vname}を加えて炒める。'
              + ('' if fry else 'ここで具を加える。' if False else '') + '小麦粉とカレー粉を振ってなじませ、水、ケチャップ、コンソメ、塩を加える。'
              + ('' if fry else {'sh': 'えび', 'tn': 'ツナ', 'sa': 'さば', 'bean': 'ひよこ豆', 'mixbean': 'ミックスビーンズ', 'tofu': '豆腐'}[pid] + 'を加え、')
              + f'ふたをして、野菜がやわらかくなり{done}まで煮込む。' + '温かいご飯にかける。')
    method_en = (WARM_RICE_EN + ' ' + pprep_en + ' ' + vprep_en + ' Slice the onion thinly. Sauté the onion in a hot, oiled pot. ' + fry_en + f'Add the {ven} and stir-fry. '
                 'Sprinkle in the flour and curry powder and mix, then add the water, ketchup, bouillon and salt. '
                 + ('' if fry else f'Add the {ptitle_en.lower()}. ') + f'Cover and simmer until the vegetables are tender and it is {done_en}. Serve over warm rice.')
    rice_t = RICE_TITLE[rice]
    title = f"{rice_t}{ptitle}と{vtitle}の{'キーマ' if keema and False else ''}カレーライス" if not keema else f"{rice_t}{vtitle}入りキーマカレー"
    title_en = (f"{cap(ptitle_en) if not keema else 'Keema'} curry with {ven}" if not keema else f"Keema curry with {ven}") + ('' if rice == 'ご飯' else f' on {RICE_EN[rice]}')
    d = Dish('main', f'curry-{pid}-{vid}-{ri}', title, 22, group, tidy(ings), method.replace('  ', ' '), title_en, method_en.replace('  ', ' '), 'eth' if keema else 'yo')
    d.flags |= {'lunch'}
    return complete(d)


def curries():
    out = []
    for i, (pid, vid) in enumerate(CURRIES):
        out.append(curry(pid, vid, 0 if i % 4 else 1))
    return out


# ------------------------------------------------------------------ other rice dishes (handwritten specs)
OTHER = []


def add(id_, title, title_en, ings, method, method_en, cuisine, group, minutes=15, flags=('lunch',)):
    d = Dish('main', id_, title, minutes, group, tidy(ings), method, title_en, method_en, cuisine)
    d.flags |= set(flags)
    OTHER.append(complete(d))


def other_rice():
    OTHER.clear()
    # omelet rice (chicken rice with ketchup, wrapped in a thin omelet)
    for key, prot, ptitle, ptitle_en, prep, prep_en, fry, fry_en, group in [
        ('chicken', ('鶏もも肉', 50, 'g'), '鶏肉', 'chicken', '鶏肉を1cm角に切る。', 'Cut the chicken into 1 cm cubes.', '鶏肉を炒め、色が変わり中心まで火が通ったら', 'Stir-fry the chicken until it changes color and is cooked through to the center, then ', '肉'),
        ('ham', ('ハム', 25, 'g'), 'ハム', 'ham', 'ハムを角切りにする。', 'Dice the ham.', 'ハムを加えて炒め、', 'Add the ham and stir-fry, then ', '肉'),
        ('shrimp', ('むきえび', 50, 'g'), 'えび', 'shrimp', 'えびの水気を拭く。', 'Pat the shrimp dry.', 'えびを炒め、色が変わり中心まで火が通ったら', 'Stir-fry the shrimp until they change color and are cooked through to the center, then ', '魚'),
        ('tuna', ('ツナ水煮缶', 40, 'g'), 'ツナ', 'tuna', 'ツナの汁気を切る。', 'Drain the tuna.', 'ツナを加えて炒め、', 'Add the tuna and stir-fry, then ', '魚'),
    ]:
        add(f'omurice-{key}', f'{ptitle}入りオムライス', f'Omelet rice with {ptitle_en}',
            [('ご飯', 150, 'g'), prot, ('玉ねぎ', 40, 'g'), ('卵', 2, '個'), ('牛乳', 20, 'mL'), ('油', 2, '小さじ'), ('ケチャップ', 2, '大さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
            prep + '玉ねぎをみじん切りにする。' + WARM_RICE + '油を熱したフライパンで玉ねぎを炒め、' + fry + 'ご飯とケチャップの半量を加えて炒め、塩とこしょうで味を調えて器に盛る。'
            '卵、牛乳を混ぜ、油を熱したフライパンに流し入れ、卵に火が通るまで焼いて、ご飯にのせる。残りのケチャップをかける。',
            prep_en + ' Mince the onion. ' + WARM_RICE_EN + ' Sauté the onion in a hot, oiled frying pan, ' + fry_en + 'add the rice and half the ketchup and stir-fry, season with salt and pepper and put it on a plate. '
            'Mix the eggs with the milk, pour into a hot, oiled frying pan, cook until the egg is set, and lay it over the rice. Top with the remaining ketchup.',
            'yo', group, 18)
    # pilaf and flavored rice
    add('pilaf-shrimp', 'えびとブロッコリーのピラフ', 'Shrimp and broccoli pilaf',
        [('ご飯', 150, 'g'), ('むきえび', 50, 'g'), ('ブロッコリー', 40, 'g'), ('玉ねぎ', 30, 'g'), ('バター', 5, 'g'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
        'えびの水気を拭き、ブロッコリーを小さく分け、玉ねぎをみじん切りにする。' + WARM_RICE + 'バターを溶かしたフライパンで玉ねぎとえびを炒め、えびの色が変わり中心まで火が通ったら、ご飯とブロッコリーを加えて炒め、コンソメ、塩、こしょうで味を調える。',
        'Pat the shrimp dry, break the broccoli into small pieces and mince the onion. ' + WARM_RICE_EN + ' Melt the butter in a frying pan and sauté the onion and shrimp until the shrimp change color and are cooked through to the center, then add the rice and broccoli, stir-fry, and season with the bouillon, salt and pepper.',
        'yo', '魚', 14)
    add('pilaf-chicken-corn', '鶏肉とコーンのバターライス', 'Chicken and corn butter rice',
        [('ご飯', 150, 'g'), ('鶏むね肉', 60, 'g'), ('とうもろこし缶', 40, 'g'), ('バター', 5, 'g'), ('塩', 0.4, 'g'), ('こしょう', 1, '振り'), ('しょうゆ', 0.5, '小さじ')],
        '鶏肉を1cm角に切り、コーンの汁気を切る。' + WARM_RICE + 'バターを溶かしたフライパンで鶏肉を炒め、色が変わり中心まで火が通ったら、コーンとご飯を加えて炒め、塩、こしょう、しょうゆで味を調える。',
        'Cut the chicken into 1 cm cubes and drain the corn. ' + WARM_RICE_EN + ' Melt the butter in a frying pan and stir-fry the chicken until it changes color and is cooked through to the center, then add the corn and rice, stir-fry, and season with the salt, pepper and soy sauce.',
        'yo', '肉', 14)
    add('garlic-rice-bacon', 'ベーコンとほうれん草のガーリックライス', 'Garlic rice with bacon and spinach',
        [('ご飯', 150, 'g'), ('ベーコン', 20, 'g'), ('ほうれん草', 40, 'g'), ('にんにく', 3, 'g'), ('オリーブ油', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('しょうゆ', 0.5, '小さじ')],
        'ベーコンを細切り、ほうれん草を3cmに切り、にんにくを薄切りにする。' + WARM_RICE + 'オリーブ油と、にんにくを弱火で熱し、香りが出たらベーコンを炒めて火を通す。ほうれん草とご飯を加えて炒め、塩、こしょう、しょうゆで味を調える。',
        'Cut the bacon into strips and the spinach into 3 cm lengths and slice the garlic. ' + WARM_RICE_EN + ' Heat the olive oil and garlic over low heat until fragrant, then cook the bacon through. Add the spinach and rice, stir-fry, and season with the salt, pepper and soy sauce.',
        'yo', '肉', 12)
    add('dry-curry', 'ドライカレー', 'Dry curry rice',
        [('ご飯', 150, 'g'), ('合いびき肉', 60, 'g'), ('玉ねぎ', 40, 'g'), ('にんじん', 20, 'g'), ('ピーマン', 20, 'g'), ('油', 1, '小さじ'), ('カレー粉', 1, '小さじ'), ('ケチャップ', 1, '大さじ'), ('ウスターソース', 0.5, '小さじ'), ('塩', 0.3, 'g')],
        '玉ねぎ、にんじん、ピーマンをみじん切りにする。' + WARM_RICE + '油を熱したフライパンでひき肉をほぐしながら炒め、色が変わり火が通ったら、野菜を加えて炒める。カレー粉、ケチャップ、ウスターソース、塩で味を調え、ご飯を加えて炒め合わせる。',
        'Mince the onion, carrot and green pepper. ' + WARM_RICE_EN + ' Stir-fry the ground meat in a hot, oiled frying pan, breaking it up, until it changes color and is cooked through, then add the vegetables and stir-fry. Season with the curry powder, ketchup, Worcestershire sauce and salt, add the rice, and stir-fry together.',
        'eth', '肉', 15)
    add('chicken-rice', '野菜たっぷりチキンライス', 'Chicken rice with plenty of vegetables',
        [('ご飯', 150, 'g'), ('鶏もも肉', 50, 'g'), ('玉ねぎ', 40, 'g'), ('にんじん', 20, 'g'), ('ピーマン', 20, 'g'), ('油', 1, '小さじ'), ('ケチャップ', 2, '大さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
        '鶏肉を1cm角に切り、玉ねぎ、にんじん、ピーマンをみじん切りにする。' + WARM_RICE + '油を熱したフライパンで鶏肉を炒め、色が変わり中心まで火が通ったら、野菜を加えて炒める。ご飯とケチャップを加えて炒め合わせ、塩とこしょうで味を調える。',
        'Cut the chicken into 1 cm cubes and mince the onion, carrot and green pepper. ' + WARM_RICE_EN + ' Stir-fry the chicken in a hot, oiled frying pan until it changes color and is cooked through to the center, then add the vegetables and stir-fry. Add the rice and ketchup, stir-fry together, and season with salt and pepper.',
        'yo', '肉', 15)
    # tacos rice, gapao, bibimbap, loco moco style
    add('taco-rice', 'タコライス', 'Taco rice',
        [('ご飯', 150, 'g'), ('合いびき肉', 70, 'g'), ('玉ねぎ', 30, 'g'), ('トマト', 60, 'g'), ('レタス', 40, 'g'), ('ピザ用チーズ', 15, 'g'), ('油', 1, '小さじ'), ('ケチャップ', 1, '大さじ'), ('カレー粉', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
        '玉ねぎをみじん切り、トマトを角切り、レタスを細切りにする。' + WARM_RICE + '油を熱したフライパンで玉ねぎとひき肉をほぐしながら炒め、色が変わり火が通ったら、ケチャップ、カレー粉、塩、こしょうで味を調える。ご飯に肉、レタス、トマト、チーズをのせる。',
        'Mince the onion, dice the tomato and shred the lettuce. ' + WARM_RICE_EN + ' Stir-fry the onion and ground meat in a hot, oiled frying pan, breaking it up, until the meat changes color and is cooked through, and season with the ketchup, curry powder, salt and pepper. Top the rice with the meat, lettuce, tomato and cheese.',
        'eth', '肉', 15)
    add('gapao', '鶏ひき肉のガパオ風ライス', 'Gapao-style ground chicken rice',
        [('ご飯', 150, 'g'), ('鶏ひき肉', 80, 'g'), ('パプリカ', 40, 'g'), ('玉ねぎ', 30, 'g'), ('卵', 1, '個'), ('油', 2, '小さじ'), ('ナンプラー', 1, '小さじ'), ('オイスターソース', 0.5, '小さじ'), ('砂糖', 0.5, '小さじ'), ('ドライハーブ', 0.5, '小さじ'), ('こしょう', 1, '振り')],
        'パプリカを角切り、玉ねぎを薄切りにする。' + WARM_RICE + '油を熱したフライパンで卵を両面焼いて、固めの目玉焼きにして取り出す。同じフライパンにひき肉を入れてほぐしながら炒め、色が変わり火が通ったら、野菜を加えて炒める。ナンプラー、オイスターソース、砂糖、ドライハーブ、こしょうを加えて炒め合わせ、ご飯と目玉焼きをのせる。',
        'Dice the bell pepper and slice the onion. ' + WARM_RICE_EN + ' Fry the egg on both sides in a hot, oiled frying pan until firm and take it out. In the same pan, stir-fry the ground chicken, breaking it up, until it changes color and is cooked through, then add the vegetables and stir-fry. Add the fish sauce, oyster sauce, sugar, dried herbs and pepper, stir-fry together, and top the rice with the meat and the fried egg.',
        'eth', '肉', 15)
    add('bibimbap', 'ひき肉とナムルのビビンバ風', 'Bibimbap-style rice with ground meat and namul',
        [('ご飯', 150, 'g'), ('鶏ひき肉', 60, 'g'), ('もやし', 50, 'g'), ('ほうれん草', 40, 'g'), ('にんじん', 20, 'g'), ('卵', 1, '個'), ('ごま油', 2, '小さじ'), ('しょうゆ', 1, '小さじ'), ('コチュジャン', 0.5, '小さじ'), ('砂糖', 0.5, '小さじ'), ('白ごま', 0.5, '小さじ'), ('塩', 0.3, 'g')],
        'もやしを洗い、ほうれん草を3cmに切り、にんじんを細切りにする。' + WARM_RICE + '野菜を耐熱容器に入れ、ふんわりラップをして電子レンジでやわらかくなるまで加熱し、水気を切って、ごま油の半量と塩、白ごまで和える。'
        'フライパンに残りのごま油を熱し、ひき肉をほぐしながら炒めて、色が変わり火が通ったら、しょうゆ、コチュジャン、砂糖を加えて絡める。別に卵を固めの目玉焼きにする。ご飯にナムル、肉、目玉焼きをのせる。',
        'Wash the bean sprouts, cut the spinach into 3 cm lengths and cut the carrot into strips. ' + WARM_RICE_EN + ' Put the vegetables in a heatproof bowl, cover loosely with plastic wrap, microwave until tender, drain, and toss with half the sesame oil, the salt and sesame seeds. '
        'Heat the rest of the sesame oil in a frying pan and stir-fry the ground chicken, breaking it up, until it changes color and is cooked through, then add the soy sauce, gochujang and sugar and coat. Fry the egg firm. Top the rice with the namul, meat and fried egg.',
        'kr', '肉', 18)
    add('loco-moco', 'ハンバーグのロコモコ風', 'Loco moco-style hamburger steak rice',
        [('ご飯', 150, 'g'), ('合いびき肉', 80, 'g'), ('木綿豆腐', 40, 'g'), ('玉ねぎ', 30, 'g'), ('パン粉', 1, '大さじ'), ('卵', 1, '個'), ('レタス', 30, 'g'), ('油', 2, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('ケチャップ', 1, '大さじ'), ('ウスターソース', 1, '小さじ')],
        '豆腐の水気を切り、玉ねぎをみじん切り、レタスをちぎる。' + WARM_RICE + 'ボウルにひき肉、豆腐、玉ねぎ、パン粉、塩、こしょうを入れ、粘りが出るまで混ぜて小判形にする。油を熱したフライパンで両面に焼き色をつけ、ふたをして弱火で中心まで火が通るまで蒸し焼きにする。'
        'ケチャップとウスターソースを加えて軽く煮詰める。別に卵を焼いて固めの目玉焼きにする。ご飯にレタス、ハンバーグ、目玉焼きをのせる。',
        'Drain the tofu, mince the onion and tear the lettuce. ' + WARM_RICE_EN + ' Mix the ground meat, tofu, onion, bread crumbs, salt and pepper in a bowl until sticky and shape into an oval patty. Brown both sides in a hot, oiled frying pan, then cover and steam-fry over low heat until cooked through to the center. '
        'Add the ketchup and Worcestershire sauce and simmer briefly. Fry the egg firm. Top the rice with the lettuce, patty and fried egg.',
        'yo', '肉', 20)
    # risotto and gratin (rice, milk, cheese)
    for key, title, en, extra, prep, prep_en, cook, cook_en, group in [
        ('mushroom', 'きのこのチーズリゾット', 'Mushroom and cheese risotto', [('しめじ', 40, 'g'), ('しいたけ', 30, 'g')], 'しめじをほぐし、しいたけを薄切りにする。', 'Separate the shimeji and slice the shiitake.', 'きのこを炒め、', 'sauté the mushrooms, and ', '豆'),
        ('salmon', '鮭とほうれん草のクリームリゾット', 'Salmon and spinach cream risotto', [('生鮭', 70, 'g'), ('ほうれん草', 40, 'g')], '鮭を一口大に切り、ほうれん草を3cmに切る。', 'Cut the salmon into bite-size pieces and the spinach into 3 cm lengths.', '鮭を炒めて色が変わるまで焼き、', 'cook the salmon until it changes color, and ', '魚'),
        ('tuna-tomato', 'ツナとトマトのリゾット', 'Tuna and tomato risotto', [('ツナ水煮缶', 50, 'g'), ('トマト', 80, 'g')], 'ツナの汁気を切り、トマトを角切りにする。', 'Drain the tuna and dice the tomato.', 'トマトを炒め、', 'sauté the tomato, and ', '魚'),
        ('chicken-broccoli', '鶏肉とブロッコリーのリゾット', 'Chicken and broccoli risotto', [('鶏むね肉', 60, 'g'), ('ブロッコリー', 40, 'g')], '鶏肉を1cm角に切り、ブロッコリーを小さく分ける。', 'Cut the chicken into 1 cm cubes and break the broccoli into small pieces.', '鶏肉を炒め、色が変わり中心まで火が通ったら', 'stir-fry the chicken until it changes color and is cooked through to the center, and ', '肉'),
    ]:
        add(f'risotto-{key}', title, en,
            [('ご飯', 120, 'g')] + extra + [('バター', 5, 'g'), ('牛乳', 100, 'mL'), ('コンソメ', 0.5, '小さじ'), ('ピザ用チーズ', 15, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('水', 80, 'mL')],
            prep + WARM_RICE + 'バターを溶かした鍋で' + cook + 'ご飯、水、コンソメ、牛乳を加えて、ご飯がやわらかくなり具に中まで火が通るまで煮る。チーズ、塩、こしょうを加えて混ぜる。沸騰させすぎない。',
            prep_en + ' ' + WARM_RICE_EN + ' Melt the butter in a pot, ' + cook_en + 'add the rice, water, bouillon and milk and simmer until the rice is soft and the ingredients are cooked through. Stir in the cheese, salt and pepper. Do not let it boil hard.',
            'yo', group, 18)
    for key, title, en, extra, prep, prep_en, group in [
        ('shrimp', 'えびとブロッコリーのドリア', 'Shrimp and broccoli doria', [('むきえび', 50, 'g'), ('ブロッコリー', 40, 'g')], 'えびの水気を拭き、ブロッコリーを小さく分ける。', 'Pat the shrimp dry and break the broccoli into small pieces.', '魚'),
        ('chicken', '鶏肉ときのこのドリア', 'Chicken and mushroom doria', [('鶏むね肉', 60, 'g'), ('しめじ', 40, 'g')], '鶏肉を1cm角に切り、しめじをほぐす。', 'Cut the chicken into 1 cm cubes and separate the shimeji.', '肉'),
        ('tuna', 'ツナとほうれん草のドリア', 'Tuna and spinach doria', [('ツナ水煮缶', 50, 'g'), ('ほうれん草', 40, 'g')], 'ツナの汁気を切り、ほうれん草を3cmに切る。', 'Drain the tuna and cut the spinach into 3 cm lengths.', '魚'),
    ]:
        raw = key in ('shrimp', 'chicken')
        add(f'doria-{key}', title, en,
            [('ご飯', 150, 'g')] + extra + [('バター', 5, 'g'), ('小麦粉', 1, '大さじ'), ('牛乳', 120, 'mL'), ('ピザ用チーズ', 20, 'g'), ('塩', 0.4, 'g'), ('こしょう', 1, '振り')],
            prep + WARM_RICE + 'バターを溶かした鍋で具を炒め、' + ('中心まで火が通ったら、' if raw else '') + '小麦粉を振ってなじませ、牛乳を少しずつ加えてとろみが出るまで煮る。塩、こしょうで味を調える。'
            '耐熱皿にご飯を盛ってソースをかけ、チーズをのせ、トースターでチーズが溶けて焼き色がつくまで焼く。',
            prep_en + ' ' + WARM_RICE_EN + ' Melt the butter in a pot and stir-fry the ingredients' + (' until cooked through to the center' if raw else '')
            + ', sprinkle in the flour and mix, then add the milk a little at a time and simmer until thickened. Season with salt and pepper. Put the rice in a heatproof dish, pour over the sauce, top with the cheese, and bake in a toaster oven until the cheese melts and browns.',
            'yo', group, 22)
    # other rice-based one-plate dishes
    add('hayashi-beef', '牛肉と玉ねぎのハヤシライス', 'Beef and onion hayashi rice',
        [('ご飯', 150, 'g'), ('牛もも肉', 70, 'g'), ('玉ねぎ', 60, 'g'), ('しめじ', 30, 'g'), ('油', 1, '小さじ'), ('小麦粉', 1, '大さじ'), ('ケチャップ', 1.5, '大さじ'), ('ウスターソース', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('水', 150, 'mL')],
        '牛肉を食べやすく切り、玉ねぎを薄切り、しめじをほぐす。' + WARM_RICE + '油を熱した鍋で玉ねぎとしめじを炒め、牛肉を加えて色が変わるまで炒める。小麦粉を振ってなじませ、水、ケチャップ、ウスターソース、塩を加えて、牛肉の中心まで火が通りとろみがつくまで煮る。こしょうで味を調え、ご飯にかける。',
        'Cut the beef into bite-size pieces, slice the onion and separate the shimeji. ' + WARM_RICE_EN + ' Sauté the onion and shimeji in a hot, oiled pot, add the beef and stir-fry until it changes color. Sprinkle in the flour and mix, add the water, ketchup, Worcestershire sauce and salt, and simmer until the beef is cooked through to the center and the sauce thickens. Season with pepper and pour over the rice.',
        'yo', '肉', 22)
    add('stew-rice-chicken', '鶏肉と野菜のクリームシチューライス', 'Creamy chicken and vegetable stew over rice',
        [('ご飯', 150, 'g'), ('鶏もも肉', 60, 'g'), ('じゃがいも', 60, 'g'), ('にんじん', 30, 'g'), ('玉ねぎ', 40, 'g'), ('ブロッコリー', 30, 'g'), ('バター', 5, 'g'), ('小麦粉', 1, '大さじ'), ('牛乳', 150, 'mL'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('水', 100, 'mL')],
        '鶏肉と野菜を一口大に切る。' + WARM_RICE + 'バターを溶かした鍋で鶏肉と野菜を炒め、小麦粉を振ってなじませる。水とコンソメを加え、ふたをして、野菜がやわらかく鶏肉の中心まで火が通るまで煮る。牛乳を加えて温め、塩とこしょうで味を調え、ご飯にかける。沸騰させすぎない。',
        'Cut the chicken and vegetables into bite-size pieces. ' + WARM_RICE_EN + ' Melt the butter in a pot and stir-fry the chicken and vegetables, then sprinkle in the flour and mix. Add the water and bouillon, cover, and simmer until the vegetables are tender and the chicken is cooked through to the center. Add the milk and heat through without boiling hard, season with salt and pepper, and pour over the rice.',
        'yo', '肉', 25)
    add('katsu-free-don', '鶏むね肉のパン粉焼き丼', 'Baked bread-crumb chicken rice bowl',
        [('ご飯', 150, 'g'), ('鶏むね肉', 90, 'g'), ('パン粉', 3, '大さじ'), ('オリーブ油', 2, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('キャベツ', 40, 'g'), ('ウスターソース', 1, '小さじ'), ('ケチャップ', 1, '大さじ')],
        '鶏肉を薄めのそぎ切りにして塩とこしょうを振る。パン粉とオリーブ油を混ぜて鶏肉につけ、トースターで焼き色がつき中心まで火が通るまで焼く。キャベツをせん切りにする。' + WARM_RICE + 'ご飯にキャベツと鶏肉をのせ、ウスターソースとケチャップを混ぜてかける。',
        'Cut the chicken into thin slices and sprinkle with salt and pepper. Mix the bread crumbs and olive oil, press them onto the chicken, and bake in a toaster oven until golden and cooked through to the center. Shred the cabbage. ' + WARM_RICE_EN + ' Put the cabbage and chicken on the rice and pour over the Worcestershire sauce mixed with the ketchup.',
        'yo', '肉', 18)
    add('chazuke-shirasu-ume', 'しらすと梅のお茶漬け風', 'Rice with baby sardines and pickled plum in hot tea',
        [('ご飯', 120, 'g'), ('しらす', 10, 'g'), ('梅干し', 1, '個'), ('焼きのり', 1, '枚'), ('水', 150, 'mL'), ('しょうゆ', 0.5, '小さじ'), ('和風だし', 0.5, '小さじ')],
        WARM_RICE + '鍋に水と和風だしを入れて温める。器にご飯を盛り、しらす、種を除いてたたいた梅干し、ちぎった焼きのりをのせ、温めただしをかけ、しょうゆを垂らす。',
        WARM_RICE_EN + ' Heat the water with the dashi granules. Put the rice in a bowl, top with the baby sardines, mashed pickled plum (stone removed) and torn nori, pour over the hot dashi and add a few drops of soy sauce.',
        'wa', '魚', 8)
    add('yaki-onigiri-bowl', '焼きおにぎり風の鶏そぼろご飯', 'Chicken soboro rice with a toasted-rice finish',
        [('ご飯', 150, 'g'), ('鶏ひき肉', 70, 'g'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('ごま油', 1, '小さじ'), ('小ねぎ', 10, 'g'), ('白ごま', 0.5, '小さじ')],
        '小ねぎを小口切りにする。' + WARM_RICE + 'ごま油を熱したフライパンにご飯を広げ、押し付けるようにして焼き色をつける。別のフライパンでひき肉をほぐしながら炒め、色が変わり火が通ったら、しょうゆ、みりん、砂糖を加えて汁気がなくなるまで炒める。ご飯にのせて、小ねぎと白ごまを散らす。',
        'Slice the small green onion. ' + WARM_RICE_EN + ' Spread the rice in a hot frying pan with sesame oil and press it down to brown it. In another pan, stir-fry the ground chicken, breaking it up, until it changes color and is cooked through, then add the soy sauce, mirin and sugar and cook until the liquid is gone. Put it on the rice and scatter with the green onion and sesame seeds.',
        'wa', '肉', 15)
    return list(OTHER)
