"""One-plate dishes, part 3: pasta, noodles, bread and oatmeal dishes."""
from catalog_core import Dish
from catalog_main1 import tidy, cap
from catalog_complete1 import complete

OUT = []


def add(id_, title, title_en, ings, method, method_en, cuisine, group, minutes=15, flags=('lunch',)):
    d = Dish('main', id_, title, minutes, group, tidy(ings), method, title_en, method_en, cuisine)
    d.flags |= set(flags)
    OUT.append(complete(d))


# ------------------------------------------------------------------ pasta
BOIL = '湯を沸かして塩を加え、パスタを表示の時間どおりにゆでて湯を切る。'
BOIL_EN = 'Bring water to a boil with the salt, cook the pasta for the time on the package and drain.'


def pasta_ings(whole):
    return [('全粒粉パスタ' if whole else '乾燥パスタ', 80, 'g'), ('塩', 2, 'g')]


def pasta(key, title, title_en, extra, sauce_ja, sauce_en, cuisine, group, whole=False, minutes=15):
    t = ('全粒粉の' if whole else '') + title
    proper = title_en.startswith(('Japanese', 'Napolitan', 'Carbonara'))
    te = ('Whole-wheat ' if whole else '') + (title_en if (not whole or proper) else title_en[:1].lower() + title_en[1:])
    add(f'pasta-{key}' + ('-whole' if whole else ''), t, te, pasta_ings(whole) + extra, BOIL + sauce_ja, BOIL_EN + ' ' + sauce_en, cuisine, group, minutes)


def tomato_sauce_ings():
    return [('ホールトマト缶', 100, 'g'), ('玉ねぎ', 30, 'g'), ('にんにく', 2, 'g'), ('オリーブ油', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')]


def pasta_dishes():
    OUT.clear()
    # tomato sauces: (key, title, en, extra, prep, prep en, cooking clause, clause en, raw, group)
    tomato = [
        ('bacon', 'ベーコンのトマトパスタ', 'Tomato pasta with bacon', [('ベーコン', 20, 'g')], 'ベーコンを細切りにする。', 'Cut the bacon into strips.', 'ベーコンを炒めて火を通し、', 'cook the bacon through, ', '肉'),
        ('tuna', 'ツナのトマトパスタ', 'Tomato pasta with tuna', [('ツナ水煮缶', 50, 'g')], 'ツナの汁気を切る。', 'Drain the tuna.', 'ツナを加えて炒め、', 'add the tuna and stir-fry, ', '魚'),
        ('eggplant', 'なすのトマトパスタ', 'Tomato pasta with eggplant', [('なす', 60, 'g')], 'なすを角切りにして水にさらし、水気を切る。', 'Dice the eggplant, soak in water and drain.', 'なすを加えてやわらかくなるまで炒め、', 'add the eggplant and stir-fry until tender, ', '野'),
        ('shrimp-zucchini', 'えびとズッキーニのトマトパスタ', 'Tomato pasta with shrimp and zucchini', [('むきえび', 50, 'g'), ('ズッキーニ', 50, 'g')], 'えびの水気を拭き、ズッキーニを半月切りにする。', 'Pat the shrimp dry and cut the zucchini into half-moons.', 'えびとズッキーニを加え、えびの色が変わり中心まで火が通るまで炒め、', 'add the shrimp and zucchini and stir-fry until the shrimp change color and are cooked through to the center, ', '魚'),
        ('chicken-pepper', '鶏肉とパプリカのトマトパスタ', 'Tomato pasta with chicken and bell pepper', [('鶏むね肉', 60, 'g'), ('パプリカ', 40, 'g')], '鶏肉を一口大のそぎ切りにし、パプリカを細切りにする。', 'Cut the chicken into bite-size slices and the bell pepper into strips.', '鶏肉とパプリカを加え、鶏肉の色が変わり中心まで火が通るまで炒め、', 'add the chicken and bell pepper and stir-fry until the chicken changes color and is cooked through to the center, ', '肉'),
        ('mackerel', 'さば缶のトマトパスタ', 'Tomato pasta with canned mackerel', [('さば水煮缶', 70, 'g')], 'さばの汁気を軽く切る。', 'Lightly drain the mackerel.', 'さばを加えて軽くほぐし、', 'add the mackerel and break it up lightly, ', '魚'),
        ('mushroom', 'きのこのトマトパスタ', 'Tomato pasta with mushrooms', [('しめじ', 40, 'g'), ('まいたけ', 30, 'g')], 'しめじとまいたけをほぐす。', 'Separate the shimeji and maitake.', 'きのこを加えてしんなりするまで炒め、', 'add the mushrooms and stir-fry until soft, ', '野'),
        ('spinach-ham', 'ハムとほうれん草のトマトパスタ', 'Tomato pasta with ham and spinach', [('ハム', 20, 'g'), ('ほうれん草', 40, 'g')], 'ハムを細切りにし、ほうれん草を3cmに切る。', 'Cut the ham into strips and the spinach into 3 cm lengths.', 'ハムとほうれん草を加えて炒め、', 'add the ham and spinach and stir-fry, ', '肉'),
        ('broccoli-bacon', 'ブロッコリーとベーコンのトマトパスタ', 'Tomato pasta with broccoli and bacon', [('ブロッコリー', 50, 'g'), ('ベーコン', 15, 'g')], 'ブロッコリーを小房に分け、ベーコンを細切りにする。', 'Break the broccoli into florets and cut the bacon into strips.', 'ベーコンを炒めて火を通し、ブロッコリーを加えて炒め、', 'cook the bacon through, add the broccoli and stir-fry, ', '肉'),
        ('sardine-like', 'ツナとほうれん草のトマトパスタ', 'Tomato pasta with tuna and spinach', [('ツナ水煮缶', 40, 'g'), ('ほうれん草', 40, 'g')], 'ツナの汁気を切り、ほうれん草を3cmに切る。', 'Drain the tuna and cut the spinach into 3 cm lengths.', 'ツナとほうれん草を加えて炒め、', 'add the tuna and spinach and stir-fry, ', '魚'),
    ]
    for i, (key, title, en, extra, prep, prep_en, cook, cook_en, group) in enumerate(tomato):
        group = {'野': '豆'}.get(group, group)
        sauce = (prep + 'オリーブ油で薄切りの玉ねぎとにんにくを炒め、' + cook + 'ホールトマトを加えて崩しながら煮詰め、塩とこしょうで味を調える。ゆでたパスタを加えて和える。')
        sauce_en = (prep_en + ' Sauté sliced onion and garlic in the olive oil, ' + cook_en + 'add the whole tomatoes and simmer down, breaking them up, and season with salt and pepper. Add the pasta and toss.')
        pasta('tomato-' + key, title, en, tomato_sauce_ings() + extra, sauce, sauce_en, 'yo', group, whole=(i % 3 == 1))
    # garlic oil (aglio e olio, without chili)
    oil = [
        ('tuna-broccoli', 'ツナとブロッコリーのにんにくオイルパスタ', 'Garlic oil pasta with tuna and broccoli', [('ツナ水煮缶', 50, 'g'), ('ブロッコリー', 50, 'g')], 'ブロッコリーを小房に分け、ツナの汁気を切る。', 'Break the broccoli into florets and drain the tuna.', 'ツナとブロッコリーを加えて炒め、', 'add the tuna and broccoli and stir-fry, ', '魚'),
        ('bacon-cabbage', 'ベーコンとキャベツのにんにくオイルパスタ', 'Garlic oil pasta with bacon and cabbage', [('ベーコン', 20, 'g'), ('キャベツ', 80, 'g')], 'ベーコンを細切りにし、キャベツをざく切りにする。', 'Cut the bacon into strips and chop the cabbage.', 'ベーコンを炒めて火を通し、キャベツを加えてしんなりするまで炒め、', 'cook the bacon through, add the cabbage and stir-fry until wilted, ', '肉'),
        ('shirasu-komatsuna', 'しらすと小松菜のにんにくオイルパスタ', 'Garlic oil pasta with baby sardines and komatsuna', [('しらす', 15, 'g'), ('小松菜', 60, 'g')], '小松菜を3cmに切る。', 'Cut the komatsuna into 3 cm lengths.', '小松菜を加えてしんなりするまで炒め、', 'add the komatsuna and stir-fry until wilted, ', '魚'),
        ('chicken-asparagus', '鶏ささみとアスパラのにんにくオイルパスタ', 'Garlic oil pasta with chicken and asparagus', [('鶏ささみ', 60, 'g'), ('アスパラガス', 50, 'g')], '鶏ささみの筋を取って一口大のそぎ切りにし、アスパラガスを4cmに切る。', 'Remove the tendon from the chicken and cut it into bite-size slices, and cut the asparagus into 4 cm lengths.', '鶏肉とアスパラガスを加え、鶏肉の色が変わり中心まで火が通るまで炒め、', 'add the chicken and asparagus and stir-fry until the chicken changes color and is cooked through to the center, ', '肉'),
        ('shrimp-mushroom', 'えびときのこのにんにくオイルパスタ', 'Garlic oil pasta with shrimp and mushrooms', [('むきえび', 50, 'g'), ('しめじ', 40, 'g')], 'えびの水気を拭き、しめじをほぐす。', 'Pat the shrimp dry and separate the shimeji.', 'えびとしめじを加え、えびの色が変わり中心まで火が通るまで炒め、', 'add the shrimp and shimeji and stir-fry until the shrimp change color and are cooked through to the center, ', '魚'),
        ('mushroom-only', 'きのこのにんにくしょうゆパスタ', 'Mushroom pasta with garlic and soy sauce', [('しめじ', 40, 'g'), ('しいたけ', 30, 'g'), ('しょうゆ', 1, '小さじ')], 'しめじをほぐし、しいたけを薄切りにする。', 'Separate the shimeji and slice the shiitake.', 'きのこを加えてしんなりするまで炒め、しょうゆを加えて、', 'add the mushrooms and stir-fry until soft, add the soy sauce, ', '豆'),
    ]
    for i, (key, title, en, extra, prep, prep_en, cook, cook_en, group) in enumerate(oil):
        sauce = (prep + 'オリーブ油と薄切りのにんにくを弱火で熱し、香りが出たら' + cook + '塩とこしょうで味を調える。ゆでたパスタとゆで汁少々を加えて和える。')
        sauce_en = (prep_en + ' Heat the olive oil and sliced garlic over low heat until fragrant, then ' + cook_en + 'and season with salt and pepper. Add the pasta and a little of the cooking water and toss.')
        pasta('oil-' + key, title, en, [('にんにく', 3, 'g'), ('オリーブ油', 2, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')] + extra, sauce, sauce_en, 'yo', group, whole=(i % 2 == 1))
    # cream sauces
    cream = [
        ('bacon-spinach', 'ベーコンとほうれん草のクリームパスタ', 'Cream pasta with bacon and spinach', [('ベーコン', 20, 'g'), ('ほうれん草', 40, 'g')], 'ベーコンを細切りにし、ほうれん草を3cmに切る。', 'Cut the bacon into strips and the spinach into 3 cm lengths.', 'ベーコンを炒めて火を通し、ほうれん草を加えて炒め、', 'cook the bacon through, add the spinach and stir-fry, ', '肉'),
        ('salmon-broccoli', '鮭とブロッコリーのクリームパスタ', 'Cream pasta with salmon and broccoli', [('生鮭', 70, 'g'), ('ブロッコリー', 40, 'g')], '鮭を一口大に切り、ブロッコリーを小房に分ける。', 'Cut the salmon into bite-size pieces and break the broccoli into florets.', '鮭とブロッコリーを加えて炒め、鮭の中心まで火が通るまで焼き、', 'add the salmon and broccoli and cook until the salmon is cooked through to the center, ', '魚'),
        ('shrimp-zucchini', 'えびとズッキーニのクリームパスタ', 'Cream pasta with shrimp and zucchini', [('むきえび', 50, 'g'), ('ズッキーニ', 50, 'g')], 'えびの水気を拭き、ズッキーニを半月切りにする。', 'Pat the shrimp dry and cut the zucchini into half-moons.', 'えびとズッキーニを加え、えびの色が変わり中心まで火が通るまで炒め、', 'add the shrimp and zucchini and stir-fry until the shrimp change color and are cooked through to the center, ', '魚'),
        ('chicken-mushroom', '鶏肉ときのこのクリームパスタ', 'Cream pasta with chicken and mushrooms', [('鶏むね肉', 60, 'g'), ('しめじ', 40, 'g')], '鶏肉を一口大のそぎ切りにし、しめじをほぐす。', 'Cut the chicken into bite-size slices and separate the shimeji.', '鶏肉としめじを加え、鶏肉の色が変わり中心まで火が通るまで炒め、', 'add the chicken and shimeji and stir-fry until the chicken changes color and is cooked through to the center, ', '肉'),
        ('tuna-corn', 'ツナとコーンのクリームパスタ', 'Cream pasta with tuna and corn', [('ツナ水煮缶', 50, 'g'), ('とうもろこし缶', 30, 'g')], 'ツナとコーンの汁気を切る。', 'Drain the tuna and corn.', 'ツナとコーンを加えて炒め、', 'add the tuna and corn and stir-fry, ', '魚'),
        ('ham-asparagus', 'ハムとアスパラのクリームパスタ', 'Cream pasta with ham and asparagus', [('ハム', 20, 'g'), ('アスパラガス', 50, 'g')], 'ハムを細切りにし、アスパラガスを4cmに切る。', 'Cut the ham into strips and the asparagus into 4 cm lengths.', 'ハムとアスパラガスを加えて炒め、', 'add the ham and asparagus and stir-fry, ', '肉'),
    ]
    for i, (key, title, en, extra, prep, prep_en, cook, cook_en, group) in enumerate(cream):
        sauce = (prep + 'バターを溶かした大きめのフライパンで' + cook + '小麦粉を振ってなじませ、牛乳を少しずつ加えて、とろみが出るまで煮る。コンソメ、塩、こしょうで味を調え、ゆでたパスタを加えて和える。沸騰させすぎない。')
        sauce_en = (prep_en + ' Melt the butter in a large frying pan, ' + cook_en + 'sprinkle in the flour and mix, then add the milk a little at a time and simmer until thickened. Season with the bouillon, salt and pepper, add the pasta and toss. Do not let it boil hard.')
        pasta('cream-' + key, title, en, [('バター', 5, 'g'), ('小麦粉', 1, '大さじ'), ('牛乳', 120, 'mL'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')] + extra, sauce, sauce_en, 'yo', group, whole=(i % 3 == 2), minutes=18)
    # Japanese-style
    wafu = [
        ('kinoko', 'きのこのバターしょうゆパスタ', 'Butter and soy sauce pasta with mushrooms', [('しめじ', 40, 'g'), ('しいたけ', 30, 'g')], 'しめじをほぐし、しいたけを薄切りにする。', 'Separate the shimeji and slice the shiitake.', 'きのこを炒めてしんなりさせ、', 'sauté the mushrooms until soft, ', '豆'),
        ('tuna-nori', 'ツナと焼きのりの和風パスタ', 'Japanese-style pasta with tuna and nori', [('ツナ水煮缶', 50, 'g'), ('焼きのり', 1, '枚'), ('小ねぎ', 10, 'g')], 'ツナの汁気を切り、小ねぎを小口切りにする。', 'Drain the tuna and slice the small green onion.', 'ツナを加えて炒め、', 'add the tuna and stir-fry, ', '魚'),
        ('shirasu-negi', 'しらすとねぎの和風パスタ', 'Japanese-style pasta with baby sardines and green onion', [('しらす', 15, 'g'), ('小ねぎ', 15, 'g'), ('焼きのり', 1, '枚')], '小ねぎを小口切りにする。', 'Slice the small green onion.', 'しらすを加えてさっと炒め、', 'add the baby sardines and stir-fry briefly, ', '魚'),
        ('chicken-gobo', '鶏肉とごぼうの和風パスタ', 'Japanese-style pasta with chicken and burdock root', [('鶏むね肉', 60, 'g'), ('ごぼう', 40, 'g')], '鶏肉を一口大のそぎ切りにし、ごぼうを斜め薄切りにして水にさらす。', 'Cut the chicken into bite-size slices, slice the burdock root thinly on the diagonal and soak it in water.', '鶏肉とごぼうを加え、鶏肉の色が変わり中心まで火が通るまで炒め、', 'add the chicken and burdock root and stir-fry until the chicken changes color and is cooked through to the center, ', '肉'),
        ('bacon-cabbage', 'ベーコンとキャベツの和風パスタ', 'Japanese-style pasta with bacon and cabbage', [('ベーコン', 15, 'g'), ('キャベツ', 80, 'g')], 'ベーコンを細切りにし、キャベツをざく切りにする。', 'Cut the bacon into strips and chop the cabbage.', 'ベーコンを炒めて火を通し、キャベツを加えてしんなりするまで炒め、', 'cook the bacon through, add the cabbage and stir-fry until wilted, ', '肉'),
    ]
    for i, (key, title, en, extra, prep, prep_en, cook, cook_en, group) in enumerate(wafu):
        group = {'野': '豆'}.get(group, group)
        sauce = (prep + 'バターを溶かしたフライパンで' + cook + 'しょうゆとこしょうで味を調え、ゆでたパスタを加えて和える。')
        sauce_en = (prep_en + ' Melt the butter in a frying pan, ' + cook_en + 'season with the soy sauce and pepper, add the pasta and toss.')
        pasta('wafu-' + key, title, en, [('バター', 5, 'g'), ('しょうゆ', 1.5, '小さじ'), ('こしょう', 1, '振り')] + extra, sauce, sauce_en, 'wa', group, whole=(i % 2 == 0))
    # napolitan, carbonara-style, meat sauce, cold pasta
    for key, title, en, extra, prep, prep_en, cook, cook_en, group in [
        ('ham', 'ハムとピーマンのナポリタン', 'Napolitan with ham and green pepper', [('ハム', 25, 'g'), ('ピーマン', 30, 'g')], 'ハムを細切り、ピーマンを細切りにする。', 'Cut the ham and green pepper into strips.', 'ハムとピーマンを加えて炒め、', 'add the ham and green pepper and stir-fry, ', '肉'),
        ('bacon', 'ベーコンときのこのナポリタン', 'Napolitan with bacon and mushrooms', [('ベーコン', 20, 'g'), ('しめじ', 30, 'g'), ('ピーマン', 20, 'g')], 'ベーコンを細切りにし、しめじをほぐし、ピーマンを細切りにする。', 'Cut the bacon and green pepper into strips and separate the shimeji.', 'ベーコンを炒めて火を通し、しめじとピーマンを加えて炒め、', 'cook the bacon through, add the shimeji and green pepper and stir-fry, ', '肉'),
        ('tuna', 'ツナと野菜のナポリタン', 'Napolitan with tuna and vegetables', [('ツナ水煮缶', 40, 'g'), ('ピーマン', 30, 'g'), ('にんじん', 20, 'g')], 'ツナの汁気を切り、ピーマンとにんじんを細切りにする。', 'Drain the tuna and cut the green pepper and carrot into strips.', 'ツナとピーマン、にんじんを加えて炒め、', 'add the tuna, green pepper and carrot and stir-fry, ', '魚'),
    ]:
        sauce = (prep + 'バターを溶かしたフライパンで薄切りの玉ねぎを炒め、' + cook + 'ケチャップ、ウスターソース、こしょうを加えて炒め合わせ、ゆでたパスタを加えて和える。')
        sauce_en = (prep_en + ' Melt the butter in a frying pan and sauté sliced onion, ' + cook_en + 'add the ketchup, Worcestershire sauce and pepper and stir-fry together, then add the pasta and toss.')
        pasta('napolitan-' + key, title, en, [('玉ねぎ', 40, 'g'), ('バター', 5, 'g'), ('ケチャップ', 2, '大さじ'), ('ウスターソース', 0.5, '小さじ'), ('こしょう', 1, '振り')] + extra, sauce, sauce_en, 'yo', group, whole=(key == 'tuna'))
    for key, title, en, extra, prep, prep_en, cook, cook_en, group in [
        ('bacon', 'ベーコンのカルボナーラ風', 'Carbonara-style pasta with bacon', [('ベーコン', 20, 'g')], 'ベーコンを細切りにする。', 'Cut the bacon into strips.', 'ベーコンを炒めて火を通し、', 'cook the bacon through, ', '肉'),
        ('broccoli', 'ブロッコリーとベーコンのカルボナーラ風', 'Carbonara-style pasta with broccoli and bacon', [('ベーコン', 15, 'g'), ('ブロッコリー', 40, 'g')], 'ベーコンを細切りにし、ブロッコリーを小房に分ける。', 'Cut the bacon into strips and break the broccoli into florets.', 'ベーコンを炒めて火を通し、ブロッコリーを加えて炒め、', 'cook the bacon through, add the broccoli and stir-fry, ', '肉'),
    ]:
        sauce = (prep + 'ボウルに卵、牛乳、粉チーズ、こしょうを混ぜる。オリーブ油を熱したフライパンで' + cook + '火を弱め、ゆでたパスタを加える。卵液を加えて弱火で混ぜ、とろみがつき卵に火が通るまで加熱する。強火にしない。')
        sauce_en = (prep_en + ' Mix the egg, milk, Parmesan and pepper in a bowl. Heat the olive oil in a frying pan, ' + cook_en + 'lower the heat and add the pasta. Add the egg mixture and stir over low heat until thickened and the egg is cooked. Do not use high heat.')
        pasta('carbonara-' + key, title, en, [('卵', 1, '個'), ('牛乳', 40, 'mL'), ('粉チーズ', 1, '小さじ'), ('オリーブ油', 1, '小さじ'), ('こしょう', 1, '振り')] + extra, sauce, sauce_en, 'yo', group, minutes=15)
    for key, title, en, extra, group in [
        ('meat', 'ミートソースパスタ', 'Pasta with meat sauce', [('合いびき肉', 70, 'g')], '肉'),
        ('chicken-mushroom', '鶏ひき肉ときのこのミートソースパスタ', 'Pasta with ground chicken and mushroom sauce', [('鶏ひき肉', 70, 'g'), ('しめじ', 30, 'g')], '肉'),
    ]:
        sauce = ('玉ねぎとにんじんをみじん切りにし、きのこがあればほぐす。オリーブ油で野菜とにんにくを炒め、ひき肉を加えてほぐしながら、色が変わり火が通るまで炒める。'
                 'ホールトマト、ケチャップ、ウスターソース、コンソメ、塩を加え、崩しながら煮詰め、こしょうで味を調える。ゆでたパスタにかける。')
        sauce_en = ('Mince the onion and carrot and separate any mushrooms. Sauté the vegetables and garlic in the olive oil, add the ground meat and stir-fry, breaking it up, until it changes color and is cooked through. '
                    'Add the whole tomatoes, ketchup, Worcestershire sauce, bouillon and salt and simmer down, breaking up the tomatoes, and season with pepper. Pour over the pasta.')
        pasta('meatsauce-' + key, title, en, [('玉ねぎ', 40, 'g'), ('にんじん', 20, 'g'), ('にんにく', 2, 'g'), ('オリーブ油', 1, '小さじ'), ('ホールトマト缶', 100, 'g'), ('ケチャップ', 1, '大さじ'), ('ウスターソース', 0.5, '小さじ'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')] + extra, sauce, sauce_en, 'yo', group, whole=(key != 'meat'), minutes=22)
    for key, title, en, extra, prep, prep_en, group in [
        ('tomato-tuna', '冷製トマトとツナのパスタ', 'Chilled pasta with tomato and tuna', [('トマト', 100, 'g'), ('ツナ水煮缶', 50, 'g')], 'トマトを角切りにし、ツナの汁気を切る。', 'Dice the tomato and drain the tuna.', '魚'),
        ('cucumber-chicken', '蒸し鶏ときゅうりの冷製パスタ', 'Chilled pasta with cooked chicken and cucumber', [('加熱済み蒸し鶏', 60, 'g'), ('きゅうり', 50, 'g')], '蒸し鶏を裂き、きゅうりを細切りにする。', 'Shred the cooked chicken and cut the cucumber into strips.', '肉'),
    ]:
        sauce = (prep + 'ゆでたパスタを流水で冷やして水気をよく切る。具、オリーブ油、酢、塩、こしょうと和える。')
        sauce_en = (prep_en + ' Cool the pasta under running water and drain it well. Toss with the ingredients, olive oil, vinegar, salt and pepper.')
        pasta('cold-' + key, title, en, [('オリーブ油', 1, '小さじ'), ('酢', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')] + extra, sauce, sauce_en, 'yo', group, minutes=15)
    return list(OUT)


# ------------------------------------------------------------------ noodles
def noodle_dishes():
    OUT.clear()
    # stir-fried noodles: (id, title, en, noodle, protein ings, veg ings, prep ja, prep en, protein clause ja/en, flavor ings, flavor ja/en, oil, cuisine, group)
    yaki = [
        ('soba-pork-cab', '豚肉とキャベツのソース焼きそば', 'Sauce yakisoba with pork and cabbage', ('中華麺', 120, 'g'), [('豚こま肉', 60, 'g')], [('キャベツ', 80, 'g'), ('にんじん', 20, 'g')], '豚肉を食べやすく切り、キャベツをざく切り、にんじんを短冊切りにする。', 'Cut the pork into bite-size pieces, chop the cabbage and cut the carrot into strips.', '豚肉を炒め、色が変わり中心まで火が通ったら', 'stir-fry the pork until it changes color and is cooked through to the center, then ', [('ウスターソース', 3, '小さじ'), ('こしょう', 1, '振り')], 'ウスターソースとこしょうで味を調える', 'season with the Worcestershire sauce and pepper', '油', 'wa', '肉'),
        ('soba-shrimp-shio', 'えびとキャベツの塩焼きそば', 'Salt yakisoba with shrimp and cabbage', ('中華麺', 120, 'g'), [('むきえび', 50, 'g')], [('キャベツ', 80, 'g'), ('ニラ', 20, 'g')], 'えびの水気を拭き、キャベツをざく切り、ニラを3cmに切る。', 'Pat the shrimp dry, chop the cabbage and cut the garlic chives into 3 cm lengths.', 'えびを炒め、色が変わり中心まで火が通ったら', 'stir-fry the shrimp until they change color and are cooked through to the center, then ', [('鶏がらスープの素', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], '鶏がらスープの素、塩、こしょうで味を調える', 'season with the stock granules, salt and pepper', 'ごま油', 'chu', '魚'),
        ('soba-ika-pepper', 'いかとピーマンのしょうゆ焼きそば', 'Soy sauce yakisoba with squid and green pepper', ('中華麺', 120, 'g'), [('いか', 60, 'g')], [('ピーマン', 40, 'g'), ('もやし', 50, 'g')], 'いかを食べやすく切って水気を拭き、ピーマンを細切りにし、もやしを洗う。', 'Cut the squid into bite-size pieces and pat dry, cut the green pepper into strips and wash the bean sprouts.', 'いかを炒め、中心まで火が通ったら', 'stir-fry the squid until cooked through to the center, then ', [('しょうゆ', 1.5, '小さじ'), ('こしょう', 1, '振り')], 'しょうゆとこしょうで味を調える', 'season with the soy sauce and pepper', 'ごま油', 'chu', '魚'),
        ('soba-chikuwa', 'ちくわともやしのソース焼きそば', 'Sauce yakisoba with chikuwa and bean sprouts', ('中華麺', 120, 'g'), [('ちくわ', 40, 'g')], [('もやし', 80, 'g'), ('にんじん', 20, 'g')], 'ちくわを斜め切りにし、もやしを洗い、にんじんを短冊切りにする。', 'Slice the chikuwa diagonally, wash the bean sprouts and cut the carrot into strips.', 'ちくわを加えて炒め、', 'add the chikuwa and stir-fry, ', [('ウスターソース', 3, '小さじ'), ('こしょう', 1, '振り')], 'ウスターソースとこしょうで味を調える', 'season with the Worcestershire sauce and pepper', '油', 'wa', '魚'),
        ('soba-tuna-nira', 'ツナとニラの塩焼きそば', 'Salt yakisoba with tuna and garlic chives', ('中華麺', 120, 'g'), [('ツナ水煮缶', 50, 'g')], [('ニラ', 30, 'g'), ('もやし', 60, 'g')], 'ツナの汁気を切り、ニラを3cmに切り、もやしを洗う。', 'Drain the tuna, cut the garlic chives into 3 cm lengths and wash the bean sprouts.', 'ツナを加えて炒め、', 'add the tuna and stir-fry, ', [('鶏がらスープの素', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], '鶏がらスープの素、塩、こしょうで味を調える', 'season with the stock granules, salt and pepper', 'ごま油', 'chu', '魚'),
        ('soba-chicken-mush', '鶏肉ときのこのしょうゆ焼きそば', 'Soy sauce yakisoba with chicken and mushrooms', ('中華麺', 120, 'g'), [('鶏むね肉', 60, 'g')], [('しめじ', 40, 'g'), ('キャベツ', 60, 'g')], '鶏肉を一口大のそぎ切りにし、しめじをほぐし、キャベツをざく切りにする。', 'Cut the chicken into bite-size slices, separate the shimeji and chop the cabbage.', '鶏肉を炒め、色が変わり中心まで火が通ったら', 'stir-fry the chicken until it changes color and is cooked through to the center, then ', [('しょうゆ', 1.5, '小さじ'), ('こしょう', 1, '振り')], 'しょうゆとこしょうで味を調える', 'season with the soy sauce and pepper', '油', 'chu', '肉'),
        ('soba-atsuage', '厚揚げと野菜のソース焼きそば', 'Sauce yakisoba with thick fried tofu and vegetables', ('中華麺', 120, 'g'), [('厚揚げ', 80, 'g')], [('キャベツ', 60, 'g'), ('ピーマン', 30, 'g')], '厚揚げを一口大に切り、キャベツをざく切り、ピーマンを細切りにする。', 'Cut the thick fried tofu into bite-size pieces, chop the cabbage and cut the green pepper into strips.', '厚揚げを焼き色がつくまで焼き、', 'brown the thick fried tofu, ', [('ウスターソース', 3, '小さじ'), ('こしょう', 1, '振り')], 'ウスターソースとこしょうで味を調える', 'season with the Worcestershire sauce and pepper', '油', 'wa', '豆'),
        ('udon-pork-cab', '豚肉とキャベツの焼きうどん', 'Stir-fried udon with pork and cabbage', ('冷凍うどん', 180, 'g'), [('豚こま肉', 60, 'g')], [('キャベツ', 80, 'g'), ('にんじん', 20, 'g')], '豚肉を食べやすく切り、キャベツをざく切り、にんじんを短冊切りにする。', 'Cut the pork into bite-size pieces, chop the cabbage and cut the carrot into strips.', '豚肉を炒め、色が変わり中心まで火が通ったら', 'stir-fry the pork until it changes color and is cooked through to the center, then ', [('しょうゆ', 1.5, '小さじ'), ('みりん', 1, '小さじ'), ('こしょう', 1, '振り')], 'しょうゆ、みりん、こしょうで味を調える', 'season with the soy sauce, mirin and pepper', '油', 'wa', '肉'),
        ('udon-shrimp-nira', 'えびとニラのバターしょうゆ焼きうどん', 'Butter soy sauce udon with shrimp and garlic chives', ('冷凍うどん', 180, 'g'), [('むきえび', 50, 'g')], [('ニラ', 30, 'g'), ('もやし', 50, 'g')], 'えびの水気を拭き、ニラを3cmに切り、もやしを洗う。', 'Pat the shrimp dry, cut the garlic chives into 3 cm lengths and wash the bean sprouts.', 'えびを炒め、色が変わり中心まで火が通ったら', 'stir-fry the shrimp until they change color and are cooked through to the center, then ', [('バター', 5, 'g'), ('しょうゆ', 1, '小さじ'), ('こしょう', 1, '振り')], 'バター、しょうゆ、こしょうで味を調える', 'season with the butter, soy sauce and pepper', '油', 'wa', '魚'),
        ('udon-chicken-mush', '鶏肉ときのこの焼きうどん', 'Stir-fried udon with chicken and mushrooms', ('冷凍うどん', 180, 'g'), [('鶏むね肉', 60, 'g')], [('しめじ', 40, 'g'), ('小松菜', 40, 'g')], '鶏肉を一口大のそぎ切りにし、しめじをほぐし、小松菜を3cmに切る。', 'Cut the chicken into bite-size slices, separate the shimeji and cut the komatsuna into 3 cm lengths.', '鶏肉を炒め、色が変わり中心まで火が通ったら', 'stir-fry the chicken until it changes color and is cooked through to the center, then ', [('めんつゆ', 1, '大さじ'), ('こしょう', 1, '振り')], 'めんつゆとこしょうで味を調える', 'season with the noodle soup base and pepper', '油', 'wa', '肉'),
        ('udon-tuna-cab', 'ツナとキャベツの焼きうどん', 'Stir-fried udon with tuna and cabbage', ('冷凍うどん', 180, 'g'), [('ツナ水煮缶', 50, 'g')], [('キャベツ', 80, 'g'), ('小ねぎ', 10, 'g')], 'ツナの汁気を切り、キャベツをざく切り、小ねぎを小口切りにする。', 'Drain the tuna, chop the cabbage and slice the small green onion.', 'ツナを加えて炒め、', 'add the tuna and stir-fry, ', [('めんつゆ', 1, '大さじ'), ('こしょう', 1, '振り')], 'めんつゆとこしょうで味を調える', 'season with the noodle soup base and pepper', '油', 'wa', '魚'),
        ('udon-egg-curry', 'カレー焼きうどん（卵のせ）', 'Curry stir-fried udon topped with egg', ('冷凍うどん', 180, 'g'), [('豚こま肉', 50, 'g'), ('卵', 1, '個')], [('玉ねぎ', 40, 'g'), ('ピーマン', 30, 'g')], '豚肉を食べやすく切り、玉ねぎを薄切り、ピーマンを細切りにする。', 'Cut the pork into bite-size pieces, slice the onion and cut the green pepper into strips.', '豚肉を炒め、色が変わり中心まで火が通ったら', 'stir-fry the pork until it changes color and is cooked through to the center, then ', [('カレー粉', 1, '小さじ'), ('しょうゆ', 1, '小さじ')], 'カレー粉としょうゆで味を調え、目玉焼きをのせる', 'season with the curry powder and soy sauce and top with a fried egg', '油', 'eth', '肉'),
        ('bifun-pork', '豚肉と野菜のビーフン炒め', 'Stir-fried rice vermicelli with pork and vegetables', ('ビーフン', 60, 'g'), [('豚こま肉', 50, 'g')], [('キャベツ', 60, 'g'), ('にんじん', 20, 'g'), ('ニラ', 20, 'g')], '豚肉を食べやすく切り、キャベツをざく切り、にんじんを細切り、ニラを3cmに切る。ビーフンは表示どおりに戻して水気を切る。', 'Cut the pork into bite-size pieces, chop the cabbage, cut the carrot into strips and the garlic chives into 3 cm lengths. Rehydrate the rice vermicelli as directed and drain.', '豚肉を炒め、色が変わり中心まで火が通ったら', 'stir-fry the pork until it changes color and is cooked through to the center, then ', [('鶏がらスープの素', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('こしょう', 1, '振り')], '鶏がらスープの素、しょうゆ、こしょうで味を調える', 'season with the stock granules, soy sauce and pepper', 'ごま油', 'chu', '肉'),
        ('bifun-shrimp', 'えびとチンゲン菜のビーフン炒め', 'Stir-fried rice vermicelli with shrimp and bok choy', ('ビーフン', 60, 'g'), [('むきえび', 50, 'g')], [('チンゲン菜', 70, 'g'), ('しいたけ', 20, 'g')], 'えびの水気を拭き、チンゲン菜をざく切り、しいたけを薄切りにする。ビーフンは表示どおりに戻して水気を切る。', 'Pat the shrimp dry, chop the bok choy and slice the shiitake. Rehydrate the rice vermicelli as directed and drain.', 'えびを炒め、色が変わり中心まで火が通ったら', 'stir-fry the shrimp until they change color and are cooked through to the center, then ', [('鶏がらスープの素', 1, '小さじ'), ('オイスターソース', 0.5, '小さじ'), ('こしょう', 1, '振り')], '鶏がらスープの素、オイスターソース、こしょうで味を調える', 'season with the stock granules, oyster sauce and pepper', 'ごま油', 'chu', '魚'),
        ('chapchae-pork', '豚肉と野菜の春雨チャプチェ風', 'Chapchae-style glass noodles with pork and vegetables', ('春雨', 40, 'g'), [('豚こま肉', 50, 'g')], [('にんじん', 30, 'g'), ('ほうれん草', 40, 'g'), ('しいたけ', 20, 'g')], '豚肉を細かく切り、にんじんを細切り、ほうれん草を3cmに切り、しいたけを薄切りにする。春雨は表示どおりに戻して食べやすく切る。', 'Chop the pork, cut the carrot into strips, the spinach into 3 cm lengths and slice the shiitake. Rehydrate the glass noodles as directed and cut them shorter.', '豚肉を炒め、色が変わり中心まで火が通ったら', 'stir-fry the pork until it changes color and is cooked through to the center, then ', [('しょうゆ', 1.5, '小さじ'), ('砂糖', 1, '小さじ'), ('白ごま', 1, '小さじ')], 'しょうゆ、砂糖、白ごまで味を調える', 'season with the soy sauce, sugar and sesame seeds', 'ごま油', 'kr', '肉'),
        ('chapchae-egg', '卵と野菜の春雨炒め', 'Stir-fried glass noodles with egg and vegetables', ('春雨', 40, 'g'), [('卵', 1, '個')], [('にんじん', 30, 'g'), ('ニラ', 30, 'g'), ('もやし', 40, 'g')], 'にんじんを細切り、ニラを3cmに切り、もやしを洗う。卵を溶く。春雨は表示どおりに戻して食べやすく切る。', 'Cut the carrot into strips, the garlic chives into 3 cm lengths and wash the bean sprouts. Beat the egg. Rehydrate the glass noodles as directed and cut them shorter.', '野菜を炒め、', 'stir-fry the vegetables, ', [('鶏がらスープの素', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('こしょう', 1, '振り')], '鶏がらスープの素、しょうゆ、こしょうで味を調える', 'season with the stock granules, soy sauce and pepper', 'ごま油', 'chu', '卵'),
    ]
    for (id_, title, en, noodle, prot, veg, prep, prep_en, cook, cook_en, seas, sstep, sstep_en, oil, cuisine, group) in yaki:
        egg_top = any(n == '卵' for n, _, _ in prot) and 'curry' in id_
        names = '、'.join(n for n, _, _ in veg)
        if egg_top:
            method = (prep + 'フライパンで目玉焼きを固めに焼いて取り出す。' + f'{oil}を熱したフライパンで' + cook + f'{names}を加えて炒める。麺を加えてほぐしながら炒め、' + sstep + '。')
            method_en = (prep_en + f' Fry an egg firm and take it out. Heat the {"sesame oil" if oil == "ごま油" else "oil"} in a frying pan, ' + cook_en + 'add the vegetables and stir-fry. Add the noodles and stir-fry, loosening them, and ' + sstep_en + '.')
        elif any(n == '卵' for n, _, _ in prot):
            method = (prep + f'{oil}を熱したフライパンで' + cook + f'{names}を加えて炒める。春雨を加え、溶き卵を回し入れて、卵に火が通るまで炒め、' + sstep + '。')
            method_en = (prep_en + f' Heat the {"sesame oil" if oil == "ごま油" else "oil"} in a frying pan, ' + cook_en + 'add the vegetables and stir-fry. Add the noodles, pour in the beaten egg and stir-fry until it is cooked, and ' + sstep_en + '.')
        else:
            method = (prep + f'{oil}を熱したフライパンで' + cook + f'{names}を加えて炒める。麺を加えてほぐしながら炒め、' + sstep + '。')
            method_en = (prep_en + f' Heat the {"sesame oil" if oil == "ごま油" else "oil"} in a frying pan, ' + cook_en + 'add the vegetables and stir-fry. Add the noodles and stir-fry, loosening them, and ' + sstep_en + '.')
        if noodle[0] in ('冷凍うどん', '中華麺'):
            method = '麺は表示どおりに加熱してほぐす。' + method
            method_en = 'Heat the noodles as directed and loosen them. ' + method_en
        add('noodle-' + id_, title, en, [noodle] + prot + veg + [(oil, 1, '小さじ')] + seas, method, method_en, cuisine, group, 12)
    # soup noodles: (id, title, en, noodle, ings, prep ja, prep en, add ja, add en, cuisine, group)
    udon_base = [('めんつゆ', 2, '大さじ'), ('水', 250, 'mL')]
    soups = [
        ('udon-kitsune', 'きつねうどん', 'Kitsune udon with fried tofu', ('冷凍うどん', 180, 'g'), [('油揚げ', 1, '枚'), ('小ねぎ', 10, 'g')] + udon_base, '油揚げを細切り、小ねぎを小口切りにする。', 'Slice the fried tofu into strips and the small green onion into rounds.', '鍋に水とめんつゆを入れて煮立て、油揚げを加えて2〜3分煮る。', 'Bring the water and noodle soup base to a boil, add the fried tofu and simmer for 2 to 3 minutes.', 'wa', '豆'),
        ('udon-niku', '豚肉と長ねぎの肉うどん', 'Pork and leek udon', ('冷凍うどん', 180, 'g'), [('豚こま肉', 60, 'g'), ('長ねぎ', 30, 'g')] + udon_base, '豚肉を食べやすく切り、長ねぎを斜め切りにする。', 'Cut the pork into bite-size pieces and slice the leek diagonally.', '鍋に水とめんつゆを入れて煮立て、豚肉と長ねぎを加えて、豚肉の色が変わり中心まで火が通るまで煮る。', 'Bring the water and noodle soup base to a boil, add the pork and leek, and simmer until the pork changes color and is cooked through to the center.', 'wa', '肉'),
        ('udon-egg', '卵とじうどん', 'Udon with soft egg', ('冷凍うどん', 180, 'g'), [('卵', 1, '個'), ('長ねぎ', 20, 'g'), ('しいたけ', 20, 'g')] + udon_base, 'しいたけを薄切り、長ねぎを小口切りにする。', 'Slice the shiitake and the leek.', '鍋に水とめんつゆを入れて煮立て、しいたけと長ねぎを煮る。溶き卵を回し入れ、卵に火が通ったら火を止める。', 'Bring the water and noodle soup base to a boil and simmer the shiitake and leek. Pour in the beaten egg and turn off the heat once it is cooked.', 'wa', '卵'),
        ('udon-wakame', 'わかめと小ねぎのうどん', 'Udon with wakame and green onion', ('冷凍うどん', 180, 'g'), [('乾燥わかめ', 2, 'g'), ('小ねぎ', 10, 'g'), ('かに風味かまぼこ', 30, 'g')] + udon_base, '乾燥わかめを水で戻して水気を絞り、小ねぎを小口切りにする。', 'Rehydrate the wakame in water and squeeze it dry, and slice the small green onion.', '鍋に水とめんつゆを入れて煮立て、わかめとかに風味かまぼこを加えて温める。', 'Bring the water and noodle soup base to a boil, add the wakame and imitation crab and heat through.', 'wa', '魚'),
        ('udon-chicken-negi', '鶏肉と長ねぎのうどん', 'Chicken and leek udon', ('冷凍うどん', 180, 'g'), [('鶏むね肉', 60, 'g'), ('長ねぎ', 30, 'g'), ('小松菜', 30, 'g')] + udon_base, '鶏肉を一口大のそぎ切りにし、長ねぎを斜め切り、小松菜を3cmに切る。', 'Cut the chicken into bite-size slices, slice the leek diagonally and cut the komatsuna into 3 cm lengths.', '鍋に水とめんつゆを入れて煮立て、鶏肉と長ねぎを加えて、鶏肉の色が変わり中心まで火が通るまで煮る。小松菜を加えてさっと煮る。', 'Bring the water and noodle soup base to a boil, add the chicken and leek, and simmer until the chicken changes color and is cooked through to the center. Add the komatsuna and cook briefly.', 'wa', '肉'),
        ('udon-curry-pork', 'カレーうどん', 'Curry udon with pork', ('冷凍うどん', 180, 'g'), [('豚こま肉', 50, 'g'), ('玉ねぎ', 40, 'g'), ('カレー粉', 1, '小さじ'), ('片栗粉', 1, '小さじ'), ('和風だし', 0.5, '小さじ'), ('めんつゆ', 2, '大さじ'), ('水', 250, 'mL')], '豚肉を食べやすく切り、玉ねぎを薄切りにする。', 'Cut the pork into bite-size pieces and slice the onion thinly.', '鍋に水、和風だし、めんつゆ、カレー粉を入れて煮立て、豚肉と玉ねぎを加えて、豚肉の色が変わり中心まで火が通るまで煮る。水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）でとろみをつける。', 'Bring the water, dashi granules, noodle soup base and curry powder to a boil, add the pork and onion and simmer until the pork changes color and is cooked through to the center. Thicken with potato starch mixed with an equal amount of water.', 'wa', '肉'),
        ('udon-veg', '野菜たっぷりのみそ煮込みうどん', 'Miso-simmered udon with plenty of vegetables', ('冷凍うどん', 180, 'g'), [('白菜', 60, 'g'), ('にんじん', 20, 'g'), ('しいたけ', 20, 'g'), ('卵', 1, '個'), ('みそ', 2, '小さじ'), ('和風だし', 0.5, '小さじ'), ('水', 250, 'mL')], '白菜をざく切り、にんじんを短冊切り、しいたけを薄切りにする。', 'Chop the Chinese cabbage, cut the carrot into strips and slice the shiitake.', '鍋に水と和風だしを入れて煮立て、野菜を加えてやわらかくなるまで煮る。みそを溶き入れ、卵を落として、卵に火が通るまで煮る。', 'Bring the water and dashi granules to a boil, add the vegetables and simmer until tender. Stir in the miso, drop in the egg and simmer until it is cooked.', 'wa', '卵'),
        ('soba-kake-egg', '卵とわかめの温かいそば', 'Warm soba with egg and wakame', ('ゆでそば', 180, 'g'), [('卵', 1, '個'), ('乾燥わかめ', 2, 'g'), ('小ねぎ', 10, 'g')] + udon_base, '乾燥わかめを水で戻して水気を絞り、小ねぎを小口切りにする。', 'Rehydrate the wakame in water and squeeze it dry, and slice the small green onion.', '鍋に水とめんつゆを入れて煮立て、わかめを加える。卵を落として、卵に火が通るまで煮る。', 'Bring the water and noodle soup base to a boil and add the wakame. Drop in the egg and simmer until it is cooked.', 'wa', '卵'),
        ('soba-chicken', '鶏ねぎそば', 'Soba with chicken and leek', ('ゆでそば', 180, 'g'), [('鶏もも肉', 60, 'g'), ('長ねぎ', 30, 'g')] + udon_base, '鶏肉を一口大に切り、長ねぎを斜め切りにする。', 'Cut the chicken into bite-size pieces and slice the leek diagonally.', '鍋に水とめんつゆを入れて煮立て、鶏肉と長ねぎを加えて、鶏肉の色が変わり中心まで火が通るまで煮る。', 'Bring the water and noodle soup base to a boil, add the chicken and leek, and simmer until the chicken changes color and is cooked through to the center.', 'wa', '肉'),
        ('soba-mushroom', 'きのこと油揚げの温かいそば', 'Warm soba with mushrooms and fried tofu', ('ゆでそば', 180, 'g'), [('しめじ', 40, 'g'), ('えのき', 30, 'g'), ('油揚げ', 0.5, '枚')] + udon_base, 'しめじをほぐし、えのきの石づきを取って半分に切り、油揚げを細切りにする。', 'Separate the shimeji, trim and halve the enoki and slice the fried tofu into strips.', '鍋に水とめんつゆを入れて煮立て、きのこと油揚げを加えて、きのこがしんなりするまで煮る。', 'Bring the water and noodle soup base to a boil, add the mushrooms and fried tofu and simmer until the mushrooms are soft.', 'wa', '豆'),
    ]
    for (id_, title, en, noodle, ings, prep, prep_en, cook, cook_en, cuisine, group) in soups:
        method = '麺は表示どおりに温める。' + prep + cook + '器に麺を入れ、汁をかける。'
        method_en = 'Heat the noodles as directed. ' + prep_en + ' ' + cook_en + ' Put the noodles in a bowl and pour over the soup.'
        add('noodle-' + id_, title, en, [noodle] + ings, method, method_en, cuisine, group, 12)
    # ramen-style and cold noodles
    ramen = [
        ('shoyu-moyashi', 'もやしと豚肉のしょうゆラーメン風', 'Soy sauce ramen-style noodles with pork and bean sprouts', [('豚こま肉', 40, 'g'), ('もやし', 60, 'g'), ('長ねぎ', 15, 'g'), ('しょうゆ', 1.5, '小さじ'), ('鶏がらスープの素', 1, '小さじ'), ('ごま油', 0.5, '小さじ'), ('こしょう', 1, '振り'), ('水', 250, 'mL')], '豚肉を食べやすく切り、もやしを洗い、長ねぎを小口切りにする。', 'Cut the pork into bite-size pieces, wash the bean sprouts and slice the leek.', '鍋に水、鶏がらスープの素、しょうゆを入れて煮立て、豚肉を加えて色が変わり中心まで火が通るまで煮る。もやしを加えてさっと煮て、ごま油とこしょうを加える。', 'Bring the water, stock granules and soy sauce to a boil, add the pork and simmer until it changes color and is cooked through to the center. Add the bean sprouts and cook briefly, then add the sesame oil and pepper.', 'chu', '肉'),
        ('miso-veg', '野菜たっぷりのみそラーメン風', 'Miso ramen-style noodles with plenty of vegetables', [('豚ひき肉', 40, 'g'), ('キャベツ', 60, 'g'), ('もやし', 40, 'g'), ('にんじん', 20, 'g'), ('みそ', 2, '小さじ'), ('鶏がらスープの素', 1, '小さじ'), ('ごま油', 1, '小さじ'), ('水', 250, 'mL')], 'キャベツをざく切り、にんじんを短冊切り、もやしを洗う。', 'Chop the cabbage, cut the carrot into strips and wash the bean sprouts.', 'ごま油を熱した鍋でひき肉をほぐしながら炒め、色が変わり火が通ったら、野菜を加えて炒める。水と鶏がらスープの素を加えて煮立て、野菜がやわらかくなるまで煮て、みそを溶き入れる。', 'Stir-fry the ground pork in a hot pot with the sesame oil, breaking it up, until it changes color and is cooked through, then add the vegetables and stir-fry. Add the water and stock granules, bring to a boil and simmer until the vegetables are tender, then stir in the miso.', 'chu', '肉'),
        ('shio-tamago', '卵とチンゲン菜の塩ラーメン風', 'Salt ramen-style noodles with egg and bok choy', [('卵', 1, '個'), ('チンゲン菜', 60, 'g'), ('鶏がらスープの素', 1, '小さじ'), ('塩', 0.4, 'g'), ('こしょう', 1, '振り'), ('ごま油', 0.5, '小さじ'), ('水', 250, 'mL')], 'チンゲン菜をざく切りにする。', 'Chop the bok choy.', '鍋に水と鶏がらスープの素を入れて煮立て、チンゲン菜を加えてやわらかくなるまで煮る。塩とこしょうで味を調え、卵を落として卵に火が通るまで煮て、ごま油を加える。', 'Bring the water and stock granules to a boil and simmer the bok choy until tender. Season with salt and pepper, drop in the egg and simmer until it is cooked, then add the sesame oil.', 'chu', '卵'),
        ('tanmen', '豚肉と野菜のタンメン風', 'Tanmen-style noodles with pork and vegetables', [('豚こま肉', 40, 'g'), ('キャベツ', 60, 'g'), ('ニラ', 20, 'g'), ('にんじん', 20, 'g'), ('鶏がらスープの素', 1, '小さじ'), ('塩', 0.4, 'g'), ('こしょう', 1, '振り'), ('ごま油', 1, '小さじ'), ('水', 250, 'mL')], '豚肉を食べやすく切り、キャベツをざく切り、にんじんを短冊切り、ニラを3cmに切る。', 'Cut the pork into bite-size pieces, chop the cabbage, cut the carrot into strips and the garlic chives into 3 cm lengths.', 'ごま油を熱した鍋で豚肉を炒め、色が変わり中心まで火が通ったら、キャベツとにんじんを加えて炒める。水と鶏がらスープの素を加えて煮立て、野菜がやわらかくなるまで煮て、ニラを加え、塩とこしょうで味を調える。', 'Stir-fry the pork in a hot pot with the sesame oil until it changes color and is cooked through to the center, then add the cabbage and carrot and stir-fry. Add the water and stock granules, bring to a boil and simmer until the vegetables are tender, add the garlic chives, and season with salt and pepper.', 'chu', '肉'),
        ('wakame-corn', 'わかめとコーンのしょうゆラーメン風', 'Soy sauce ramen-style noodles with wakame and corn', [('乾燥わかめ', 2, 'g'), ('とうもろこし缶', 30, 'g'), ('小ねぎ', 10, 'g'), ('しょうゆ', 1.5, '小さじ'), ('鶏がらスープの素', 1, '小さじ'), ('ごま油', 0.5, '小さじ'), ('こしょう', 1, '振り'), ('水', 250, 'mL')], '乾燥わかめを水で戻して水気を絞り、コーンの汁気を切り、小ねぎを小口切りにする。', 'Rehydrate the wakame in water and squeeze it dry, drain the corn and slice the small green onion.', '鍋に水、鶏がらスープの素、しょうゆを入れて煮立て、わかめとコーンを加えて温め、ごま油とこしょうを加える。', 'Bring the water, stock granules and soy sauce to a boil, add the wakame and corn and heat through, then add the sesame oil and pepper.', 'chu', '魚'),
        ('chicken-negi', '鶏肉と長ねぎのしょうゆラーメン風', 'Soy sauce ramen-style noodles with chicken and leek', [('鶏むね肉', 50, 'g'), ('長ねぎ', 30, 'g'), ('しょうゆ', 1.5, '小さじ'), ('鶏がらスープの素', 1, '小さじ'), ('ごま油', 0.5, '小さじ'), ('こしょう', 1, '振り'), ('水', 250, 'mL')], '鶏肉を一口大のそぎ切りにし、長ねぎを斜め切りにする。', 'Cut the chicken into bite-size slices and slice the leek diagonally.', '鍋に水、鶏がらスープの素、しょうゆを入れて煮立て、鶏肉と長ねぎを加えて、鶏肉の色が変わり中心まで火が通るまで煮る。ごま油とこしょうを加える。', 'Bring the water, stock granules and soy sauce to a boil, add the chicken and leek, and simmer until the chicken changes color and is cooked through to the center. Add the sesame oil and pepper.', 'chu', '肉'),
    ]
    for (id_, title, en, ings, prep, prep_en, cook, cook_en, cuisine, group) in ramen:
        method = '麺は表示どおりに加熱してほぐす。' + prep + cook + '器に麺を入れ、汁と具をのせる。'
        method_en = 'Heat the noodles as directed and loosen them. ' + prep_en + ' ' + cook_en + ' Put the noodles in a bowl and top with the soup and ingredients.'
        add('noodle-ramen-' + id_, title, en, [('中華麺', 120, 'g')] + ings, method, method_en, cuisine, group, 14)
    cold = [
        ('hiyashi-ham', 'ハムと卵の冷やし中華', 'Chilled Chinese noodles with ham and egg', [('ハム', 25, 'g'), ('卵', 1, '個'), ('きゅうり', 40, 'g'), ('トマト', 50, 'g')], 'きゅうりを細切り、トマトをくし形に切り、ハムを細切りにする。卵を溶いて薄焼きにし、細切りにする。', 'Cut the cucumber into strips, the tomato into wedges and the ham into strips. Beat the egg, cook it as a thin omelet and cut it into strips.', '肉'),
        ('hiyashi-chicken', '蒸し鶏ときゅうりの冷やし中華', 'Chilled Chinese noodles with cooked chicken and cucumber', [('加熱済み蒸し鶏', 60, 'g'), ('きゅうり', 40, 'g'), ('トマト', 50, 'g')], 'きゅうりを細切り、トマトをくし形に切り、蒸し鶏を裂く。', 'Cut the cucumber into strips and the tomato into wedges and shred the cooked chicken.', '肉'),
        ('hiyashi-kani', 'かに風味かまぼこともやしの冷やし中華', 'Chilled Chinese noodles with imitation crab and bean sprouts', [('かに風味かまぼこ', 40, 'g'), ('もやし', 50, 'g'), ('きゅうり', 40, 'g')], 'もやしを耐熱容器に入れてふんわりラップをし、電子レンジで加熱して冷ます。きゅうりを細切りにし、かに風味かまぼこをほぐす。', 'Put the bean sprouts in a heatproof bowl, cover loosely, microwave and cool. Cut the cucumber into strips and shred the imitation crab.', '魚'),
    ]
    for (id_, title, en, ings, prep, prep_en, group) in cold:
        method = ('麺は表示どおりにゆでて流水で冷やし、水気を切る。' + prep + '酢、しょうゆ、砂糖、ごま油、白ごまを混ぜてたれを作る。器に麺を盛って具をのせ、たれをかける。')
        method_en = ('Cook the noodles as directed, cool them under running water and drain. ' + prep_en + ' Mix the vinegar, soy sauce, sugar, sesame oil and sesame seeds into a sauce. Put the noodles in a bowl, add the toppings and pour over the sauce.')
        add('noodle-' + id_, title, en, [('中華麺', 120, 'g')] + ings + [('酢', 2, '小さじ'), ('しょうゆ', 1.5, '小さじ'), ('砂糖', 1, '小さじ'), ('ごま油', 1, '小さじ'), ('白ごま', 0.5, '小さじ')], method, method_en, 'chu', group, 12)
    for (id_, title, en, ings, prep, prep_en, group) in [
        ('reimen-kimchi', 'キムチと卵の冷麺風', 'Cold noodles with kimchi and egg', [('キムチ', 40, 'g'), ('卵', 1, '個'), ('きゅうり', 40, 'g')], 'きゅうりを細切りにし、キムチを刻む。卵をゆでて半分に切る。', 'Cut the cucumber into strips and chop the kimchi. Boil the egg until firm and halve it.', '卵'),
        ('zaru-chicken', '蒸し鶏と大根おろしのぶっかけそば', 'Cold soba with cooked chicken and grated daikon', [('加熱済み蒸し鶏', 60, 'g'), ('大根', 60, 'g'), ('小ねぎ', 10, 'g')], '蒸し鶏を裂き、大根をすりおろし、小ねぎを小口切りにする。', 'Shred the cooked chicken, grate the daikon and slice the small green onion.', '肉'),
    ]:
        if id_ == 'reimen-kimchi':
            noodle = ('中華麺', 120, 'g')
            method = ('麺は表示どおりにゆでて流水で冷やし、水気を切る。' + prep + '酢、しょうゆ、砂糖、ごま油を混ぜて冷たい水少々でのばし、たれを作る。器に麺を盛って具をのせ、たれをかける。')
            method_en = ('Cook the noodles as directed, cool under running water and drain. ' + prep_en + ' Mix the vinegar, soy sauce, sugar and sesame oil and thin with a little cold water. Put the noodles in a bowl, add the toppings and pour over the sauce.')
            add('noodle-' + id_, title, en, [noodle] + ings + [('酢', 2, '小さじ'), ('しょうゆ', 1, '小さじ'), ('砂糖', 1, '小さじ'), ('ごま油', 1, '小さじ')], method, method_en, 'kr', group, 14)
        else:
            noodle = ('ゆでそば', 180, 'g')
            method = ('そばは表示どおりに温めて流水で冷やし、水気を切る。' + prep + 'めんつゆと水を混ぜてつゆを作る。器にそばを盛って具をのせ、つゆをかける。')
            method_en = ('Heat the soba as directed, cool under running water and drain. ' + prep_en + ' Mix the noodle soup base with the water to make the sauce. Put the soba in a bowl, add the toppings and pour over the sauce.')
            add('noodle-' + id_, title, en, [noodle] + ings + [('めんつゆ', 1.5, '大さじ'), ('水', 3, '大さじ')], method, method_en, 'wa', group, 8)
    return list(OUT)


# ------------------------------------------------------------------ bread, wraps and oatmeal
def bread_dishes():
    OUT.clear()
    bread = ('全粒粉パン', 2, '枚')
    spec = [
        # id, title, en, ings, method, en method, cuisine, group, minutes, flags
        ('sand-ham-cheese', 'ハムとチーズのサンドイッチ', 'Ham and cheese sandwich', [bread, ('ハム', 30, 'g'), ('スライスチーズ', 1, '枚'), ('レタス', 20, 'g'), ('マヨネーズ', 1, '小さじ'.replace('小さじ', '大さじ'))],
         'レタスを洗って水気を切る。パンにマヨネーズを塗り、ハム、チーズ、レタスをはさむ。', 'Wash and drain the lettuce. Spread the mayonnaise on the bread and fill with the ham, cheese and lettuce.', 'yo', '肉', 5, ('lunch', 'breakfast', 'noheat')),
        ('sand-tuna-cucumber', 'ツナときゅうりのサンドイッチ', 'Tuna and cucumber sandwich', [bread, ('ツナ水煮缶', 50, 'g'), ('きゅうり', 40, 'g'), ('マヨネーズ', 1, '大さじ'), ('こしょう', 1, '振り')],
         'ツナの汁気を切り、マヨネーズとこしょうで和える。きゅうりを薄切りにする。パンにツナときゅうりをはさむ。', 'Drain the tuna and mix it with the mayonnaise and pepper. Slice the cucumber thinly. Fill the bread with the tuna and cucumber.', 'yo', '魚', 5, ('lunch', 'breakfast', 'noheat')),
        ('sand-avocado-tomato', 'アボカドとトマトのサンドイッチ', 'Avocado and tomato sandwich', [bread, ('アボカド', 50, 'g'), ('トマト', 50, 'g'), ('スライスチーズ', 1, '枚'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
         'アボカドをつぶして塩とこしょうを混ぜる。トマトを薄切りにする。パンにアボカド、トマト、チーズをはさむ。', 'Mash the avocado and mix in the salt and pepper. Slice the tomato. Fill the bread with the avocado, tomato and cheese.', 'yo', '豆', 6, ('lunch', 'breakfast', 'noheat')),
        ('sand-chicken-lettuce', '蒸し鶏とレタスのサンドイッチ', 'Cooked chicken and lettuce sandwich', [bread, ('加熱済み蒸し鶏', 60, 'g'), ('レタス', 20, 'g'), ('トマト', 40, 'g'), ('粒マスタード', 1, '小さじ'), ('マヨネーズ', 1, '大さじ')],
         '蒸し鶏を裂き、トマトを薄切りにし、レタスを洗って水気を切る。粒マスタードとマヨネーズを混ぜてパンに塗り、具をはさむ。', 'Shred the cooked chicken, slice the tomato and wash and drain the lettuce. Mix the mustard and mayonnaise, spread on the bread and fill with the ingredients.', 'yo', '肉', 6, ('lunch', 'breakfast', 'noheat')),
        ('sand-kani-cucumber', 'かに風味かまぼことレタスのサンドイッチ', 'Imitation crab and lettuce sandwich', [bread, ('かに風味かまぼこ', 40, 'g'), ('レタス', 20, 'g'), ('マヨネーズ', 1, '大さじ'), ('こしょう', 1, '振り')],
         'かに風味かまぼこをほぐし、マヨネーズとこしょうで和える。レタスを洗って水気を切る。パンに具をはさむ。', 'Shred the imitation crab and mix it with the mayonnaise and pepper. Wash and drain the lettuce. Fill the bread.', 'yo', '魚', 5, ('lunch', 'breakfast', 'noheat')),
        ('sand-egg', '卵サンド', 'Egg salad sandwich', [bread, ('卵', 2, '個'), ('マヨネーズ', 1, '大さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('水', 500, 'mL')],
         '卵を水からゆで、沸騰してから10分ほどゆでて黄身まで固め、殻をむく。粗く刻んでマヨネーズ、塩、こしょうと和え、パンにはさむ。', 'Boil the eggs from cold water for about 10 minutes after the water boils, until the yolks are firm, then peel. Chop coarsely, mix with the mayonnaise, salt and pepper, and fill the bread.', 'yo', '卵', 15, ('lunch', 'breakfast')),
        ('toast-pizza', 'ピザトースト', 'Pizza toast', [('全粒粉パン', 1, '枚'), ('ケチャップ', 1, '大さじ'), ('ピーマン', 20, 'g'), ('玉ねぎ', 20, 'g'), ('ハム', 15, 'g'), ('ピザ用チーズ', 20, 'g')],
         'ピーマンと玉ねぎを薄切りにし、ハムを細切りにする。パンにケチャップを塗り、具とチーズをのせて、トースターでチーズが溶けて焼き色がつくまで焼く。', 'Slice the green pepper and onion thinly and cut the ham into strips. Spread the ketchup on the bread, top with the vegetables, ham and cheese, and bake in a toaster oven until the cheese melts and browns.', 'yo', '肉', 8, ('lunch', 'breakfast')),
        ('toast-tunamayo', 'ツナマヨトースト', 'Tuna mayonnaise toast', [('全粒粉パン', 1, '枚'), ('ツナ水煮缶', 40, 'g'), ('マヨネーズ', 1, '大さじ'), ('ピザ用チーズ', 15, 'g'), ('こしょう', 1, '振り')],
         'ツナの汁気を切り、マヨネーズとこしょうで和える。パンにのせてチーズを散らし、トースターでチーズが溶けて焼き色がつくまで焼く。', 'Drain the tuna and mix it with the mayonnaise and pepper. Spread it on the bread, scatter with the cheese, and bake in a toaster oven until the cheese melts and browns.', 'yo', '魚', 8, ('lunch', 'breakfast')),
        ('toast-egg', 'エッグトースト', 'Egg toast', [('全粒粉パン', 1, '枚'), ('卵', 1, '個'), ('マヨネーズ', 1, '大さじ'), ('こしょう', 1, '振り')],
         'パンの縁にマヨネーズを絞って土手を作り、真ん中に卵を割り入れる。トースターで卵の白身が固まり、黄身にも火が通るまで焼く。こしょうを振る。', 'Squeeze a ring of mayonnaise around the edge of the bread and crack the egg into the middle. Bake in a toaster oven until the white is set and the yolk is cooked through. Sprinkle with pepper.', 'yo', '卵', 10, ('lunch', 'breakfast')),
        ('toast-avocado-egg', 'アボカドエッグトースト', 'Avocado egg toast', [('全粒粉パン', 1, '枚'), ('アボカド', 40, 'g'), ('卵', 1, '個'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('油', 1, '小さじ')],
         'アボカドをつぶして塩とこしょうを混ぜる。パンをトースターで焼き、アボカドを塗る。油を熱したフライパンで卵を固めの目玉焼きにして、のせる。', 'Mash the avocado and mix in the salt and pepper. Toast the bread and spread with the avocado. Fry the egg firm in a hot, oiled pan and put it on top.', 'yo', '卵', 8, ('lunch', 'breakfast')),
        ('toast-cheese-tomato', 'トマトとチーズのトースト', 'Tomato and cheese toast', [('全粒粉パン', 1, '枚'), ('トマト', 60, 'g'), ('ピザ用チーズ', 20, 'g'), ('ドライハーブ', 0.5, '小さじ'), ('こしょう', 1, '振り')],
         'トマトを薄切りにする。パンにトマトとチーズをのせ、ドライハーブとこしょうを振って、トースターでチーズが溶けるまで焼く。', 'Slice the tomato. Top the bread with the tomato and cheese, sprinkle with the dried herbs and pepper, and bake in a toaster oven until the cheese melts.', 'yo', '豆', 8, ('lunch', 'breakfast')),
        ('toast-ham-cheese', 'ハムチーズトースト', 'Ham and cheese toast', [('全粒粉パン', 1, '枚'), ('ハム', 25, 'g'), ('スライスチーズ', 1, '枚'), ('粒マスタード', 1, '小さじ')],
         'パンに粒マスタードを塗り、ハムとチーズをのせて、トースターでチーズが溶けるまで焼く。', 'Spread the mustard on the bread, top with the ham and cheese, and bake in a toaster oven until the cheese melts.', 'yo', '肉', 6, ('lunch', 'breakfast')),
        ('hotsand-ham-cheese', 'ハムチーズのホットサンド', 'Ham and cheese hot sandwich', [bread, ('ハム', 30, 'g'), ('スライスチーズ', 1, '枚'), ('バター', 5, 'g')],
         'パンの外側にバターを塗り、ハムとチーズをはさむ。フライパンで両面を焼き、チーズが溶けるまで温める。', 'Spread the butter on the outside of the bread and fill with the ham and cheese. Cook both sides in a frying pan until the cheese melts.', 'yo', '肉', 8, ('lunch', 'breakfast')),
        ('hotsand-tuna', 'ツナとチーズのホットサンド', 'Tuna and cheese hot sandwich', [bread, ('ツナ水煮缶', 40, 'g'), ('ピザ用チーズ', 15, 'g'), ('マヨネーズ', 1, '大さじ'), ('バター', 5, 'g')],
         'ツナの汁気を切り、マヨネーズと和える。パンの外側にバターを塗り、ツナとチーズをはさむ。フライパンで両面を焼き、チーズが溶けるまで温める。', 'Drain the tuna and mix it with the mayonnaise. Spread the butter on the outside of the bread and fill with the tuna and cheese. Cook both sides in a frying pan until the cheese melts.', 'yo', '魚', 8, ('lunch', 'breakfast')),
        ('hotsand-egg', '卵とほうれん草のホットサンド', 'Egg and spinach hot sandwich', [bread, ('卵', 1, '個'), ('ほうれん草', 30, 'g'), ('バター', 5, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
         'ほうれん草を3cmに切る。バターの半量を溶かしたフライパンでほうれん草を炒め、溶き卵、塩、こしょうを加えて、卵に火が通るまで炒める。パンにはさみ、残りのバターで両面を焼く。', 'Cut the spinach into 3 cm lengths. Sauté it in half the butter, add the beaten egg, salt and pepper and cook until the egg is set. Fill the bread and cook both sides in the remaining butter.', 'yo', '卵', 10, ('lunch', 'breakfast')),
        ('french-toast', 'フレンチトースト', 'French toast', [('全粒粉パン', 2, '枚'), ('卵', 1, '個'), ('牛乳', 80, 'mL'), ('砂糖', 1, '小さじ'), ('バター', 5, 'g')],
         '卵、牛乳、砂糖を混ぜてパンを浸し、しっかり染み込ませる。バターを溶かしたフライパンで両面を焼き、卵液に火が通って中まで温まるまで焼く。', 'Mix the egg, milk and sugar, soak the bread in it until well absorbed, and cook both sides in the melted butter until the egg is cooked and the inside is hot.', 'yo', '卵', 12, ('lunch', 'breakfast', 'breakfast_only')),
        ('bagel-ham', 'ベーグルのハムチーズサンド', 'Bagel with ham and cheese', [('ベーグル', 1, '個'), ('ハム', 25, 'g'), ('スライスチーズ', 1, '枚'), ('トマト', 40, 'g'), ('マヨネーズ', 1, '大さじ')],
         'ベーグルを横半分に切り、トースターで温める。トマトを薄切りにする。マヨネーズを塗り、ハム、チーズ、トマトをはさむ。', 'Halve the bagel horizontally and warm it in a toaster oven. Slice the tomato. Spread the mayonnaise and fill with the ham, cheese and tomato.', 'yo', '肉', 8, ('lunch', 'breakfast')),
        ('bagel-tuna-avocado', 'ベーグルのツナアボカド', 'Bagel with tuna and avocado', [('ベーグル', 1, '個'), ('ツナ水煮缶', 40, 'g'), ('アボカド', 40, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
         'ベーグルを横半分に切り、トースターで温める。アボカドをつぶして塩とこしょうを混ぜ、ツナの汁気を切る。ベーグルにアボカドとツナをはさむ。', 'Halve the bagel horizontally and warm it in a toaster oven. Mash the avocado with the salt and pepper and drain the tuna. Fill the bagel with the avocado and tuna.', 'yo', '魚', 8, ('lunch', 'breakfast')),
        ('muffin-pizza', 'マフィンピザ', 'English muffin pizza', [('イングリッシュマフィン', 1, '個'), ('ケチャップ', 1, '大さじ'), ('ピザ用チーズ', 20, 'g'), ('ピーマン', 20, 'g'), ('玉ねぎ', 20, 'g'), ('ツナ水煮缶', 30, 'g')],
         'マフィンを横半分に切る。ピーマンと玉ねぎを薄切りにし、ツナの汁気を切る。ケチャップを塗り、具とチーズをのせて、トースターでチーズが溶けるまで焼く。', 'Halve the muffin horizontally. Slice the green pepper and onion thinly and drain the tuna. Spread the ketchup, top with the vegetables, tuna and cheese, and bake in a toaster oven until the cheese melts.', 'yo', '魚', 10, ('lunch', 'breakfast')),
        ('muffin-egg', 'マフィンのエッグハムサンド', 'English muffin egg and ham sandwich', [('イングリッシュマフィン', 1, '個'), ('卵', 1, '個'), ('ハム', 20, 'g'), ('スライスチーズ', 1, '枚'), ('油', 1, '小さじ')],
         'マフィンを横半分に切ってトースターで温める。油を熱したフライパンで卵を固めの目玉焼きにする。マフィンにハム、卵、チーズをはさむ。', 'Halve the muffin horizontally and warm it in a toaster oven. Fry the egg firm in a hot, oiled pan. Fill the muffin with the ham, egg and cheese.', 'yo', '卵', 10, ('lunch', 'breakfast')),
        ('wrap-chicken', '蒸し鶏とレタスのトルティーヤラップ', 'Cooked chicken and lettuce tortilla wrap', [('トルティーヤ', 1, '枚'), ('加熱済み蒸し鶏', 60, 'g'), ('レタス', 30, 'g'), ('トマト', 40, 'g'), ('マヨネーズ', 1, '大さじ'), ('こしょう', 1, '振り')],
         '蒸し鶏を裂き、トマトを薄切りにし、レタスを洗って水気を切る。トルティーヤにマヨネーズを塗り、具をのせて、こしょうを振って巻く。', 'Shred the cooked chicken, slice the tomato and wash and drain the lettuce. Spread the mayonnaise on the tortilla, add the fillings, sprinkle with pepper and roll it up.', 'yo', '肉', 6, ('lunch', 'breakfast', 'noheat')),
        ('wrap-tuna-corn', 'ツナとコーンのトルティーヤラップ', 'Tuna and corn tortilla wrap', [('トルティーヤ', 1, '枚'), ('ツナ水煮缶', 40, 'g'), ('とうもろこし缶', 30, 'g'), ('レタス', 30, 'g'), ('マヨネーズ', 1, '大さじ')],
         'ツナとコーンの汁気を切り、マヨネーズで和える。レタスを洗って水気を切る。トルティーヤに具をのせて巻く。', 'Drain the tuna and corn and mix with the mayonnaise. Wash and drain the lettuce. Put the fillings on the tortilla and roll it up.', 'yo', '魚', 6, ('lunch', 'breakfast', 'noheat')),
        ('burrito-bean', '豆とチーズのブリトー', 'Bean and cheese burrito', [('トルティーヤ', 1, '枚'), ('ミックスビーンズ', 50, 'g'), ('ピザ用チーズ', 20, 'g'), ('トマト', 40, 'g'), ('ケチャップ', 1, '大さじ'), ('カレー粉', 0.5, '小さじ')],
         'ミックスビーンズとケチャップ、カレー粉を耐熱容器で混ぜ、ふんわりラップをして電子レンジで温める。トマトを角切りにする。トルティーヤに豆、トマト、チーズをのせて巻き、フライパンで両面を軽く焼く。', 'Mix the mixed beans, ketchup and curry powder in a heatproof bowl, cover loosely with plastic wrap and microwave until hot. Dice the tomato. Put the beans, tomato and cheese on the tortilla, roll it up and lightly brown both sides in a frying pan.', 'eth', '豆', 10, ('lunch',)),
        ('burrito-chicken', '鶏肉とピーマンのブリトー', 'Chicken and green pepper burrito', [('トルティーヤ', 1, '枚'), ('鶏むね肉', 60, 'g'), ('ピーマン', 30, 'g'), ('ピザ用チーズ', 15, 'g'), ('油', 1, '小さじ'), ('ケチャップ', 1, '大さじ'), ('カレー粉', 0.5, '小さじ')],
         '鶏肉を1cm角に切り、ピーマンを細切りにする。油を熱したフライパンで鶏肉を炒め、色が変わり中心まで火が通ったら、ピーマンとケチャップ、カレー粉を加えて炒める。トルティーヤに具とチーズをのせて巻く。', 'Cut the chicken into 1 cm cubes and the green pepper into strips. Stir-fry the chicken in a hot, oiled pan until it changes color and is cooked through to the center, then add the green pepper, ketchup and curry powder and stir-fry. Put the filling and cheese on the tortilla and roll it up.', 'eth', '肉', 12, ('lunch',)),
        ('taco-beef', 'ひき肉のタコス風', 'Taco-style tortillas with ground meat', [('トルティーヤ', 2, '枚'), ('合いびき肉', 60, 'g'), ('玉ねぎ', 30, 'g'), ('レタス', 30, 'g'), ('トマト', 40, 'g'), ('ピザ用チーズ', 15, 'g'), ('油', 1, '小さじ'), ('ケチャップ', 1, '大さじ'), ('カレー粉', 0.5, '小さじ'), ('塩', 0.3, 'g')],
         '玉ねぎをみじん切り、レタスを細切り、トマトを角切りにする。油を熱したフライパンで玉ねぎとひき肉をほぐしながら炒め、色が変わり火が通ったら、ケチャップ、カレー粉、塩で味を調える。トルティーヤに肉、野菜、チーズをのせて折る。', 'Mince the onion, shred the lettuce and dice the tomato. Stir-fry the onion and ground meat in a hot, oiled pan, breaking it up, until the meat changes color and is cooked through, and season with the ketchup, curry powder and salt. Fold the tortillas around the meat, vegetables and cheese.', 'eth', '肉', 15, ('lunch',)),
        ('oat-risotto-cheese', 'オートミールのチーズリゾット', 'Oatmeal cheese risotto', [('オートミール', 40, 'g'), ('牛乳', 120, 'mL'), ('水', 60, 'mL'), ('コンソメ', 0.5, '小さじ'), ('ピザ用チーズ', 15, 'g'), ('ほうれん草', 30, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
         'ほうれん草を3cmに切る。鍋にオートミール、牛乳、水、コンソメを入れて、混ぜながら煮る。ほうれん草を加えてやわらかくなるまで煮て、チーズ、塩、こしょうを加える。沸騰させすぎない。', 'Cut the spinach into 3 cm lengths. Put the oatmeal, milk, water and bouillon in a pot and cook, stirring. Add the spinach and simmer until tender, then add the cheese, salt and pepper. Do not let it boil hard.', 'yo', '豆', 10, ('lunch', 'breakfast')),
        ('oat-tomato', 'オートミールのトマト煮込み', 'Oatmeal simmered in tomato', [('オートミール', 40, 'g'), ('ホールトマト缶', 100, 'g'), ('玉ねぎ', 30, 'g'), ('鶏ひき肉', 40, 'g'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('水', 80, 'mL')],
         '玉ねぎをみじん切りにする。鍋にひき肉と玉ねぎを入れてほぐしながら炒め、色が変わり火が通ったら、ホールトマト、水、コンソメ、塩を加えて崩しながら煮る。オートミールを加えて、やわらかくなるまで煮て、こしょうで味を調える。', 'Mince the onion. Stir-fry the ground chicken and onion in a pot, breaking it up, until the meat changes color and is cooked through, then add the whole tomatoes, water, bouillon and salt and simmer, breaking up the tomatoes. Add the oatmeal and simmer until soft, and season with pepper.', 'yo', '肉', 12, ('lunch', 'breakfast')),
        ('oat-okonomi', 'オートミールのお好み焼き風', 'Oatmeal savory pancake', [('オートミール', 30, 'g'), ('卵', 1, '個'), ('キャベツ', 60, 'g'), ('かに風味かまぼこ', 20, 'g'), ('水', 60, 'mL'), ('油', 1, '小さじ'), ('ウスターソース', 1, '小さじ'), ('マヨネーズ', 1, '大さじ')],
         'キャベツを粗みじん切りにし、かに風味かまぼこをほぐす。ボウルにオートミールと水を入れて5分ほどおき、卵、キャベツ、かに風味かまぼこを混ぜる。油を熱したフライパンに広げ、ふたをして両面を焼き、中まで火が通るまで焼く。ウスターソースとマヨネーズをかける。', 'Chop the cabbage coarsely and shred the imitation crab. Soak the oatmeal in the water for about 5 minutes, then mix in the egg, cabbage and crab. Spread in a hot, oiled frying pan, cover, and cook both sides until set all the way through. Top with the Worcestershire sauce and mayonnaise.', 'wa', '卵', 14, ('lunch',)),
        ('oat-egg-bowl', 'オートミールの卵とじ雑炊風', 'Oatmeal and egg porridge', [('オートミール', 40, 'g'), ('卵', 1, '個'), ('長ねぎ', 15, 'g'), ('和風だし', 0.5, '小さじ'), ('しょうゆ', 1, '小さじ'), ('水', 150, 'mL')],
         '長ねぎを小口切りにする。鍋に水と和風だしを入れて煮立て、オートミールを加えて煮る。しょうゆで味を調え、溶き卵を回し入れて、卵に火が通ったら長ねぎを散らす。', 'Slice the leek. Bring the water and dashi granules to a boil and cook the oatmeal in it. Season with the soy sauce, pour in the beaten egg, and once it is cooked, scatter with the leek.', 'wa', '卵', 8, ('lunch', 'breakfast')),
        ('yogurt-bowl', 'ヨーグルトとオートミールのりんごボウル', 'Yogurt and oatmeal bowl with apple', [('オートミール', 30, 'g'), ('無糖ヨーグルト', 100, 'g'), ('りんご', 60, 'g'), ('牛乳', 50, 'mL')],
         'りんごをよく洗い、皮つきのまま角切りにする。オートミールを牛乳でふやかす。器に入れ、ヨーグルトとりんごをのせる。', 'Wash the apple well and dice it with the skin on. Soften the oatmeal in the milk. Put it in a bowl and top with the yogurt and apple.', 'yo', '豆', 5, ('lunch', 'breakfast', 'breakfast_only', 'noheat')),
    ]
    for (id_, title, en, ings, method, method_en, cuisine, group, minutes, flags) in spec:
        add(id_, title, en, ings, method, method_en, cuisine, group, minutes, flags)
    return list(OUT)
