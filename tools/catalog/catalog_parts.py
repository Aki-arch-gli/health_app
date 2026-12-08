"""Building blocks shared by the dish patterns: proteins, vegetables, seasoning sets."""

# ---------------------------------------------------------------- proteins
# kind decides the wording of the "cooked through" clause; raw kinds always say so (the safety test checks it).
RAW_KINDS = {'poultry', 'pork', 'beef', 'ground', 'shellfish', 'fish'}


def _p(name, title, en, qty, kind, noun, noun_en, prep, prep_en, unit='g'):
    return dict(name=name, title=title, en=en, qty=qty, unit=unit, kind=kind, noun=noun, noun_en=noun_en,
                prep=prep, prep_en=prep_en, raw=kind in RAW_KINDS)


PROT = {
    'cb': _p('鶏むね肉', '鶏むね肉', 'chicken breast', 90, 'poultry', '鶏肉', 'chicken',
             '鶏肉を一口大のそぎ切りにする。', 'Cut the chicken into bite-size slices.'),
    'cm': _p('鶏もも肉', '鶏もも肉', 'chicken thigh', 90, 'poultry', '鶏肉', 'chicken',
             '鶏肉の余分な脂を取り、一口大に切る。', 'Trim excess fat from the chicken and cut it into bite-size pieces.'),
    'cs': _p('鶏ささみ', '鶏ささみ', 'chicken tenderloin', 80, 'poultry', '鶏肉', 'chicken',
             '鶏肉の筋を取り、一口大のそぎ切りにする。', 'Remove the tendon from the chicken and cut it into bite-size slices.'),
    'pk': _p('豚こま肉', '豚こま肉', 'pork', 85, 'pork', '豚肉', 'pork',
             '豚肉を食べやすい大きさに切る。', 'Cut the pork into bite-size pieces.'),
    'pl': _p('豚ロース薄切り肉', '豚ロース肉', 'pork loin', 80, 'pork', '豚肉', 'pork',
             '豚肉を食べやすい大きさに切る。', 'Cut the pork into bite-size pieces.'),
    'ph': _p('豚ヒレ肉', '豚ヒレ肉', 'pork tenderloin', 90, 'pork', '豚肉', 'pork',
             '豚肉を1cm幅に切る。', 'Cut the pork into slices 1 cm thick.'),
    'bf': _p('牛もも肉', '牛肉', 'beef', 80, 'beef', '牛肉', 'beef',
             '牛肉を食べやすい大きさに切る。', 'Cut the beef into bite-size pieces.'),
    'mg': _p('豚ひき肉', '豚ひき肉', 'ground pork', 80, 'ground', 'ひき肉', 'ground pork', '', ''),
    'tg': _p('鶏ひき肉', '鶏ひき肉', 'ground chicken', 80, 'ground', 'ひき肉', 'ground chicken', '', ''),
    'ag': _p('合いびき肉', '合いびき肉', 'ground beef and pork', 80, 'ground', 'ひき肉', 'ground meat', '', ''),
    'sh': _p('むきえび', 'えび', 'shrimp', 70, 'shellfish', 'えび', 'shrimp',
             'えびの水気を拭く。', 'Pat the shrimp dry.'),
    'sq': _p('いか', 'いか', 'squid', 80, 'shellfish', 'いか', 'squid',
             'いかを食べやすく切り、水気を拭く。', 'Cut the squid into bite-size pieces and pat it dry.'),
    'sk': _p('生鮭', '鮭', 'salmon', 90, 'fish', '鮭', 'salmon',
             '鮭を一口大に切る。', 'Cut the salmon into bite-size pieces.'),
    'cod': _p('生たら', 'たら', 'cod', 100, 'fish', 'たら', 'cod',
              'たらを一口大に切る。', 'Cut the cod into bite-size pieces.'),
    'bu': _p('ぶり', 'ぶり', 'yellowtail', 90, 'fish', 'ぶり', 'yellowtail',
             'ぶりを一口大に切る。', 'Cut the yellowtail into bite-size pieces.'),
    'tn': _p('ツナ水煮缶', 'ツナ', 'tuna', 65, 'canned', 'ツナ', 'tuna',
             'ツナの汁気を切る。', 'Drain the tuna.'),
    'sa': _p('さば水煮缶', 'さば缶', 'canned mackerel', 100, 'canned', 'さば', 'mackerel',
             'さばの汁気を軽く切る。', 'Lightly drain the mackerel.'),
    'tf': _p('木綿豆腐', '豆腐', 'tofu', 150, 'tofu', '豆腐', 'tofu',
             '豆腐の水気を切り、食べやすく切る。', 'Drain the tofu and cut it into bite-size pieces.'),
    'at': _p('厚揚げ', '厚揚げ', 'thick fried tofu', 120, 'tofu', '厚揚げ', 'thick fried tofu',
             '厚揚げを一口大に切る。', 'Cut the thick fried tofu into bite-size pieces.'),
}


def fry_clause(p):
    """The clause that cooks the protein first in a stir-fry; it ends so that 'たら、' or ', then' can follow."""
    k = p['kind']
    n, ne = p['noun'], p['noun_en']
    if k in ('poultry', 'pork', 'beef'):
        return (f'{n}を炒め、色が変わり中心まで火が通ったら',
                f'Stir-fry the {ne} until it changes color and is cooked through to the center.')
    if k == 'ground':
        return (f'{n}をほぐしながら炒め、色が変わり火が通ったら',
                f'Stir-fry the {ne}, breaking it up, until it changes color and is cooked through.')
    if k == 'shellfish':
        return (f'{n}を炒め、色が変わり中心まで火が通ったら',
                f'Stir-fry the {ne} until it changes color and is cooked through to the center.')
    if k == 'fish':
        return (f'{n}を焼きつけ、中心まで火が通ったら',
                f'Sear the {ne} until it is cooked through to the center.')
    if k == 'canned':
        return (f'{n}を加えて炒め、温まったら', f'Add the {ne} and stir-fry until heated through.')
    if p['name'] == '厚揚げ':
        return ('厚揚げを焼き色がつくまで焼き、', 'Brown the thick fried tofu.')
    return ('豆腐を崩しながら焼き色がつくまで炒め、', 'Stir-fry the tofu, crumbling it, until browned.')


def cooked_phrase(p):
    """For steaming and simmering: 'until ...' in Japanese and English."""
    if p['raw']:
        return ('中心まで火が通る', 'cooked through to the center')
    return ('温まる', 'heated through')


# ---------------------------------------------------------------- vegetables
def _v(name, title, en, qty, prep, prep_en, state, unit='g', cut_en=None):
    """state: 'wilt' (stir-fry until wilted), 'tender' (needs a lid and a little water), 'crisp'."""
    return dict(name=name, title=title, en=en, qty=qty, unit=unit, prep=prep, prep_en=prep_en, state=state)


VEG = {
    'cab': _v('キャベツ', 'キャベツ', 'cabbage', 100, 'キャベツをざく切りにする。', 'Chop the cabbage.', 'wilt'),
    'pep': _v('ピーマン', 'ピーマン', 'green pepper', 50, 'ピーマンの種を取り、細切りにする。', 'Remove the seeds from the green pepper and cut it into strips.', 'wilt'),
    'pap': _v('パプリカ', 'パプリカ', 'bell pepper', 60, 'パプリカの種を取り、細切りにする。', 'Remove the seeds from the bell pepper and cut it into strips.', 'wilt'),
    'oni': _v('玉ねぎ', '玉ねぎ', 'onion', 50, '玉ねぎを薄切りにする。', 'Slice the onion thinly.', 'wilt'),
    'shi': _v('しめじ', 'しめじ', 'shimeji mushrooms', 50, 'しめじの石づきを取り、ほぐす。', 'Trim the shimeji and separate them.', 'wilt'),
    'eno': _v('えのき', 'えのき', 'enoki mushrooms', 50, 'えのきの石づきを取り、半分に切る。', 'Trim the enoki and cut them in half.', 'wilt'),
    'mai': _v('まいたけ', 'まいたけ', 'maitake mushrooms', 50, 'まいたけを小房に分ける。', 'Break the maitake into small pieces.', 'wilt'),
    'shii': _v('しいたけ', 'しいたけ', 'shiitake mushrooms', 40, 'しいたけを薄切りにする。', 'Slice the shiitake.', 'wilt'),
    'eri': _v('エリンギ', 'エリンギ', 'king oyster mushrooms', 50, 'エリンギを短冊切りにする。', 'Cut the king oyster mushrooms into strips.', 'wilt'),
    'mush': _v('マッシュルーム', 'マッシュルーム', 'button mushrooms', 40, 'マッシュルームを薄切りにする。', 'Slice the button mushrooms.', 'wilt'),
    'bro': _v('ブロッコリー', 'ブロッコリー', 'broccoli', 60, 'ブロッコリーを小房に分ける。', 'Break the broccoli into small florets.', 'tender'),
    'cau': _v('カリフラワー', 'カリフラワー', 'cauliflower', 60, 'カリフラワーを小房に分ける。', 'Break the cauliflower into small florets.', 'tender'),
    'moy': _v('もやし', 'もやし', 'bean sprouts', 100, 'もやしを洗い、水気を切る。', 'Wash and drain the bean sprouts.', 'crisp'),
    'nir': _v('ニラ', 'ニラ', 'garlic chives', 40, 'ニラを3cmに切る。', 'Cut the garlic chives into 3 cm lengths.', 'wilt'),
    'nas': _v('なす', 'なす', 'eggplant', 80, 'なすを乱切りにして水にさらし、水気を切る。', 'Cut the eggplant into chunks, soak in water and drain.', 'tender'),
    'car': _v('にんじん', 'にんじん', 'carrot', 40, 'にんじんを細切りにする。', 'Cut the carrot into thin strips.', 'tender'),
    'hak': _v('白菜', '白菜', 'Chinese cabbage', 100, '白菜をざく切りにする。', 'Chop the Chinese cabbage.', 'wilt'),
    'kom': _v('小松菜', '小松菜', 'komatsuna', 60, '小松菜を3cmに切る。', 'Cut the komatsuna into 3 cm lengths.', 'wilt'),
    'spi': _v('ほうれん草', 'ほうれん草', 'spinach', 60, 'ほうれん草を3cmに切る。', 'Cut the spinach into 3 cm lengths.', 'wilt'),
    'zuc': _v('ズッキーニ', 'ズッキーニ', 'zucchini', 70, 'ズッキーニを半月切りにする。', 'Cut the zucchini into half-moons.', 'tender'),
    'asp': _v('アスパラガス', 'アスパラガス', 'asparagus', 50, 'アスパラガスの根元を切り、4cmに切る。', 'Trim the asparagus and cut it into 4 cm lengths.', 'tender'),
    'oku': _v('オクラ', 'オクラ', 'okra', 40, 'オクラのへたを取り、斜めに切る。', 'Trim the okra and cut it diagonally.', 'tender'),
    'ing': _v('さやいんげん', 'いんげん', 'green beans', 50, 'いんげんのへたを取り、半分に切る。', 'Trim the green beans and cut them in half.', 'tender'),
    'cho': _v('チンゲン菜', 'チンゲン菜', 'bok choy', 70, 'チンゲン菜をざく切りにする。', 'Chop the bok choy.', 'wilt'),
    'neg': _v('長ねぎ', '長ねぎ', 'Japanese leek', 40, '長ねぎを斜め切りにする。', 'Slice the leek diagonally.', 'wilt'),
    'tom': _v('トマト', 'トマト', 'tomato', 80, 'トマトをくし形に切る。', 'Cut the tomato into wedges.', 'wilt'),
    'cel': _v('セロリ', 'セロリ', 'celery', 40, 'セロリの筋を取り、斜め薄切りにする。', 'Remove the strings from the celery and slice it thinly on the diagonal.', 'crisp'),
    'gob': _v('ごぼう', 'ごぼう', 'burdock root', 40, 'ごぼうを細切りにして水にさらし、水気を切る。', 'Cut the burdock root into thin strips, soak in water and drain.', 'tender'),
    'ren': _v('れんこん', 'れんこん', 'lotus root', 50, 'れんこんを薄いいちょう切りにして水にさらし、水気を切る。', 'Cut the lotus root into thin quarter rounds, soak in water and drain.', 'tender'),
    'tou': _v('豆苗', '豆苗', 'pea shoots', 50, '豆苗の根元を切り、半分に切る。', 'Cut off the roots of the pea shoots and halve them.', 'wilt'),
    'oni_s': _v('玉ねぎ', '玉ねぎ', 'onion', 50, '玉ねぎをくし形に切る。', 'Cut the onion into wedges.', 'wilt'),
}


def veg_cook(v):
    """Returns (Japanese, English) for adding the vegetable to the pan, with the extra 水 ingredient if a lid is used."""
    n = v['name']
    ne = v['en']
    if v['state'] == 'tender':
        return (f'{n}を加えて炒め、水を大さじ1加えてふたをし、やわらかくなるまで蒸し炒めにする',
                f'Add the {ne}, stir-fry, then add 1 tablespoon of water, cover, and steam-fry until tender.', True)
    if v['state'] == 'crisp':
        return (f'{n}を加え、シャキッとするまで強火でさっと炒める',
                f'Add the {ne} and stir-fry briefly over high heat until crisp-tender.', False)
    return (f'{n}を加え、しんなりするまで炒める', f'Add the {ne} and stir-fry until wilted.', False)


# ---------------------------------------------------------------- seasoning sets for stir-fries and similar
class Flavor:
    def __init__(self, id, tag, tag_en, with_en, ings, step, step_en, cuisine='any', oil='油'):
        self.id, self.tag, self.tag_en, self.with_en = id, tag, tag_en, with_en
        self.ings, self.step, self.step_en, self.cuisine, self.oil = ings, step, step_en, cuisine, oil


FLAVORS = {
    'shoyu': Flavor('shoyu', 'しょうゆ炒め', 'soy-sauce', 'with soy sauce',
                    [('しょうゆ', 1.5, '小さじ'), ('酒', 1, '小さじ'), ('こしょう', 1, '振り')],
                    'しょうゆと酒、こしょうを加えて全体に絡める。', 'Add the soy sauce, sake and pepper and toss to coat.', 'wa'),
    'miso': Flavor('miso', 'みそ炒め', 'miso', 'with miso',
                   [('みそ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('酒', 1, '小さじ')],
                   'みそ、みりん、酒を混ぜて加え、全体に絡める。', 'Mix the miso, mirin and sake, add the mixture and toss to coat.', 'wa'),
    'teri': Flavor('teri', '甘辛炒め', 'sweet-savory', 'in a sweet and savory sauce',
                   [('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('砂糖', 0.5, '小さじ')],
                   'しょうゆ、みりん、砂糖を加え、とろみが出るまで絡める。', 'Add the soy sauce, mirin and sugar and cook until slightly thickened.', 'wa'),
    'ponzu': Flavor('ponzu', 'ポン酢炒め', 'ponzu', 'with ponzu',
                    [('ポン酢', 1, '大さじ'), ('こしょう', 1, '振り')],
                    'ポン酢とこしょうを加えて全体に絡める。', 'Add the ponzu and pepper and toss to coat.', 'wa'),
    'butter': Flavor('butter', 'バターしょうゆ炒め', 'butter and soy-sauce', 'with butter and soy sauce',
                     [('バター', 5, 'g'), ('しょうゆ', 1, '小さじ'), ('こしょう', 1, '振り')],
                     'バター、しょうゆ、こしょうを加えて全体に絡める。', 'Add the butter, soy sauce and pepper and toss to coat.', 'wa'),
    'garlic': Flavor('garlic', 'ガーリック塩炒め', 'garlic and salt', 'with garlic and salt',
                     [('にんにく', 2, 'g'), ('塩', 0.4, 'g'), ('こしょう', 1, '振り')],
                     'すりおろしたにんにく、塩、こしょうを加えて炒め合わせる。', 'Add the grated garlic, salt and pepper and stir-fry together.', 'yo'),
    'ketchup': Flavor('ketchup', 'ケチャップ炒め', 'ketchup', 'with ketchup',
                      [('ケチャップ', 1, '大さじ'), ('ウスターソース', 0.5, '小さじ'), ('こしょう', 1, '振り')],
                      'ケチャップ、ウスターソース、こしょうを加えて炒め合わせる。', 'Add the ketchup, Worcestershire sauce and pepper and stir-fry together.', 'yo'),
    'mayo': Flavor('mayo', 'マヨしょうゆ炒め', 'mayonnaise and soy-sauce', 'with mayonnaise and soy sauce',
                   [('マヨネーズ', 1, '大さじ'), ('しょうゆ', 0.5, '小さじ'), ('こしょう', 1, '振り')],
                   'マヨネーズ、しょうゆ、こしょうを加えて炒め合わせる。', 'Add the mayonnaise, soy sauce and pepper and stir-fry together.', 'yo'),
    'curry': Flavor('curry', 'カレー炒め', 'curry', 'with curry powder',
                    [('カレー粉', 1, '小さじ'), ('しょうゆ', 0.5, '小さじ'), ('塩', 0.3, 'g')],
                    'カレー粉、しょうゆ、塩を加えて炒め合わせる。', 'Add the curry powder, soy sauce and salt and stir-fry together.', 'eth'),
    'oyster': Flavor('oyster', 'オイスターソース炒め', 'oyster-sauce', 'with oyster sauce',
                     [('オイスターソース', 1, '小さじ'), ('しょうゆ', 0.5, '小さじ'), ('酒', 1, '小さじ')],
                     'オイスターソース、しょうゆ、酒を加えて炒め合わせる。', 'Add the oyster sauce, soy sauce and sake and stir-fry together.', 'chu', 'ごま油'),
    'gochu': Flavor('gochu', 'コチュジャン炒め', 'gochujang', 'with gochujang',
                    [('コチュジャン', 1, '小さじ'), ('しょうゆ', 0.5, '小さじ'), ('砂糖', 0.5, '小さじ')],
                    'コチュジャン、しょうゆ、砂糖を加えて炒め合わせる。', 'Add the gochujang, soy sauce and sugar and stir-fry together.', 'kr', 'ごま油'),
    'nampla': Flavor('nampla', 'ナンプラー炒め', 'fish-sauce', 'with fish sauce',
                     [('ナンプラー', 1, '小さじ'), ('砂糖', 0.5, '小さじ'), ('こしょう', 1, '振り')],
                     'ナンプラー、砂糖、こしょうを加えて炒め合わせる。', 'Add the fish sauce, sugar and pepper and stir-fry together.', 'eth'),
    'salt_sesame': Flavor('salt_sesame', '塩ごま炒め', 'salt and sesame', 'with salt and sesame',
                          [('塩', 0.4, 'g'), ('白ごま', 1, '小さじ'), ('こしょう', 1, '振り')],
                          '塩、白ごま、こしょうを加えて炒め合わせる。', 'Add the salt, sesame seeds and pepper and stir-fry together.', 'kr', 'ごま油'),
}
