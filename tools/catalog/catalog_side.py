"""Side dishes (salads, dressed vegetables, sautés, soups, pickles) and new staples."""
from catalog_core import Dish
from catalog_main1 import tidy, cap

# --------------------------------------------------------------- vegetable preparation snippets
# id: (ingredient rows, title word, title en, prep ja, prep en, cooked?)   cooked: True = needs the microwave
VEGS = {
    'lettuce': ([('レタス', 50, 'g')], 'レタス', 'lettuce', 'レタスを洗ってちぎる。', 'Wash and tear the lettuce.', False),
    'tomato': ([('トマト', 70, 'g')], 'トマト', 'tomato', 'トマトをくし形に切る。', 'Cut the tomato into wedges.', False),
    'minitomato': ([('ミニトマト', 60, 'g')], 'ミニトマト', 'cherry tomato', 'ミニトマトを半分に切る。', 'Halve the cherry tomatoes.', False),
    'cucumber': ([('きゅうり', 60, 'g')], 'きゅうり', 'cucumber', 'きゅうりを薄切りにする。', 'Slice the cucumber thinly.', False),
    'cabbage': ([('キャベツ', 80, 'g')], 'キャベツ', 'cabbage', 'キャベツをせん切りにする。', 'Shred the cabbage.', False),
    'carrot': ([('にんじん', 40, 'g')], 'にんじん', 'carrot', 'にんじんをせん切りにする。', 'Shred the carrot.', False),
    'onion': ([('玉ねぎ', 30, 'g')], '玉ねぎ', 'onion', '玉ねぎを薄切りにして水にさらし、水気を切る。', 'Slice the onion thinly, soak in water and drain.', False),
    'daikon': ([('大根', 70, 'g')], '大根', 'daikon', '大根をせん切りにする。', 'Shred the daikon.', False),
    'paprika': ([('パプリカ', 40, 'g')], 'パプリカ', 'bell pepper', 'パプリカの種を取り、細切りにする。', 'Remove the seeds from the bell pepper and cut it into strips.', False),
    'celery': ([('セロリ', 40, 'g')], 'セロリ', 'celery', 'セロリの筋を取り、斜め薄切りにする。', 'Remove the strings from the celery and slice it thinly on the diagonal.', False),
    'mizuna': ([('水菜', 40, 'g')], '水菜', 'mizuna', '水菜を洗い、4cmに切る。', 'Wash the mizuna and cut it into 4 cm lengths.', False),
    'corn': ([('とうもろこし缶', 40, 'g')], 'コーン', 'corn', 'コーンの汁気を切る。', 'Drain the corn.', False),
    'avocado': ([('アボカド', 40, 'g')], 'アボカド', 'avocado', 'アボカドを角切りにする。', 'Dice the avocado.', False),
    'broccoli': ([('ブロッコリー', 60, 'g')], 'ブロッコリー', 'broccoli', 'ブロッコリーを小房に分け、耐熱容器に入れてふんわりラップをし、やわらかくなるまで電子レンジで加熱して冷ます。', 'Break the broccoli into florets, put them in a heatproof bowl, cover loosely with plastic wrap, microwave until tender and let cool.', True),
    'cauliflower': ([('カリフラワー', 60, 'g')], 'カリフラワー', 'cauliflower', 'カリフラワーを小房に分け、耐熱容器に入れてふんわりラップをし、やわらかくなるまで電子レンジで加熱して冷ます。', 'Break the cauliflower into florets, put them in a heatproof bowl, cover loosely with plastic wrap, microwave until tender and let cool.', True),
    'spinach': ([('ほうれん草', 60, 'g')], 'ほうれん草', 'spinach', 'ほうれん草を3cmに切り、耐熱容器に入れてふんわりラップをし、しんなりするまで電子レンジで加熱する。冷まして水気を絞る。', 'Cut the spinach into 3 cm lengths, put it in a heatproof bowl, cover loosely with plastic wrap and microwave until wilted. Cool and squeeze dry.', True),
    'komatsuna': ([('小松菜', 60, 'g')], '小松菜', 'komatsuna', '小松菜を3cmに切り、耐熱容器に入れてふんわりラップをし、しんなりするまで電子レンジで加熱する。冷まして水気を絞る。', 'Cut the komatsuna into 3 cm lengths, put it in a heatproof bowl, cover loosely with plastic wrap and microwave until wilted. Cool and squeeze dry.', True),
    'ingen': ([('さやいんげん', 50, 'g')], 'いんげん', 'green beans', 'いんげんのへたを取って半分に切り、耐熱容器に入れてふんわりラップをし、やわらかくなるまで電子レンジで加熱して冷ます。', 'Trim the green beans and halve them, put them in a heatproof bowl, cover loosely with plastic wrap, microwave until tender and let cool.', True),
    'okra': ([('オクラ', 40, 'g')], 'オクラ', 'okra', 'オクラのへたを取り、耐熱容器に入れてふんわりラップをし、電子レンジで加熱して冷まし、小口切りにする。', 'Trim the okra, put it in a heatproof bowl, cover loosely with plastic wrap, microwave, let cool and slice into rounds.', True),
    'asparagus': ([('アスパラガス', 50, 'g')], 'アスパラガス', 'asparagus', 'アスパラガスの根元を切って4cmに切り、耐熱容器に入れてふんわりラップをし、電子レンジで加熱して冷ます。', 'Trim the asparagus and cut it into 4 cm lengths, put it in a heatproof bowl, cover loosely with plastic wrap, microwave and let cool.', True),
    'moyashi': ([('もやし', 80, 'g')], 'もやし', 'bean sprouts', 'もやしを洗い、耐熱容器に入れてふんわりラップをし、電子レンジで加熱する。冷まして水気を切る。', 'Wash the bean sprouts, put them in a heatproof bowl, cover loosely with plastic wrap and microwave. Cool and drain.', True),
    'choyngen': ([('チンゲン菜', 70, 'g')], 'チンゲン菜', 'bok choy', 'チンゲン菜をざく切りにし、耐熱容器に入れてふんわりラップをし、しんなりするまで電子レンジで加熱する。冷まして水気を絞る。', 'Chop the bok choy, put it in a heatproof bowl, cover loosely with plastic wrap and microwave until wilted. Cool and squeeze dry.', True),
    'hakusai': ([('白菜', 100, 'g')], '白菜', 'Chinese cabbage', '白菜をざく切りにし、耐熱容器に入れてふんわりラップをし、しんなりするまで電子レンジで加熱する。冷まして水気を絞る。', 'Chop the Chinese cabbage, put it in a heatproof bowl, cover loosely with plastic wrap and microwave until wilted. Cool and squeeze dry.', True),
    'eggplant': ([('なす', 80, 'g')], 'なす', 'eggplant', 'なすを乱切りにして水にさらし、水気を切って耐熱容器に入れ、ふんわりラップをしてやわらかくなるまで電子レンジで加熱して冷ます。', 'Cut the eggplant into chunks, soak in water, drain, put in a heatproof bowl, cover loosely with plastic wrap, microwave until tender and let cool.', True),
    'cabbage-hot': ([('キャベツ', 80, 'g')], 'キャベツ', 'cabbage', 'キャベツをざく切りにし、耐熱容器に入れてふんわりラップをし、しんなりするまで電子レンジで加熱する。冷まして水気を絞る。', 'Chop the cabbage, put it in a heatproof bowl, cover loosely with plastic wrap and microwave until wilted. Cool and squeeze dry.', True),
    'carrot-hot': ([('にんじん', 50, 'g')], 'にんじん', 'carrot', 'にんじんを細切りにし、耐熱容器に入れてふんわりラップをし、やわらかくなるまで電子レンジで加熱して冷ます。', 'Cut the carrot into thin strips, put it in a heatproof bowl, cover loosely with plastic wrap, microwave until tender and let cool.', True),
    'pumpkin': ([('かぼちゃ', 80, 'g')], 'かぼちゃ', 'pumpkin', 'かぼちゃを一口大に切り、耐熱容器に入れてふんわりラップをし、やわらかくなるまで電子レンジで加熱して冷ます。', 'Cut the pumpkin into bite-size pieces, put it in a heatproof bowl, cover loosely with plastic wrap, microwave until tender and let cool.', True),
    'potato': ([('じゃがいも', 80, 'g')], 'じゃがいも', 'potato', 'じゃがいもを一口大に切って水にさらし、耐熱容器に入れてふんわりラップをし、やわらかくなるまで電子レンジで加熱する。', 'Cut the potato into bite-size pieces and soak in water, put in a heatproof bowl, cover loosely with plastic wrap and microwave until tender.', True),
    'zucchini': ([('ズッキーニ', 70, 'g')], 'ズッキーニ', 'zucchini', 'ズッキーニを半月切りにし、耐熱容器に入れてふんわりラップをし、やわらかくなるまで電子レンジで加熱して冷ます。', 'Cut the zucchini into half-moons, put it in a heatproof bowl, cover loosely with plastic wrap, microwave until tender and let cool.', True),
    'kinoko': ([('しめじ', 40, 'g'), ('しいたけ', 20, 'g')], 'きのこ', 'mushroom', 'しめじをほぐし、しいたけを薄切りにする。耐熱容器に入れてふんわりラップをし、しんなりするまで電子レンジで加熱する。', 'Separate the shimeji and slice the shiitake. Put them in a heatproof bowl, cover loosely with plastic wrap and microwave until soft.', True),
    'eryngii': ([('エリンギ', 50, 'g')], 'エリンギ', 'king oyster mushroom', 'エリンギを短冊切りにし、耐熱容器に入れてふんわりラップをし、しんなりするまで電子レンジで加熱する。', 'Cut the king oyster mushrooms into strips, put them in a heatproof bowl, cover loosely with plastic wrap and microwave until soft.', True),
    'gobo': ([('ごぼう', 40, 'g'), ('にんじん', 20, 'g')], 'ごぼうとにんじん', 'burdock root and carrot', 'ごぼうとにんじんを細切りにし、ごぼうは水にさらして水気を切る。耐熱容器に入れてふんわりラップをし、やわらかくなるまで電子レンジで加熱する。', 'Cut the burdock root and carrot into thin strips and soak the burdock in water and drain. Put them in a heatproof bowl, cover loosely with plastic wrap and microwave until tender.', True),
    'renkon': ([('れんこん', 50, 'g')], 'れんこん', 'lotus root', 'れんこんを薄いいちょう切りにして水にさらし、水気を切って耐熱容器に入れ、ふんわりラップをして火が通るまで電子レンジで加熱する。', 'Cut the lotus root into thin quarter rounds, soak in water, drain, put in a heatproof bowl, cover loosely with plastic wrap and microwave until cooked through.', True),
    'toumyou': ([('豆苗', 50, 'g')], '豆苗', 'pea shoots', '豆苗の根元を切り、半分に切る。耐熱容器に入れてふんわりラップをし、しんなりするまで電子レンジで加熱する。', 'Cut off the roots of the pea shoots and halve them. Put them in a heatproof bowl, cover loosely with plastic wrap and microwave until wilted.', True),
}


def side(id_, title, title_en, ings, method, method_en, cuisine='any', minutes=6, flags=()):
    d = Dish('side', id_, title, minutes, '副菜', tidy(ings), method, title_en, method_en, cuisine)
    d.flags |= set(flags)
    return d


# --------------------------------------------------------------- S1 salads
# dressing: (tag, tag en, ings, step ja, step en, cuisine)
SALAD_DRESS = {
    'ponzu': ('ポン酢サラダ', 'ponzu', [('ポン酢', 1, '大さじ')], 'ポン酢をかける。', 'Pour over the ponzu.', 'wa'),
    'goma': ('ごまだれサラダ', 'sesame dressing', [('しょうゆ', 1, '小さじ'), ('酢', 1, '小さじ'), ('白ごま', 1, '小さじ'), ('砂糖', 0.5, '小さじ')], 'しょうゆ、酢、白ごま、砂糖を混ぜたたれをかける。', 'Pour over a dressing of soy sauce, vinegar, sesame seeds and sugar.', 'wa'),
    'olive': ('オリーブ油サラダ', 'olive oil dressing', [('オリーブ油', 1, '小さじ'), ('酢', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], 'オリーブ油、酢、塩、こしょうを混ぜてかける。', 'Mix the olive oil, vinegar, salt and pepper and pour over.', 'any'),
    'mayo': ('マヨサラダ', 'mayonnaise', [('マヨネーズ', 1, '大さじ'), ('こしょう', 1, '振り')], 'マヨネーズとこしょうで和える。', 'Toss with the mayonnaise and pepper.', 'any'),
    'yogurt': ('ヨーグルトサラダ', 'yogurt dressing', [('無糖ヨーグルト', 40, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], 'ヨーグルト、塩、こしょうを混ぜてかける。', 'Mix the yogurt, salt and pepper and pour over.', 'any'),
    'ume': ('梅サラダ', 'pickled plum dressing', [('梅干し', 1, '個'), ('みりん', 1, '小さじ'), ('ごま油', 0.5, '小さじ')], '種を除いてたたいた梅干しにみりんとごま油を混ぜ、かける。', 'Mash a pickled plum (stone removed), mix in the mirin and sesame oil, and pour over.', 'wa'),
    'chuka': ('中華風サラダ', 'Chinese-style dressing', [('酢', 1, '小さじ'), ('しょうゆ', 1, '小さじ'), ('ごま油', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('白ごま', 0.5, '小さじ')], '酢、しょうゆ、ごま油、砂糖、白ごまを混ぜたたれをかける。', 'Pour over a dressing of vinegar, soy sauce, sesame oil, sugar and sesame seeds.', 'chu'),
}
SALADS = [  # (vegetables..., dressing...)
    (['lettuce', 'tomato'], ['olive', 'ponzu', 'yogurt']), (['lettuce', 'cucumber'], ['goma', 'mayo', 'chuka']), (['cabbage', 'carrot'], ['mayo', 'olive', 'goma']),
    (['cabbage', 'corn'], ['mayo', 'ponzu', 'olive']), (['cucumber', 'carrot'], ['chuka', 'ume', 'yogurt']), (['daikon', 'carrot'], ['ponzu', 'ume', 'goma']),
    (['tomato', 'onion'], ['olive', 'ponzu', 'chuka']), (['minitomato', 'avocado'], ['olive', 'yogurt', 'goma']), (['lettuce', 'paprika'], ['olive', 'mayo', 'yogurt']),
    (['celery', 'carrot'], ['yogurt', 'olive', 'mayo']), (['mizuna', 'tomato'], ['ponzu', 'goma', 'ume']), (['broccoli', 'minitomato'], ['olive', 'mayo', 'goma']),
    (['cauliflower', 'carrot-hot'], ['mayo', 'olive', 'yogurt']), (['spinach', 'tomato'], ['olive', 'goma', 'ponzu']), (['cucumber', 'tomato'], ['chuka', 'olive', 'yogurt']),
    (['pumpkin'], ['mayo', 'yogurt', 'goma']), (['potato', 'cucumber'], ['mayo', 'yogurt']), (['ingen', 'tomato'], ['goma', 'olive']),
    (['okra', 'tomato'], ['ponzu', 'ume', 'chuka']), (['asparagus', 'minitomato'], ['olive', 'mayo', 'ponzu']), (['hakusai', 'carrot'], ['ponzu', 'chuka', 'goma']),
    (['eggplant', 'tomato'], ['chuka', 'olive', 'ponzu']), (['zucchini', 'minitomato'], ['olive', 'yogurt']),
]


def salads():
    out = []
    for vids, dids in SALADS:
        for did in dids:
            tag, tag_en, dings, step, step_en, cuisine = SALAD_DRESS[did]
            rows, titles, titles_en, preps, preps_en, cooked = [], [], [], [], [], False
            for vid in vids:
                r, t, te, p, pe, c = VEGS[vid]
                rows += r
                titles.append(t)
                titles_en.append(te)
                preps.append(p)
                preps_en.append(pe)
                cooked = cooked or c
            title = 'と'.join(titles) + 'の' + tag
            title_en = ' and '.join(titles_en) + ' salad with ' + tag_en
            title_en = cap(title_en)
            method = ''.join(preps) + '器に盛り、' + step
            method_en = ' '.join(preps_en) + ' Put them in a dish. ' + step_en
            out.append(side('salad-' + '-'.join(vids) + '-' + did, title, title_en, rows + dings, method, method_en, cuisine, 8 if cooked else 5, () if cooked else ('noheat',)))
    return out


# --------------------------------------------------------------- S2 dressed vegetables (ohitashi, goma-ae, namul ...)
DRESS = {
    'goma': ('ごま和え', 'with sesame', [('しょうゆ', 1, '小さじ'), ('白ごま', 1, '小さじ'), ('砂糖', 0.5, '小さじ')], 'しょうゆ、白ごま、砂糖で和える。', 'Toss with the soy sauce, sesame seeds and sugar.', 'wa'),
    'namul': ('ナムル', 'namul-style', [('ごま油', 1, '小さじ'), ('塩', 0.3, 'g'), ('白ごま', 0.5, '小さじ')], 'ごま油、塩、白ごまで和える。', 'Toss with the sesame oil, salt and sesame seeds.', 'kr'),
    'ponzu': ('ポン酢和え', 'with ponzu', [('ポン酢', 1, '大さじ')], 'ポン酢で和える。', 'Toss with the ponzu.', 'wa'),
    'ume': ('梅和え', 'with pickled plum', [('梅干し', 1, '個'), ('みりん', 1, '小さじ')], '種を除いてたたいた梅干しとみりんで和える。', 'Toss with mashed pickled plum (stone removed) and the mirin.', 'wa'),
    'misosu': ('酢みそ和え', 'with vinegared miso', [('みそ', 1, '小さじ'), ('酢', 1, '小さじ'), ('砂糖', 0.5, '小さじ')], 'みそ、酢、砂糖を混ぜて和える。', 'Mix the miso, vinegar and sugar and toss.', 'wa'),
    'mayo': ('マヨ和え', 'with mayonnaise', [('マヨネーズ', 1, '大さじ'), ('こしょう', 1, '振り')], 'マヨネーズとこしょうで和える。', 'Toss with the mayonnaise and pepper.', 'any'),
}
DRESSED = {  # vegetable id: [dressing ids]
    'spinach': ['goma', 'namul', 'ponzu', 'ume'], 'komatsuna': ['goma', 'namul', 'ponzu', 'mayo'], 'broccoli': ['goma', 'mayo', 'ume', 'namul'], 'ingen': ['goma', 'namul', 'misosu', 'mayo'],
    'okra': ['ponzu', 'ume', 'goma'], 'asparagus': ['goma', 'mayo', 'ponzu'], 'moyashi': ['namul', 'ponzu', 'goma'], 'choyngen': ['namul', 'goma', 'ponzu'],
    'hakusai': ['goma', 'ponzu', 'ume'], 'cabbage-hot': ['namul', 'ume', 'goma', 'misosu'], 'carrot-hot': ['namul', 'goma', 'misosu'], 'eggplant': ['ponzu', 'misosu', 'goma', 'namul'],
    'toumyou': ['namul', 'goma', 'ponzu'], 'cauliflower': ['mayo', 'ume', 'goma'], 'gobo': ['goma', 'misosu'], 'renkon': ['ume', 'ponzu', 'goma'],
}


def dressed():
    out = []
    for vid, dids in DRESSED.items():
        rows, title, title_en, prep, prep_en, cooked = VEGS[vid]
        for did in dids:
            tag, tag_en, dings, step, step_en, cuisine = DRESS[did]
            t = f'{title}の{tag}'
            te = cap(f'{title_en} {tag_en}') if did != 'namul' else cap(f'{title_en} namul')
            if did == 'namul':
                te = cap(f'{title_en} namul')
            out.append(side(f'dressed-{vid}-{did}', t, te, rows + dings, prep + step, prep_en + ' ' + step_en, cuisine, 7))
    return out


# --------------------------------------------------------------- S3 sautés and hot vegetables
SAUTE_SEAS = {
    'butter': ('バターしょうゆ炒め', 'sautéed in butter and soy sauce', [('バター', 5, 'g'), ('しょうゆ', 0.5, '小さじ'), ('こしょう', 1, '振り')], 'バター', 'バターを溶かしたフライパンで', 'しょうゆとこしょうで味を調える。', 'Season with the soy sauce and pepper.', 'any'),
    'garlic': ('ガーリックソテー', 'garlic-sautéed', [('にんにく', 2, 'g'), ('オリーブ油', 1, '小さじ'), ('塩', 0.3, 'g')], 'オリーブ油', 'オリーブ油と薄切りのにんにくを弱火で熱し、香りが出たところに', '塩で味を調える。', 'Season with the salt.', 'yo'),
    'curry': ('カレー風味炒め', 'curry-flavored', [('カレー粉', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('油', 1, '小さじ')], '油', '油を熱したフライパンで', 'カレー粉と塩で味を調える。', 'Season with the curry powder and salt.', 'eth'),
    'ketchup': ('ケチャップ炒め', 'ketchup-flavored', [('ケチャップ', 1, '大さじ'), ('油', 1, '小さじ'), ('こしょう', 1, '振り')], '油', '油を熱したフライパンで', 'ケチャップとこしょうで味を調える。', 'Season with the ketchup and pepper.', 'yo'),
    'sesame': ('ごま油炒め', 'sautéed in sesame oil', [('ごま油', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], 'ごま油', 'ごま油を熱したフライパンで', '塩とこしょうで味を調える。', 'Season with the salt and pepper.', 'chu'),
}
SAUTE_VEG = {
    'cab': ([('キャベツ', 80, 'g')], 'キャベツ', 'cabbage', 'キャベツをざく切りにする。', 'Chop the cabbage.'),
    'zuc': ([('ズッキーニ', 70, 'g')], 'ズッキーニ', 'zucchini', 'ズッキーニを半月切りにする。', 'Cut the zucchini into half-moons.'),
    'asp': ([('アスパラガス', 50, 'g')], 'アスパラガス', 'asparagus', 'アスパラガスを4cmに切る。', 'Cut the asparagus into 4 cm lengths.'),
    'mush': ([('エリンギ', 50, 'g'), ('しめじ', 30, 'g')], 'きのこ', 'mushroom', 'エリンギを短冊切りにし、しめじをほぐす。', 'Cut the king oyster mushrooms into strips and separate the shimeji.'),
    'cau': ([('カリフラワー', 60, 'g')], 'カリフラワー', 'cauliflower', 'カリフラワーを小房に分ける。', 'Break the cauliflower into florets.'),
    'nas': ([('なす', 80, 'g')], 'なす', 'eggplant', 'なすを乱切りにして水にさらし、水気を切る。', 'Cut the eggplant into chunks, soak in water and drain.'),
    'pap': ([('パプリカ', 40, 'g'), ('玉ねぎ', 30, 'g')], 'パプリカと玉ねぎ', 'bell pepper and onion', 'パプリカを細切り、玉ねぎを薄切りにする。', 'Cut the bell pepper into strips and slice the onion.'),
    'spi': ([('ほうれん草', 60, 'g')], 'ほうれん草', 'spinach', 'ほうれん草を3cmに切る。', 'Cut the spinach into 3 cm lengths.'),
    'cor': ([('とうもろこし缶', 40, 'g'), ('玉ねぎ', 30, 'g')], 'コーンと玉ねぎ', 'corn and onion', 'コーンの汁気を切り、玉ねぎを薄切りにする。', 'Drain the corn and slice the onion.'),
    'ing': ([('さやいんげん', 50, 'g')], 'いんげん', 'green beans', 'いんげんのへたを取り、半分に切る。', 'Trim the green beans and halve them.'),
    'oku': ([('オクラ', 40, 'g')], 'オクラ', 'okra', 'オクラのへたを取り、斜めに切る。', 'Trim the okra and cut it diagonally.'),
    'bro': ([('ブロッコリー', 60, 'g')], 'ブロッコリー', 'broccoli', 'ブロッコリーを小房に分ける。', 'Break the broccoli into florets.'),
    'cho': ([('チンゲン菜', 70, 'g')], 'チンゲン菜', 'bok choy', 'チンゲン菜をざく切りにする。', 'Chop the bok choy.'),
    'moy': ([('もやし', 80, 'g'), ('ニラ', 20, 'g')], 'もやしとニラ', 'bean sprouts and garlic chives', 'もやしを洗い、ニラを3cmに切る。', 'Wash the bean sprouts and cut the garlic chives into 3 cm lengths.'),
    'car': ([('にんじん', 50, 'g')], 'にんじん', 'carrot', 'にんじんを細切りにする。', 'Cut the carrot into thin strips.'),
}
SAUTES = {
    'cab': ['butter', 'curry', 'sesame'], 'zuc': ['garlic', 'butter', 'ketchup'], 'asp': ['butter', 'garlic', 'sesame'], 'mush': ['butter', 'garlic', 'curry'],
    'cau': ['curry', 'garlic', 'butter'], 'nas': ['garlic', 'ketchup', 'sesame'], 'pap': ['garlic', 'ketchup', 'curry'], 'spi': ['butter', 'garlic', 'sesame'],
    'cor': ['butter', 'curry'], 'ing': ['butter', 'sesame', 'garlic'], 'oku': ['butter', 'garlic'], 'bro': ['garlic', 'butter', 'sesame'], 'cho': ['sesame', 'garlic'],
    'moy': ['sesame', 'curry'], 'car': ['butter', 'curry', 'sesame'],
}


def sautes():
    out = []
    for vid, sids in SAUTES.items():
        rows, title, title_en, prep, prep_en = SAUTE_VEG[vid]
        for sid in sids:
            tag, tag_en, sings, oil, lead, step, step_en, cuisine = SAUTE_SEAS[sid]
            method = prep + lead + 'やわらかくなるまで炒める。' + step
            if sid == 'garlic':
                method = prep + lead + 'やわらかくなるまで炒める。' + step
            method_en = prep_en + ' ' + {'butter': 'Melt the butter in a frying pan and stir-fry until tender. ', 'garlic': 'Heat the olive oil and sliced garlic over low heat until fragrant, add the vegetables and stir-fry until tender. ',
                                         'curry': 'Heat the oil in a frying pan and stir-fry until tender. ', 'ketchup': 'Heat the oil in a frying pan and stir-fry until tender. ',
                                         'sesame': 'Heat the sesame oil in a frying pan and stir-fry until tender. '}[sid] + step_en
            if sid == 'garlic':
                method = prep + 'オリーブ油と薄切りのにんにくを弱火で熱し、香りが出たら野菜を加えて、やわらかくなるまで炒める。' + step
            elif sid == 'butter':
                method = prep + 'バターを溶かしたフライパンで、やわらかくなるまで炒める。' + step
            out.append(side(f'saute-{vid}-{sid}', f'{title}の{tag}', cap(f'{title_en} {tag_en}'), rows + sings, method, method_en, cuisine, 8))
    return out


# --------------------------------------------------------------- S4 soups
SOUPS = []


def soup(id_, title, title_en, ings, method, method_en, cuisine, minutes=8):
    SOUPS.append(side(id_, title, title_en, ings, method, method_en, cuisine, minutes, ('soup',)))


def soups():
    SOUPS.clear()
    # miso soups: (id, title, en, vegetables ings, prep ja, prep en)
    miso = [
        ('nameko-negi', 'なめことねぎのみそ汁', 'Miso soup with nameko and leek', [('なめこ', 40, 'g'), ('長ねぎ', 15, 'g')], 'なめこをさっと洗い、長ねぎを小口切りにする。', 'Rinse the nameko briefly and slice the leek.'),
        ('jaga-onion', 'じゃがいもと玉ねぎのみそ汁', 'Miso soup with potato and onion', [('じゃがいも', 50, 'g'), ('玉ねぎ', 30, 'g')], 'じゃがいもを薄いいちょう切り、玉ねぎを薄切りにする。', 'Cut the potato into thin quarter rounds and slice the onion.'),
        ('kabu-aburaage', 'かぶと油揚げのみそ汁', 'Miso soup with turnip and fried tofu', [('かぶ', 60, 'g'), ('油揚げ', 0.5, '枚')], 'かぶをくし形に切り、油揚げを細切りにする。', 'Cut the turnip into wedges and slice the fried tofu into strips.'),
        ('komatsuna-tofu', '小松菜と豆腐のみそ汁', 'Miso soup with komatsuna and tofu', [('小松菜', 40, 'g'), ('木綿豆腐', 50, 'g')], '小松菜を3cmに切り、豆腐を角切りにする。', 'Cut the komatsuna into 3 cm lengths and dice the tofu.'),
        ('moyashi-nira', 'もやしとニラのみそ汁', 'Miso soup with bean sprouts and garlic chives', [('もやし', 50, 'g'), ('ニラ', 15, 'g')], 'もやしを洗い、ニラを3cmに切る。', 'Wash the bean sprouts and cut the garlic chives into 3 cm lengths.'),
        ('shimeji-aburaage', 'しめじと油揚げのみそ汁', 'Miso soup with shimeji and fried tofu', [('しめじ', 40, 'g'), ('油揚げ', 0.5, '枚')], 'しめじをほぐし、油揚げを細切りにする。', 'Separate the shimeji and slice the fried tofu into strips.'),
        ('nasu', 'なすと長ねぎのみそ汁', 'Miso soup with eggplant and leek', [('なす', 60, 'g'), ('長ねぎ', 15, 'g')], 'なすを半月切りにして水にさらし、長ねぎを小口切りにする。', 'Cut the eggplant into half-moons and soak in water, and slice the leek.'),
        ('cabbage-egg', 'キャベツと卵のみそ汁', 'Miso soup with cabbage and egg', [('キャベツ', 50, 'g'), ('卵', 1, '個')], 'キャベツをざく切りにする。', 'Chop the cabbage.'),
        ('root', '根菜のみそ汁', 'Miso soup with root vegetables', [('大根', 40, 'g'), ('にんじん', 20, 'g'), ('ごぼう', 20, 'g')], '大根とにんじんを薄いいちょう切りにし、ごぼうを斜め薄切りにして水にさらす。', 'Cut the daikon and carrot into thin quarter rounds and slice the burdock root thinly on the diagonal and soak it in water.'),
        ('satoimo-negi', '里いもと長ねぎのみそ汁', 'Miso soup with taro and leek', [('里いも', 60, 'g'), ('長ねぎ', 15, 'g')], '里いもの皮をむいて一口大に切り、長ねぎを小口切りにする。', 'Peel the taro and cut it into bite-size pieces, and slice the leek.'),
        ('kabocha', 'かぼちゃのみそ汁', 'Miso soup with pumpkin', [('かぼちゃ', 60, 'g'), ('玉ねぎ', 20, 'g')], 'かぼちゃを薄切り、玉ねぎを薄切りにする。', 'Slice the pumpkin and the onion thinly.'),
        ('enoki-tofu', 'えのきと豆腐のみそ汁', 'Miso soup with enoki and tofu', [('えのき', 40, 'g'), ('木綿豆腐', 50, 'g')], 'えのきの石づきを取って半分に切り、豆腐を角切りにする。', 'Trim and halve the enoki and dice the tofu.'),
        ('spinach-egg', 'ほうれん草と卵のみそ汁', 'Miso soup with spinach and egg', [('ほうれん草', 40, 'g'), ('卵', 1, '個')], 'ほうれん草を3cmに切る。', 'Cut the spinach into 3 cm lengths.'),
        ('hakusai-shiitake', '白菜としいたけのみそ汁', 'Miso soup with Chinese cabbage and shiitake', [('白菜', 60, 'g'), ('しいたけ', 20, 'g')], '白菜をざく切り、しいたけを薄切りにする。', 'Chop the Chinese cabbage and slice the shiitake.'),
        ('broccoli-corn', 'ブロッコリーとコーンのみそ汁', 'Miso soup with broccoli and corn', [('ブロッコリー', 40, 'g'), ('とうもろこし缶', 20, 'g')], 'ブロッコリーを小房に分け、コーンの汁気を切る。', 'Break the broccoli into florets and drain the corn.'),
        ('okra-tomato', 'オクラとトマトのみそ汁', 'Miso soup with okra and tomato', [('オクラ', 30, 'g'), ('トマト', 40, 'g')], 'オクラを小口切り、トマトを角切りにする。', 'Slice the okra into rounds and dice the tomato.'),
        ('zucchini-onion', 'ズッキーニと玉ねぎのみそ汁', 'Miso soup with zucchini and onion', [('ズッキーニ', 50, 'g'), ('玉ねぎ', 30, 'g')], 'ズッキーニを半月切り、玉ねぎを薄切りにする。', 'Cut the zucchini into half-moons and slice the onion.'),
        ('tofu-wakame-neg', '豆腐とわかめと長ねぎのみそ汁', 'Miso soup with tofu, wakame and leek', [('木綿豆腐', 50, 'g'), ('乾燥わかめ', 1, 'g'), ('長ねぎ', 25, 'g')], '豆腐を角切り、長ねぎを小口切りにし、わかめは水で戻す。', 'Dice the tofu, slice the leek and rehydrate the wakame.'),
        ('mizuna-aburaage', '水菜と油揚げのみそ汁', 'Miso soup with mizuna and fried tofu', [('水菜', 30, 'g'), ('油揚げ', 0.5, '枚')], '水菜を4cmに切り、油揚げを細切りにする。', 'Cut the mizuna into 4 cm lengths and slice the fried tofu into strips.'),
        ('daikon-carrot-pork', '大根とにんじんのみそ汁', 'Miso soup with daikon and carrot', [('大根', 50, 'g'), ('にんじん', 25, 'g')], '大根とにんじんを薄いいちょう切りにする。', 'Cut the daikon and carrot into thin quarter rounds.'),
        ('eryngii-onion', 'エリンギと玉ねぎのみそ汁', 'Miso soup with king oyster mushroom and onion', [('エリンギ', 40, 'g'), ('玉ねぎ', 30, 'g')], 'エリンギを短冊切り、玉ねぎを薄切りにする。', 'Cut the king oyster mushrooms into strips and slice the onion.'),
        ('kamaboko-negi', 'かに風味かまぼこと小ねぎのみそ汁', 'Miso soup with imitation crab and green onion', [('かに風味かまぼこ', 25, 'g'), ('小ねぎ', 10, 'g'), ('白菜', 40, 'g')], 'かに風味かまぼこをほぐし、小ねぎを小口切りにし、白菜をざく切りにする。', 'Shred the imitation crab, slice the small green onion and chop the Chinese cabbage.'),
    ]
    for id_, title, en, veg, prep, prep_en in miso:
        eggs = any(n == '卵' for n, _, _ in veg)
        ings = veg + [('和風だし', 0.5, '小さじ'), ('みそ', 1, '小さじ'), ('水', 150, 'mL')]
        method = prep + '鍋に水と和風だしを入れて煮立て、具を加えてやわらかくなるまで煮る。' + ('卵を落として、卵に火が通るまで煮る。' if eggs else '') + '火を弱めてみそを溶き入れる。'
        method_en = prep_en + ' Bring the water and dashi granules to a boil, add the ingredients and simmer until tender. ' + ('Drop in the egg and simmer until it is cooked. ' if eggs else '') + 'Lower the heat and stir in the miso.'
        soup('miso-' + id_, title, en, ings, method, method_en, 'wa', 8)
    # Western soups (bouillon): (id, title, en, ings, prep ja, prep en, cook ja, cook en)
    western = [
        ('tomato-onion', 'トマトと玉ねぎのスープ', 'Tomato and onion soup', [('トマト', 80, 'g'), ('玉ねぎ', 30, 'g'), ('こしょう', 1, '振り')], 'トマトを角切り、玉ねぎを薄切りにする。', 'Dice the tomato and slice the onion.', 'トマトと玉ねぎを加え、やわらかくなるまで煮る。', 'Add the tomato and onion and simmer until soft.'),
        ('cabbage-bacon', 'キャベツとベーコンのスープ', 'Cabbage and bacon soup', [('キャベツ', 60, 'g'), ('ベーコン', 10, 'g'), ('こしょう', 1, '振り')], 'キャベツをざく切りにし、ベーコンを細切りにする。', 'Chop the cabbage and cut the bacon into strips.', 'ベーコンとキャベツを加え、キャベツがやわらかくなり、ベーコンに火が通るまで煮る。', 'Add the bacon and cabbage and simmer until the cabbage is tender and the bacon is cooked through.'),
        ('onion', 'オニオンスープ', 'Onion soup', [('玉ねぎ', 80, 'g'), ('こしょう', 1, '振り'), ('油', 1, '小さじ')], '玉ねぎを薄切りにする。', 'Slice the onion thinly.', '玉ねぎを油で、あめ色になるまで炒めてから煮る。', 'Sauté the onion in the oil until golden brown, then simmer.'),
        ('minestrone', 'ミネストローネ', 'Minestrone', [('トマト', 60, 'g'), ('玉ねぎ', 30, 'g'), ('にんじん', 20, 'g'), ('セロリ', 20, 'g'), ('キャベツ', 30, 'g'), ('ミックスビーンズ', 30, 'g'), ('こしょう', 1, '振り')], '野菜をすべて1cm角に切る。', 'Cut all the vegetables into 1 cm pieces.', '野菜とミックスビーンズを加え、やわらかくなるまで煮る。', 'Add the vegetables and mixed beans and simmer until tender.'),
        ('broccoli', 'ブロッコリーのスープ', 'Broccoli soup', [('ブロッコリー', 60, 'g'), ('玉ねぎ', 20, 'g'), ('こしょう', 1, '振り')], 'ブロッコリーを小房に分け、玉ねぎを薄切りにする。', 'Break the broccoli into florets and slice the onion.', 'ブロッコリーと玉ねぎを加え、やわらかくなるまで煮る。', 'Add the broccoli and onion and simmer until tender.'),
        ('spinach-mushroom', 'ほうれん草とマッシュルームのスープ', 'Spinach and button mushroom soup', [('ほうれん草', 40, 'g'), ('マッシュルーム', 30, 'g'), ('こしょう', 1, '振り')], 'ほうれん草を3cmに切り、マッシュルームを薄切りにする。', 'Cut the spinach into 3 cm lengths and slice the button mushrooms.', 'マッシュルームとほうれん草を加え、しんなりするまで煮る。', 'Add the mushrooms and spinach and simmer until wilted.'),
        ('zucchini', 'ズッキーニとトマトのスープ', 'Zucchini and tomato soup', [('ズッキーニ', 60, 'g'), ('トマト', 50, 'g'), ('こしょう', 1, '振り')], 'ズッキーニを半月切り、トマトを角切りにする。', 'Cut the zucchini into half-moons and dice the tomato.', 'ズッキーニとトマトを加え、やわらかくなるまで煮る。', 'Add the zucchini and tomato and simmer until tender.'),
        ('cabbage-corn', 'キャベツとコーンのスープ', 'Cabbage and corn soup', [('キャベツ', 60, 'g'), ('とうもろこし缶', 30, 'g'), ('こしょう', 1, '振り')], 'キャベツをざく切りにし、コーンの汁気を切る。', 'Chop the cabbage and drain the corn.', 'キャベツとコーンを加え、やわらかくなるまで煮る。', 'Add the cabbage and corn and simmer until tender.'),
        ('mushroom', 'きのこのスープ', 'Mushroom soup', [('しめじ', 30, 'g'), ('マッシュルーム', 30, 'g'), ('玉ねぎ', 20, 'g'), ('こしょう', 1, '振り')], 'しめじをほぐし、マッシュルームと玉ねぎを薄切りにする。', 'Separate the shimeji and slice the button mushrooms and onion.', 'きのこと玉ねぎを加え、しんなりするまで煮る。', 'Add the mushrooms and onion and simmer until soft.'),
    ]
    for id_, title, en, veg, prep, prep_en, cook, cook_en in western:
        ings = veg + [('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('水', 180, 'mL')]
        method = prep + '鍋に水とコンソメを入れて煮立て、' + cook + '塩を加え、こしょうがあれば振る。'.replace('こしょうがあれば振る', 'こしょうを振る')
        if not any(n == 'こしょう' for n, _, _ in veg):
            method = method.replace('、こしょうを振る', '')
        method_en = prep_en + ' Bring the water and bouillon to a boil, ' + cook_en[0].lower() + cook_en[1:] + ' Add the salt' + (' and sprinkle with pepper.' if any(n == 'こしょう' for n, _, _ in veg) else '.')
        soup('western-' + id_, title, en, ings, method, method_en, 'yo', 12)
    # milk-based soups
    for id_, title, en, veg, prep, prep_en in [
        ('corn', 'コーンのミルクスープ', 'Corn milk soup', [('とうもろこし缶', 50, 'g'), ('玉ねぎ', 30, 'g')], '玉ねぎをみじん切りにし、コーンの汁気を切る。', 'Mince the onion and drain the corn.'),
        ('pumpkin', 'かぼちゃのミルクスープ', 'Pumpkin milk soup', [('かぼちゃ', 80, 'g'), ('玉ねぎ', 20, 'g')], 'かぼちゃを薄切り、玉ねぎを薄切りにする。', 'Slice the pumpkin and onion thinly.'),
        ('potato', 'じゃがいものミルクスープ', 'Potato milk soup', [('じゃがいも', 80, 'g'), ('玉ねぎ', 30, 'g')], 'じゃがいもと玉ねぎを薄切りにする。', 'Slice the potato and onion thinly.'),
        ('cauliflower', 'カリフラワーのミルクスープ', 'Cauliflower milk soup', [('カリフラワー', 70, 'g'), ('玉ねぎ', 20, 'g')], 'カリフラワーを小房に分け、玉ねぎを薄切りにする。', 'Break the cauliflower into florets and slice the onion.'),
        ('spinach', 'ほうれん草のミルクスープ', 'Spinach milk soup', [('ほうれん草', 50, 'g'), ('玉ねぎ', 20, 'g')], 'ほうれん草を3cmに切り、玉ねぎを薄切りにする。', 'Cut the spinach into 3 cm lengths and slice the onion.'),
    ]:
        ings = veg + [('牛乳', 100, 'mL'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('水', 80, 'mL')]
        method = prep + '鍋に水とコンソメを入れて煮立て、野菜を加えてやわらかくなるまで煮る。牛乳を加えて温め、塩とこしょうで味を調える。沸騰させすぎない。'
        method_en = prep_en + ' Bring the water and bouillon to a boil, add the vegetables and simmer until tender. Add the milk and heat through, season with salt and pepper, and do not let it boil hard.'
        soup('milk-' + id_, title, en, ings, method, method_en, 'yo', 12)
    # Chinese and Korean soups
    chinese = [
        ('egg-negi', '卵とチンゲン菜の中華スープ', 'Chinese egg and bok choy soup', [('卵', 1, '個'), ('チンゲン菜', 40, 'g'), ('長ねぎ', 10, 'g')], 'チンゲン菜をざく切りにし、長ねぎを小口切りにする。', 'Chop the bok choy and slice the leek.', '鍋に水と鶏がらスープの素を入れて煮立て、チンゲン菜と長ねぎを加えてしんなりするまで煮る。溶き卵を回し入れ、卵に火が通ったら、塩とこしょうで味を調え、ごま油を加える。', 'Bring the water and stock granules to a boil, add the bok choy and leek and simmer until soft. Pour in the beaten egg, and once it is cooked, season with salt and pepper and add the sesame oil.'),
        ('wakame', 'わかめと白菜の中華スープ', 'Chinese wakame and cabbage soup', [('乾燥わかめ', 1, 'g'), ('白菜', 50, 'g')], '乾燥わかめを水で戻して水気を絞り、白菜をざく切りにする。', 'Rehydrate the wakame in water and squeeze it dry, and chop the Chinese cabbage.', '鍋に水と鶏がらスープの素を入れて煮立て、白菜を加えてやわらかくなるまで煮る。わかめを加え、塩とこしょうで味を調え、ごま油を加える。', 'Bring the water and stock granules to a boil and simmer the Chinese cabbage until tender. Add the wakame, season with salt and pepper, and add the sesame oil.'),
        ('moyashi-nira', 'もやしとニラの中華スープ', 'Chinese bean sprout and garlic chive soup', [('もやし', 50, 'g'), ('ニラ', 15, 'g')], 'もやしを洗い、ニラを3cmに切る。', 'Wash the bean sprouts and cut the garlic chives into 3 cm lengths.', '鍋に水と鶏がらスープの素を入れて煮立て、もやしとニラを加えてさっと煮る。塩とこしょうで味を調え、ごま油を加える。', 'Bring the water and stock granules to a boil, add the bean sprouts and garlic chives and cook briefly. Season with salt and pepper and add the sesame oil.'),
        ('cho-eno', 'チンゲン菜とえのきの中華スープ', 'Chinese bok choy and enoki soup', [('チンゲン菜', 50, 'g'), ('えのき', 30, 'g')], 'チンゲン菜をざく切りにし、えのきの石づきを取って半分に切る。', 'Chop the bok choy and trim and halve the enoki.', '鍋に水と鶏がらスープの素を入れて煮立て、えのきとチンゲン菜を加えてしんなりするまで煮る。塩とこしょうで味を調え、ごま油を加える。', 'Bring the water and stock granules to a boil, add the enoki and bok choy and simmer until soft. Season with salt and pepper and add the sesame oil.'),
        ('corn-egg', 'コーンと卵の中華スープ', 'Chinese corn and egg soup', [('とうもろこし缶', 30, 'g'), ('卵', 1, '個'), ('片栗粉', 1, '小さじ')], 'コーンの汁気を切る。', 'Drain the corn.', '鍋に水と鶏がらスープの素を入れて煮立て、コーンを加える。水溶きの片栗粉（片栗粉に同量の水を混ぜたもの）でとろみをつけ、溶き卵を回し入れて、卵に火が通ったら、塩とこしょうで味を調え、ごま油を加える。', 'Bring the water and stock granules to a boil and add the corn. Thicken with potato starch mixed with an equal amount of water, pour in the beaten egg, and once it is cooked, season with salt and pepper and add the sesame oil.'),
        ('tomato-egg', 'トマトと卵の中華スープ', 'Chinese tomato and egg soup', [('トマト', 60, 'g'), ('卵', 1, '個')], 'トマトを角切りにする。', 'Dice the tomato.', '鍋に水と鶏がらスープの素を入れて煮立て、トマトを加えて1分ほど煮る。溶き卵を回し入れ、卵に火が通ったら、塩とこしょうで味を調え、ごま油を加える。', 'Bring the water and stock granules to a boil, add the tomato and simmer for about 1 minute. Pour in the beaten egg, and once it is cooked, season with salt and pepper and add the sesame oil.'),
        ('harusame', '春雨と小松菜のスープ', 'Glass noodle and komatsuna soup', [('春雨', 15, 'g'), ('小松菜', 40, 'g')], '小松菜を3cmに切る。春雨は表示どおりに戻して食べやすく切る。', 'Cut the komatsuna into 3 cm lengths. Rehydrate the glass noodles as directed and cut them shorter.', '鍋に水と鶏がらスープの素を入れて煮立て、小松菜と春雨を加えて温める。塩とこしょうで味を調え、ごま油を加える。', 'Bring the water and stock granules to a boil, add the komatsuna and glass noodles and heat through. Season with salt and pepper and add the sesame oil.'),
        ('mushroom', 'きのこの中華スープ', 'Chinese mushroom soup', [('しいたけ', 20, 'g'), ('えのき', 30, 'g'), ('長ねぎ', 10, 'g')], 'しいたけを薄切り、えのきの石づきを取って半分に切り、長ねぎを小口切りにする。', 'Slice the shiitake, trim and halve the enoki and slice the leek.', '鍋に水と鶏がらスープの素を入れて煮立て、きのこを加えてしんなりするまで煮る。長ねぎを加え、塩とこしょうで味を調え、ごま油を加える。', 'Bring the water and stock granules to a boil and simmer the mushrooms until soft. Add the leek, season with salt and pepper and add the sesame oil.'),
    ]
    for id_, title, en, veg, prep, prep_en, cook, cook_en in chinese:
        ings = veg + [('鶏がらスープの素', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り'), ('ごま油', 0.5, '小さじ'), ('水', 180, 'mL')]
        soup('chuka-' + id_, title, en, ings, prep + cook, prep_en + ' ' + cook_en, 'chu', 8)
    korean = [
        ('wakame', 'わかめともやしのスープ（韓国風）', 'Korean-style wakame and bean sprout soup', [('乾燥わかめ', 2, 'g'), ('もやし', 40, 'g'), ('長ねぎ', 10, 'g')], '乾燥わかめを水で戻して水気を絞り、もやしを洗い、長ねぎを小口切りにする。', 'Rehydrate the wakame in water and squeeze it dry, wash the bean sprouts and slice the leek.', 'ごま油でわかめを軽く炒め、水と鶏がらスープの素、しょうゆを加えて煮立て、もやしと長ねぎを加えてさっと煮る。', 'Lightly stir-fry the wakame in the sesame oil, add the water, stock granules and soy sauce, bring to a boil, add the bean sprouts and leek and cook briefly.'),
        ('moyashi', 'もやしのスープ（韓国風）', 'Korean-style bean sprout soup', [('もやし', 60, 'g'), ('ニラ', 15, 'g'), ('にんにく', 2, 'g')], 'もやしを洗い、ニラを3cmに切る。にんにくをすりおろす。', 'Wash the bean sprouts, cut the garlic chives into 3 cm lengths and grate the garlic.', '鍋に水、鶏がらスープの素、しょうゆ、おろしにんにくを入れて煮立て、もやしを加えて3分ほど煮る。ニラを加え、ごま油を加える。', 'Bring the water, stock granules, soy sauce and grated garlic to a boil, add the bean sprouts and simmer for about 3 minutes. Add the garlic chives and the sesame oil.'),
        ('tofu-kimchi', '豆腐とキムチのスープ', 'Tofu and kimchi soup', [('絹ごし豆腐', 60, 'g'), ('キムチ', 30, 'g'), ('もやし', 30, 'g'), ('長ねぎ', 10, 'g')], '豆腐を角切り、キムチを刻み、もやしを洗い、長ねぎを小口切りにする。', 'Dice the tofu, chop the kimchi, wash the bean sprouts and slice the leek.', '鍋に水、鶏がらスープの素を入れて煮立て、キムチ、もやし、豆腐を加えて温める。長ねぎを加え、ごま油を加える。', 'Bring the water and stock granules to a boil, add the kimchi, bean sprouts and tofu and heat through. Add the leek and the sesame oil.'),
    ]
    for id_, title, en, veg, prep, prep_en, cook, cook_en in korean:
        extra = [('鶏がらスープの素', 1, '小さじ'), ('ごま油', 0.5, '小さじ'), ('水', 180, 'mL')]
        if id_ in ('wakame', 'moyashi'):
            extra.append(('しょうゆ', 1, '小さじ'))
        if id_ == 'wakame':
            cook = 'ごま油でわかめを軽く炒め、水と鶏がらスープの素、しょうゆを加えて煮立て、長ねぎを加える。'
        soup('kr-' + id_, title, en, veg + extra, prep + cook, prep_en + ' ' + cook_en, 'kr', 8)
    return list(SOUPS)


# --------------------------------------------------------------- S5 pickles and marinades
PICKLE_VEG = {
    'cucumber': ([('きゅうり', 70, 'g')], 'きゅうり', 'cucumber', 'きゅうりを薄切りにする。', 'Slice the cucumber thinly.'),
    'carrot': ([('にんじん', 50, 'g')], 'にんじん', 'carrot', 'にんじんを細切りにする。', 'Cut the carrot into thin strips.'),
    'daikon': ([('大根', 70, 'g')], '大根', 'daikon', '大根を薄いいちょう切りにする。', 'Cut the daikon into thin quarter rounds.'),
    'cauliflower': ([('カリフラワー', 60, 'g')], 'カリフラワー', 'cauliflower', 'カリフラワーを小房に分ける。', 'Break the cauliflower into florets.'),
    'paprika': ([('パプリカ', 60, 'g')], 'パプリカ', 'bell pepper', 'パプリカの種を取り、細切りにする。', 'Remove the seeds from the bell pepper and cut it into strips.'),
    'celery': ([('セロリ', 50, 'g')], 'セロリ', 'celery', 'セロリの筋を取り、斜め薄切りにする。', 'Remove the strings from the celery and slice it thinly on the diagonal.'),
    'kabu': ([('かぶ', 70, 'g')], 'かぶ', 'turnip', 'かぶを薄いくし形に切る。', 'Cut the turnip into thin wedges.'),
    'cabbage': ([('キャベツ', 80, 'g')], 'キャベツ', 'cabbage', 'キャベツをざく切りにする。', 'Chop the cabbage.'),
    'onion': ([('玉ねぎ', 50, 'g')], '玉ねぎ', 'onion', '玉ねぎを薄切りにする。', 'Slice the onion thinly.'),
    'zucchini': ([('ズッキーニ', 70, 'g')], 'ズッキーニ', 'zucchini', 'ズッキーニを薄い半月切りにする。', 'Cut the zucchini into thin half-moons.'),
    'tomato': ([('ミニトマト', 80, 'g')], 'ミニトマト', 'cherry tomato', 'ミニトマトのへたを取り、半分に切る。', 'Remove the stems from the cherry tomatoes and halve them.'),
}


def pickles():
    out = []
    for vid, (rows, title, title_en, prep, prep_en) in PICKLE_VEG.items():
        out.append(side(f'pickle-{vid}-sweetsour', f'{title}の甘酢漬け', f'{cap(title_en)} in sweet vinegar', rows + [('酢', 2, '小さじ'), ('砂糖', 1, '小さじ'), ('塩', 0.3, 'g')],
                        prep + '酢、砂糖、塩を混ぜた中に入れ、10分ほどおいて味をなじませる。', prep_en + ' Put it in a mixture of the vinegar, sugar and salt and leave for about 10 minutes.', 'any', 12, ('noheat',)))
        out.append(side(f'pickle-{vid}-marinade', f'{title}のマリネ', f'Marinated {title_en}', rows + [('オリーブ油', 1, '小さじ'), ('酢', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
                        prep + 'オリーブ油、酢、塩、こしょうと和え、10分ほどおいて味をなじませる。', prep_en + ' Toss with the olive oil, vinegar, salt and pepper and leave for about 10 minutes.', 'yo', 12, ('noheat',)))
    return out


# --------------------------------------------------------------- new staples
def staples():
    out = []

    def st(id_, title, title_en, ings, method, method_en, cuisine='any', minutes=3, flags=()):
        d = Dish('staple', id_, title, minutes, '主食', tidy(ings), method, title_en, method_en, cuisine)
        d.flags |= set(flags)
        out.append(d)

    warm = '冷蔵・冷凍のご飯は中心まで十分に温める。'
    warm_en = 'Reheat chilled or frozen rice thoroughly.'
    st('rice-sesame', 'ごまご飯', 'Rice with sesame seeds', [('ご飯', 150, 'g'), ('白ごま', 1, '小さじ')], warm + '白ごまを振る。', warm_en + ' Sprinkle with the sesame seeds.')
    st('rice-nori', 'のりご飯', 'Rice with nori', [('ご飯', 150, 'g'), ('焼きのり', 1, '枚')], warm + 'ちぎった焼きのりをのせる。', warm_en + ' Top with torn nori.')
    st('rice-shirasu', 'しらすご飯', 'Rice with baby sardines', [('ご飯', 150, 'g'), ('しらす', 10, 'g')], warm + 'しらすをのせる。', warm_en + ' Top with the baby sardines.')
    st('rice-umeboshi', '梅ご飯', 'Rice with pickled plum', [('ご飯', 150, 'g'), ('梅干し', 1, '個')], warm + '梅干しの種を除いてちぎり、のせる。', warm_en + ' Top with a pickled plum, stone removed and torn.', 'wa')
    st('rice-corn', 'コーンご飯', 'Corn rice', [('ご飯', 150, 'g'), ('とうもろこし缶', 30, 'g'), ('塩', 0.3, 'g')], warm + 'コーンの汁気を切って、塩と一緒にご飯に混ぜる。', warm_en + ' Drain the corn and mix it into the rice with the salt.')
    st('rice-peas', 'グリーンピースご飯', 'Green pea rice', [('ご飯', 150, 'g'), ('グリーンピース', 30, 'g'), ('塩', 0.3, 'g')], warm + 'グリーンピースを表示どおりに加熱し、塩と一緒にご飯に混ぜる。', warm_en + ' Heat the green peas as directed and mix them into the rice with the salt.')
    st('rice-hijiki', 'ひじきご飯', 'Hijiki rice', [('ご飯', 150, 'g'), ('ひじき', 3, 'g'), ('しょうゆ', 0.5, '小さじ'), ('みりん', 0.5, '小さじ')], warm + 'ひじきを水で戻して水気を切り、しょうゆとみりんで煮てご飯に混ぜる。', warm_en + ' Rehydrate the hijiki in water and drain, simmer it with the soy sauce and mirin, and mix it into the rice.', 'wa', 8)
    st('rice-carrot', 'にんじんご飯', 'Carrot rice', [('ご飯', 150, 'g'), ('にんじん', 30, 'g'), ('塩', 0.3, 'g')], warm + 'にんじんをみじん切りにして耐熱容器に入れ、ふんわりラップをして電子レンジで加熱し、塩と一緒にご飯に混ぜる。', warm_en + ' Mince the carrot, microwave it in a heatproof bowl loosely covered, and mix it into the rice with the salt.', 'any', 6)
    st('rice-sweetpotato', 'さつまいもご飯', 'Sweet potato rice', [('ご飯', 130, 'g'), ('さつまいも', 50, 'g'), ('塩', 0.3, 'g')], warm + 'さつまいもを角切りにして耐熱容器に入れ、ふんわりラップをして電子レンジでやわらかくなるまで加熱し、塩と一緒にご飯に混ぜる。', warm_en + ' Dice the sweet potato, microwave it in a heatproof bowl loosely covered until tender, and mix it into the rice with the salt.', 'wa', 8)
    st('rice-garlic', 'ガーリックライス', 'Garlic rice', [('ご飯', 150, 'g'), ('にんにく', 3, 'g'), ('オリーブ油', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], warm + 'オリーブ油と薄切りのにんにくを弱火で熱し、香りが出たらご飯を加えて炒め、塩とこしょうで味を調える。', warm_en + ' Heat the olive oil and sliced garlic over low heat until fragrant, add the rice, stir-fry, and season with salt and pepper.', 'yo', 6)
    st('rice-butter-corn', 'バターコーンライス', 'Butter corn rice', [('ご飯', 150, 'g'), ('とうもろこし缶', 30, 'g'), ('バター', 5, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')], warm + 'コーンの汁気を切る。バターを溶かしたフライパンでコーンとご飯を炒め、塩とこしょうで味を調える。', warm_en + ' Drain the corn. Stir-fry the corn and rice in the melted butter and season with salt and pepper.', 'yo', 6)
    st('rice-tomato', 'トマトライス', 'Tomato rice', [('ご飯', 150, 'g'), ('トマト', 60, 'g'), ('玉ねぎ', 20, 'g'), ('オリーブ油', 1, '小さじ'), ('コンソメ', 0.5, '小さじ'), ('塩', 0.3, 'g')], warm + 'トマトを角切り、玉ねぎをみじん切りにする。オリーブ油で玉ねぎとトマトを炒め、ご飯とコンソメ、塩を加えて炒め合わせる。', warm_en + ' Dice the tomato and mince the onion. Sauté the onion and tomato in the olive oil, add the rice, bouillon and salt and stir-fry together.', 'yo', 8)
    st('rice-herb', 'ハーブライス', 'Herb rice', [('ご飯', 150, 'g'), ('バター', 5, 'g'), ('ドライハーブ', 0.5, '小さじ'), ('塩', 0.3, 'g')], warm + 'バターを溶かしたフライパンでご飯を炒め、ドライハーブと塩で味を調える。', warm_en + ' Stir-fry the rice in the melted butter and season with the dried herbs and salt.', 'yo', 5)
    st('rice-gomoku', '五目炊き込み風ご飯', 'Mixed-ingredient seasoned rice', [('ご飯', 150, 'g'), ('鶏もも肉', 30, 'g'), ('にんじん', 15, 'g'), ('しいたけ', 15, 'g'), ('油揚げ', 0.25, '枚'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('水', 2, '大さじ')],
       warm + '鶏肉、にんじん、しいたけ、油揚げを細かく切る。鍋に具、しょうゆ、みりん、水を入れて、鶏肉の中心まで火が通るまで煮て、ご飯に混ぜる。', warm_en + ' Chop the chicken, carrot, shiitake and fried tofu. Simmer them in a pot with the soy sauce, mirin and water until the chicken is cooked through to the center, then mix into the rice.', 'wa', 10)
    for pid, title, en, ing in [('rye', 'ライ麦パン', 'Rye bread', ('ライ麦パン', 1, '枚')), ('roll', 'ロールパン', 'Dinner rolls', ('ロールパン', 2, '個')), ('bagel', 'ベーグル', 'Bagel', ('ベーグル', 1, '個')),
                                 ('muffin', 'イングリッシュマフィン', 'English muffin', ('イングリッシュマフィン', 1, '個')), ('french', 'フランスパン', 'French bread', ('フランスパン', 2, '枚'))]:
        st(f'bread-{pid}', title, en, [ing], f'{title}をそのまま、または好みでトースターで温める。', f'Serve the {en.lower()} as it is, or warm it in a toaster oven.', 'yo', 3, ('western',))
    st('bread-butter', 'バタートースト', 'Buttered toast', [('全粒粉パン', 1, '枚'), ('バター', 5, 'g')], 'パンをトースターで焼き、バターをのせる。', 'Toast the bread and top with the butter.', 'yo', 4, ('western',))
    st('bread-garlic', 'ガーリックトースト', 'Garlic toast', [('全粒粉パン', 1, '枚'), ('バター', 5, 'g'), ('にんにく', 1, 'g'), ('ドライハーブ', 0.25, '小さじ')], 'バターにすりおろしたにんにくとドライハーブを混ぜてパンに塗り、トースターで焼き色がつくまで焼く。', 'Mix the grated garlic and dried herbs into the butter, spread it on the bread and toast until golden.', 'yo', 5, ('western',))
    st('bread-cheese-herb', 'ハーブチーズトースト', 'Herb cheese toast', [('全粒粉パン', 1, '枚'), ('ピザ用チーズ', 15, 'g'), ('ドライハーブ', 0.25, '小さじ')], 'パンにチーズをのせてドライハーブを振り、トースターでチーズが溶けるまで焼く。', 'Top the bread with the cheese and sprinkle with the dried herbs. Toast until the cheese melts.', 'yo', 5, ('western',))
    st('tortilla-plain', 'トルティーヤ', 'Tortillas', [('トルティーヤ', 2, '枚')], 'トルティーヤをフライパンで軽く温める。', 'Warm the tortillas lightly in a frying pan.', 'yo', 3, ('western',))
    st('potato-steamed', 'ふかしじゃがいも', 'Steamed potato', [('じゃがいも', 150, 'g'), ('塩', 0.3, 'g')], 'じゃがいもを洗って皮つきのまま耐熱容器に入れ、ふんわりラップをして、中まで火が通るまで電子レンジで加熱する。塩を振る。', 'Wash the potato, put it unpeeled in a heatproof bowl, cover loosely with plastic wrap and microwave until cooked through. Sprinkle with the salt.', 'any', 8)
    st('corn-steamed-rice', 'とうもろこしと雑穀ご飯', 'Multigrain rice with corn', [('雑穀ご飯', 130, 'g'), ('とうもろこし缶', 30, 'g')], warm + 'コーンの汁気を切り、ご飯に混ぜる。', warm_en + ' Drain the corn and mix it into the rice.', 'any', 3)
    return out
