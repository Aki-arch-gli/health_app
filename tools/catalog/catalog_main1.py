"""Main-dish patterns, part 1: stir-fries, sautés, pan-grilled dishes, microwave steaming, simmered dishes."""
from catalog_core import Dish
from catalog_parts import PROT, VEG, FLAVORS, Flavor, fry_clause, cooked_phrase, veg_cook

PROT['mk'] = dict(PROT['sk'], name='めかじき', title='めかじき', en='swordfish', qty=100, noun='めかじき', noun_en='swordfish',
                  prep='めかじきを一口大に切る。', prep_en='Cut the swordfish into bite-size pieces.')

OIL_EN = {'油': 'oil', 'ごま油': 'sesame oil', 'オリーブ油': 'olive oil'}


def group_of(p):
    k = p['kind']
    if k in ('poultry', 'pork', 'beef', 'ground'):
        return '肉'
    if k in ('fish', 'shellfish', 'canned'):
        return '魚'
    if k == 'egg':
        return '卵'
    return '豆'


def cap(text):
    return text[:1].upper() + text[1:]


def joiner(ja):
    """Joins sentence pieces; a clause that already ends with 、 gets no second one."""
    return ja if ja.endswith('、') else ja + '、'


def tidy(ings):
    """Merges repeated (name, unit) rows by adding the quantities, keeping the first position."""
    merged = {}
    for name, qty, unit in ings:
        key = (name, unit)
        if key in merged:
            merged[key][1] += qty
        else:
            merged[key] = [name, qty, unit]
    return [(n, q, u) for n, q, u in merged.values()]


# ------------------------------------------------------------------ A. stir-fries
STIR = {  # protein: (vegetables, flavors)
    'cb': (['cab', 'pep', 'pap', 'shi', 'bro', 'nas', 'hak', 'zuc'], ['shoyu', 'miso', 'ponzu', 'garlic', 'mayo', 'curry', 'oyster', 'teri', 'ketchup']),
    'cm': (['oni', 'pep', 'eri', 'nas', 'cab', 'asp', 'ing', 'mai'], ['teri', 'garlic', 'shoyu', 'miso', 'gochu', 'butter', 'oyster', 'curry', 'nampla']),
    'cs': (['bro', 'asp', 'shii', 'pap', 'ing', 'zuc', 'cau', 'kom'], ['garlic', 'ponzu', 'shoyu', 'mayo', 'butter', 'salt_sesame', 'curry', 'miso']),
    'pk': (['cab', 'moy', 'nir', 'hak', 'nas', 'shi', 'car', 'cho'], ['shoyu', 'miso', 'oyster', 'gochu', 'teri', 'ponzu', 'curry', 'salt_sesame', 'ketchup']),
    'pl': (['oni', 'pep', 'eno', 'asp', 'kom', 'cho', 'zuc', 'tou'], ['teri', 'garlic', 'miso', 'shoyu', 'butter', 'oyster', 'ponzu', 'nampla']),
    'ph': (['pap', 'shi', 'ing', 'asp', 'cab', 'nas', 'eri', 'oni'], ['garlic', 'butter', 'shoyu', 'miso', 'ketchup', 'mayo', 'curry', 'teri']),
    'bf': (['oni', 'pep', 'pap', 'eno', 'neg', 'cho', 'asp', 'nir'], ['oyster', 'teri', 'garlic', 'shoyu', 'gochu', 'butter', 'miso', 'nampla']),
    'mg': (['nas', 'pep', 'cab', 'hak', 'nir', 'tom', 'zuc', 'mai'], ['miso', 'oyster', 'gochu', 'shoyu', 'ketchup', 'curry', 'nampla', 'teri']),
    'tg': (['pep', 'oni', 'eri', 'nas', 'ing', 'car', 'cau', 'shii'], ['shoyu', 'curry', 'teri', 'garlic', 'miso', 'nampla', 'ketchup', 'butter']),
    'ag': (['oni', 'pep', 'cab', 'nas', 'zuc', 'mush', 'hak', 'car'], ['ketchup', 'curry', 'garlic', 'miso', 'oyster', 'shoyu', 'mayo', 'gochu']),
    'sh': (['bro', 'asp', 'pap', 'zuc', 'cho', 'ing', 'nir', 'cau'], ['garlic', 'shoyu', 'oyster', 'butter', 'nampla', 'curry', 'mayo', 'salt_sesame']),
    'sq': (['pap', 'pep', 'neg', 'cho', 'asp', 'ing', 'tom', 'nir'], ['garlic', 'shoyu', 'oyster', 'nampla', 'butter', 'curry', 'salt_sesame', 'gochu']),
    'tn': (['cab', 'moy', 'nir', 'oni', 'pep', 'hak', 'spi', 'cho'], ['shoyu', 'mayo', 'curry', 'miso', 'ponzu', 'ketchup', 'butter', 'garlic']),
    'sa': (['neg', 'moy', 'cab', 'nir', 'pep', 'hak'], ['miso', 'shoyu', 'curry', 'ponzu', 'garlic', 'teri']),
    'at': (['cab', 'moy', 'pep', 'nir', 'nas', 'cho', 'hak', 'ing'], ['miso', 'shoyu', 'oyster', 'gochu', 'teri', 'ponzu', 'curry', 'salt_sesame']),
    'tf': (['nir', 'moy', 'cho', 'shi', 'pep', 'hak', 'cab', 'kom'], ['miso', 'oyster', 'shoyu', 'gochu', 'teri', 'ponzu', 'curry', 'salt_sesame']),
    'sk': (['cab', 'shi', 'pap'], ['miso', 'butter', 'garlic']),
}


def stir_fry(pid, vid, fid):
    p, v, f = PROT[pid], VEG[vid], FLAVORS[fid]
    ja_fry, en_fry = fry_clause(p)
    ja_v, en_v, water = veg_cook(v)
    ings = [(p['name'], p['qty'], p['unit']), (v['name'], v['qty'], 'g'), (f.oil, 1, '小さじ')]
    if water:
        ings.append(('水', 1, '大さじ'))
    ings += f.ings
    method = (p['prep'] + v['prep'] + f'{f.oil}を熱したフライパンで' + joiner(ja_fry) + ja_v + '。' + f.step)
    method_en = (f"{p['prep_en']} {v['prep_en']} Heat the {OIL_EN[f.oil]} in a frying pan. {en_fry} {en_v} {f.step_en}").replace('  ', ' ')
    minutes = 8 + (2 if v['state'] == 'tender' else 0) + (2 if p['raw'] else 0)
    d = Dish('main', f'stirfry-{pid}-{vid}-{fid}', f"{p['title']}と{v['title']}の{f.tag}", minutes, group_of(p),
             tidy(ings), method, f"Stir-fried {p['en']} and {v['en']} {f.with_en}", method_en, f.cuisine)
    d.flags |= {'lunch'}
    return d


def stir_fries():
    out = []
    for pi, (pid, (vegs, flavors)) in enumerate(STIR.items()):
        for i, vid in enumerate(vegs):
            out.append(stir_fry(pid, vid, flavors[(i * 3 + pi) % len(flavors)]))
        # a few vegetables get a second seasoning so that the same pair can be eaten two ways
        for i in (1, 4):
            if i < len(vegs):
                fid = flavors[(i * 3 + pi + 2) % len(flavors)]
                if fid != flavors[(i * 3 + pi) % len(flavors)]:
                    out.append(stir_fry(pid, vegs[i], fid))
    return out


# ------------------------------------------------------------------ B. sautés with a sauce
class Sauce:
    def __init__(self, id, tag, tag_en, with_en, ings, pre, pre_en, post, post_en, cuisine='any', oil='油'):
        self.id, self.tag, self.tag_en, self.with_en = id, tag, tag_en, with_en
        self.ings, self.pre, self.pre_en, self.post, self.post_en = ings, pre, pre_en, post, post_en
        self.cuisine, self.oil = cuisine, oil


SAUTE_SAUCES = {
    'lemonbutter': Sauce('lemonbutter', 'レモンバターソテー', 'lemon butter', 'with lemon butter',
                         [('バター', 5, 'g'), ('レモン', 15, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
                         '塩とこしょうを振る。', 'Sprinkle with salt and pepper.',
                         'バターを加えて溶かし、レモン汁を回しかける。', 'Add the butter to melt and drizzle with lemon juice.', 'yo'),
    'oroshi': Sauce('oroshi', 'おろしポン酢ソテー', 'grated daikon and ponzu', 'with grated daikon and ponzu',
                    [('大根', 60, 'g'), ('ポン酢', 1, '大さじ'), ('塩', 0.3, 'g')],
                    '塩を振る。', 'Sprinkle with salt.',
                    'すりおろした大根にポン酢を混ぜ、のせる。', 'Mix grated daikon with the ponzu and spoon it on top.', 'wa'),
    'tomato': Sauce('tomato', 'トマトソースソテー', 'tomato sauce', 'in tomato sauce',
                    [('ホールトマト缶', 80, 'g'), ('にんにく', 2, 'g'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
                    '塩とこしょうを振る。', 'Sprinkle with salt and pepper.',
                    '同じフライパンで、みじん切りのにんにくとホールトマトを煮詰めてソースにし、かける。',
                    'In the same pan, simmer minced garlic and the whole tomatoes into a sauce and pour it over.', 'yo', 'オリーブ油'),
    'mustard': Sauce('mustard', 'マスタード添えソテー', 'whole-grain mustard', 'with whole-grain mustard',
                     [('粒マスタード', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
                     '塩とこしょうを振る。', 'Sprinkle with salt and pepper.',
                     '粒マスタードを添える。', 'Serve with the mustard.', 'yo'),
    'garlicsoy': Sauce('garlicsoy', 'ガーリックしょうゆソテー', 'garlic soy sauce', 'with garlic soy sauce',
                       [('にんにく', 2, 'g'), ('しょうゆ', 1.5, '小さじ'), ('みりん', 1, '小さじ')],
                       '', '',
                       'すりおろしたにんにく、しょうゆ、みりんを加えて絡める。', 'Add the grated garlic, soy sauce and mirin and coat.', 'wa'),
    'mushroom': Sauce('mushroom', 'きのこバターソテー', 'mushroom butter sauce', 'with mushroom butter sauce',
                      [('しめじ', 40, 'g'), ('バター', 5, 'g'), ('しょうゆ', 1, '小さじ')],
                      '', '',
                      '同じフライパンで、ほぐしたしめじ、バター、しょうゆを炒めてソースにし、かける。',
                      'In the same pan, stir-fry separated shimeji with the butter and soy sauce into a sauce and pour it over.', 'yo'),
    'misodare': Sauce('misodare', 'みそだれソテー', 'miso sauce', 'with miso sauce',
                      [('みそ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('砂糖', 0.5, '小さじ')],
                      '', '',
                      'みそ、みりん、砂糖を混ぜて加え、絡める。', 'Mix the miso, mirin and sugar, add the mixture and coat.', 'wa'),
    'herb': Sauce('herb', 'ハーブソテー', 'herbs', 'with herbs',
                  [('ドライハーブ', 0.5, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
                  '塩、こしょう、ドライハーブを振る。', 'Sprinkle with salt, pepper and dried herbs.',
                  '', '', 'yo', 'オリーブ油'),
    'cheese': Sauce('cheese', '粉チーズソテー', 'Parmesan', 'with Parmesan',
                    [('粉チーズ', 1, '小さじ'), ('塩', 0.3, 'g'), ('こしょう', 1, '振り')],
                    '塩とこしょうを振る。', 'Sprinkle with salt and pepper.',
                    '粉チーズを振る。', 'Sprinkle with the Parmesan.', 'yo', 'オリーブ油'),
}

SAUTE = {
    'cb': ['lemonbutter', 'oroshi', 'tomato', 'mustard', 'mushroom', 'herb', 'cheese'],
    'cm': ['garlicsoy', 'lemonbutter', 'tomato', 'mustard', 'misodare', 'herb', 'cheese'],
    'pl': ['oroshi', 'mustard', 'tomato', 'garlicsoy', 'misodare', 'mushroom'],
    'ph': ['lemonbutter', 'mustard', 'tomato', 'herb', 'mushroom', 'cheese'],
    'bf': ['oroshi', 'garlicsoy', 'mushroom', 'mustard', 'herb'],
    'sk': ['lemonbutter', 'mushroom', 'misodare', 'cheese', 'tomato', 'mustard'],
    'cod': ['lemonbutter', 'tomato', 'mushroom', 'herb', 'cheese'],
    'bu': ['oroshi', 'garlicsoy', 'misodare', 'lemonbutter'],
    'mk': ['tomato', 'lemonbutter', 'mustard', 'herb', 'garlicsoy', 'cheese'],
    'sh': ['garlicsoy', 'lemonbutter', 'tomato', 'herb'],
    'tf': ['garlicsoy', 'oroshi', 'mushroom', 'misodare', 'cheese', 'tomato'],
    'at': ['garlicsoy', 'oroshi', 'misodare', 'cheese'],
}


def sear_clause(p):
    k = p['kind']
    if k in ('tofu', 'canned'):
        return ('両面に焼き色がつくまで焼く。', 'Brown both sides.')
    if k == 'fish':
        return ('皮目や身の厚い面を下にして焼き、裏返してふたをし、中心まで火が通るまで焼く。',
                'Cook it with the skin or thicker side down, turn it over, cover, and cook until it is cooked through to the center.')
    if k == 'shellfish':
        return ('両面を焼き、色が変わり中心まで火が通るまで焼く。', 'Cook both sides until it changes color and is cooked through to the center.')
    return ('両面をこんがり焼き、ふたをして弱火で中心まで火が通るまで蒸し焼きにする。',
            'Brown both sides, then cover and steam-fry over low heat until cooked through to the center.')


def saute(pid, sid):
    p, s = PROT[pid], SAUTE_SAUCES[sid]
    ja_sear, en_sear = sear_clause(p)
    ings = [(p['name'], p['qty'], p['unit']), (s.oil, 1, '小さじ')] + s.ings
    method = p['prep'] + s.pre + f'{s.oil}を熱したフライパンで' + ja_sear + s.post
    method_en = f"{p['prep_en']} {s.pre_en} Heat the {OIL_EN[s.oil]} in a frying pan and put in the {p['noun_en']}. {en_sear} {s.post_en}".replace('  ', ' ')
    d = Dish('main', f'saute-{pid}-{sid}', f"{p['title']}の{s.tag}", 14, group_of(p), tidy(ings), method.strip(),
             f"{cap(p['en'])} sautéed {s.with_en}", method_en.strip(), s.cuisine)
    d.flags |= {'lunch'} if pid not in ('bf',) else set()
    return d


def sautes():
    return [saute(pid, sid) for pid, sids in SAUTE.items() for sid in sids]


# ------------------------------------------------------------------ C. pan-grilled with a quick sauce
GRILL_STYLES = {
    'teri': ('照り焼き', 'teriyaki', 'wa', [('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('酒', 1, '小さじ'), ('砂糖', 0.5, '小さじ')],
             'しょうゆ、みりん、酒、砂糖を加え、とろみが出るまで絡める。', 'Add the soy sauce, mirin, sake and sugar and coat until slightly thickened.'),
    'shoga': ('しょうが焼き', 'ginger-soy', 'wa', [('しょうが', 5, 'g'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('酒', 1, '小さじ')],
              'すりおろしたしょうが、しょうゆ、みりん、酒を加えて絡める。', 'Add the grated ginger, soy sauce, mirin and sake and coat.'),
    'miso': ('みそ焼き', 'miso-glazed', 'wa', [('みそ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('酒', 1, '小さじ')],
             'みそ、みりん、酒を混ぜて加え、焦がさないように絡める。', 'Mix the miso, mirin and sake, add the mixture and coat without burning it.'),
    'curry': ('カレー焼き', 'curry-spiced', 'eth', [('カレー粉', 1, '小さじ'), ('しょうゆ', 0.5, '小さじ'), ('塩', 0.3, 'g')],
              'カレー粉、しょうゆ、塩を加えて絡める。', 'Add the curry powder, soy sauce and salt and coat.'),
    'mayo': ('マヨ焼き', 'mayonnaise', 'yo', [('マヨネーズ', 1, '大さじ'), ('こしょう', 1, '振り')],
             'マヨネーズとこしょうを加えて絡める。', 'Add the mayonnaise and pepper and coat.'),
    'goma': ('ごまだれ焼き', 'sesame-soy', 'wa', [('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('白ごま', 1, '小さじ')],
             'しょうゆ、みりん、白ごまを加えて絡める。', 'Add the soy sauce, mirin and sesame seeds and coat.'),
    'ponzu': ('ポン酢焼き', 'ponzu', 'wa', [('ポン酢', 1, '大さじ'), ('こしょう', 1, '振り')],
              'ポン酢とこしょうを加えて絡める。', 'Add the ponzu and pepper and coat.'),
    'shio': ('塩レモン焼き', 'salt-and-lemon', 'yo', [('塩', 0.4, 'g'), ('レモン', 15, 'g'), ('こしょう', 1, '振り')],
             '塩とこしょうを振り、レモン汁を絞る。', 'Sprinkle with salt and pepper and squeeze lemon juice over.'),
}
GRILL = {
    'cb': ['teri', 'shoga', 'miso', 'curry', 'mayo', 'ponzu', 'shio'],
    'cm': ['teri', 'shoga', 'miso', 'curry', 'goma', 'ponzu', 'shio'],
    'cs': ['goma', 'curry', 'mayo', 'ponzu', 'shio'],
    'pk': ['shoga', 'miso', 'teri', 'curry', 'goma'],
    'pl': ['shoga', 'miso', 'teri', 'ponzu', 'goma', 'shio'],
    'ph': ['miso', 'teri', 'curry', 'mayo', 'shio'],
    'sk': ['teri', 'miso', 'mayo', 'shio', 'goma', 'ponzu'],
    'bu': ['teri', 'shoga', 'miso', 'ponzu'],
    'cod': ['miso', 'shio', 'mayo', 'curry', 'ponzu'],
    'mk': ['teri', 'miso', 'curry', 'shio', 'mayo'],
    'sa': ['miso', 'teri', 'curry', 'shoga'],
}


def grill(pid, gid):
    p = PROT[pid]
    tag, tag_en, cuisine, seas, step, step_en = GRILL_STYLES[gid]
    ja_sear, en_sear = sear_clause(p) if p['raw'] else ('両面に焼き色がつくまで焼き、温める。', 'Brown both sides and heat through.')
    if p['kind'] == 'canned':
        ja_sear, en_sear = ('フライパンで両面に焼き色がつくまで焼く。', 'Brown both sides in the pan.')
    ings = [(p['name'], p['qty'], p['unit']), ('油', 1, '小さじ')] + seas
    method = p['prep'] + '油を熱したフライパンで' + ja_sear + step
    method_en = f"{p['prep_en']} Heat the oil in a frying pan and put in the {p['noun_en']}. {en_sear} {step_en}".replace('  ', ' ')
    d = Dish('main', f'grill-{pid}-{gid}', f"{p['title']}の{tag}", 13, group_of(p), tidy(ings), method, f"{cap(tag_en)} {p['en']}", method_en, cuisine)
    d.flags |= {'lunch'}
    return d


def grills():
    return [grill(pid, gid) for pid, gids in GRILL.items() for gid in gids]


# ------------------------------------------------------------------ D. microwave steaming
STEAM_SAUCES = {
    'ponzu': ('ポン酢がけ', 'with ponzu', 'wa', [('ポン酢', 1, '大さじ')], 'ポン酢をかける。', 'Pour the ponzu over.'),
    'goma': ('ごまだれ', 'with sesame sauce', 'wa', [('しょうゆ', 1, '小さじ'), ('酢', 1, '小さじ'), ('白ごま', 1, '小さじ'), ('砂糖', 0.5, '小さじ')],
             'しょうゆ、酢、白ごま、砂糖を混ぜたたれをかける。', 'Pour over a sauce of soy sauce, vinegar, sesame seeds and sugar.'),
    'shioneg': ('ねぎ塩だれ', 'with leek and salt sauce', 'chu', [('ごま油', 1, '小さじ'), ('塩', 0.4, 'g'), ('こしょう', 1, '振り'), ('長ねぎ', 15, 'g')],
                'みじん切りの長ねぎ、ごま油、塩、こしょうを混ぜたたれをかける。', 'Pour over a sauce of minced leek, sesame oil, salt and pepper.'),
    'ume': ('梅だれ', 'with pickled plum sauce', 'wa', [('梅干し', 1, '個'), ('みりん', 1, '小さじ')],
            '種を除いてたたいた梅干しとみりんを混ぜたたれをかける。', 'Pour over a sauce of mashed pickled plum (stone removed) and mirin.'),
    'misosu': ('みそ酢だれ', 'with miso vinegar sauce', 'wa', [('みそ', 1, '小さじ'), ('みりん', 1, '小さじ'), ('酢', 1, '小さじ')],
               'みそ、みりん、酢を混ぜたたれをかける。', 'Pour over a sauce of miso, mirin and vinegar.'),
    'mayomust': ('マヨマスタード', 'with mayonnaise and mustard', 'yo', [('マヨネーズ', 1, '大さじ'), ('粒マスタード', 1, '小さじ')],
                 'マヨネーズと粒マスタードを混ぜてかける。', 'Mix the mayonnaise and mustard and spoon it over.'),
}
STEAM = {  # protein: [(vegetable, sauce)]
    'cb': [('cab', 'ponzu'), ('hak', 'goma'), ('mai', 'ume'), ('bro', 'mayomust'), ('shi', 'shioneg'), ('nas', 'misosu')],
    'cs': [('asp', 'goma'), ('ing', 'ponzu'), ('cab', 'ume'), ('bro', 'mayomust'), ('eno', 'shioneg')],
    'pk': [('hak', 'ponzu'), ('cab', 'goma'), ('nas', 'misosu'), ('moy', 'shioneg'), ('cho', 'ume')],
    'pl': [('hak', 'goma'), ('kom', 'ponzu'), ('cab', 'shioneg'), ('asp', 'mayomust'), ('shii', 'misosu')],
    'sk': [('shi', 'ponzu'), ('cab', 'misosu'), ('bro', 'mayomust'), ('mai', 'goma'), ('hak', 'shioneg')],
    'cod': [('hak', 'ponzu'), ('eno', 'ume'), ('cho', 'shioneg'), ('shi', 'goma'), ('cab', 'mayomust')],
    'bu': [('hak', 'ponzu'), ('neg', 'misosu'), ('kom', 'goma')],
    'sh': [('bro', 'mayomust'), ('cho', 'shioneg'), ('hak', 'ponzu'), ('asp', 'goma'), ('cab', 'ume')],
    'tf': [('hak', 'ponzu'), ('shi', 'goma'), ('kom', 'shioneg'), ('moy', 'misosu')],
    'tn': [('cab', 'ponzu'), ('moy', 'goma'), ('hak', 'mayomust')],
    'sa': [('neg', 'misosu'), ('moy', 'ponzu'), ('hak', 'ume')],
}


def steam(pid, vid, sid):
    p, v = PROT[pid], VEG[vid]
    tag, with_en, cuisine, seas, step, step_en = STEAM_SAUCES[sid]
    done, done_en = cooked_phrase(p)
    ings = [(p['name'], p['qty'], p['unit']), (v['name'], v['qty'], 'g'), ('酒', 1, '小さじ')] + seas
    method = (p['prep'] + v['prep'] + f"耐熱皿に{v['name']}を敷き、{p['noun']}をのせて酒を振る。ふんわりラップをして、{done}まで電子レンジで加熱する。" + step)
    method_en = (f"{p['prep_en']} {v['prep_en']} Spread the {v['en']} on a heatproof plate, put the {p['noun_en']} on top and sprinkle with the sake. "
                 f"Cover loosely with plastic wrap and microwave until {done_en}. {step_en}")
    d = Dish('main', f'steam-{pid}-{vid}-{sid}', f"{p['title']}と{v['title']}のレンジ蒸し {tag}", 10, group_of(p), tidy(ings), method,
             f"Microwave-steamed {p['en']} and {v['en']} {with_en}", method_en, cuisine)
    d.flags |= {'lunch'}
    return d


def steams():
    return [steam(pid, vid, sid) for pid, combos in STEAM.items() for vid, sid in combos]


# ------------------------------------------------------------------ E. simmered dishes
BROTHS = {
    'shoyu': ('しょうゆ煮', 'simmered in soy sauce', 'wa', [('しょうゆ', 1.5, '小さじ'), ('みりん', 1, '小さじ'), ('酒', 1, '小さじ')],
              'しょうゆ、みりん、酒', 'the soy sauce, mirin and sake'),
    'miso': ('みそ煮', 'simmered in miso', 'wa', [('みそ', 1.5, '小さじ'), ('みりん', 1, '小さじ'), ('砂糖', 0.5, '小さじ')],
             'みそ、みりん、砂糖', 'the miso, mirin and sugar'),
    'sappari': ('さっぱり煮', 'simmered with vinegar', 'wa', [('酢', 1.5, '小さじ'), ('しょうゆ', 1.5, '小さじ'), ('砂糖', 1, '小さじ')],
                '酢、しょうゆ、砂糖', 'the vinegar, soy sauce and sugar'),
    'dashi': ('だし煮', 'simmered in dashi', 'wa', [('和風だし', 0.5, '小さじ'), ('しょうゆ', 1, '小さじ'), ('みりん', 1, '小さじ')],
              '和風だし、しょうゆ、みりん', 'the dashi granules, soy sauce and mirin'),
}
SIMMER = {  # protein: [(vegetable, broth)]
    'cm': [('dai', 'shoyu'), ('ren', 'sappari'), ('gob', 'shoyu'), ('kab', 'dashi'), ('sat', 'miso'), ('jag', 'shoyu')],
    'cb': [('dai', 'sappari'), ('kab', 'dashi'), ('hak', 'shoyu'), ('ren', 'shoyu')],
    'pk': [('dai', 'miso'), ('gob', 'miso'), ('hak', 'shoyu'), ('jag', 'shoyu'), ('sat', 'miso')],
    'pl': [('kab', 'dashi'), ('dai', 'shoyu'), ('hak', 'miso')],
    'bu': [('dai', 'shoyu'), ('kab', 'miso'), ('gob', 'shoyu')],
    'sa': [('dai', 'miso'), ('gob', 'miso'), ('hak', 'miso'), ('kab', 'dashi')],
    'cod': [('dai', 'dashi'), ('hak', 'shoyu'), ('kab', 'dashi')],
    'sk': [('dai', 'miso'), ('hak', 'dashi'), ('kab', 'shoyu')],
    'tf': [('dai', 'dashi'), ('hak', 'shoyu'), ('gob', 'miso'), ('ren', 'shoyu')],
    'at': [('dai', 'shoyu'), ('kab', 'dashi'), ('sat', 'miso'), ('hak', 'dashi')],
    'tg': [('dai', 'shoyu'), ('ren', 'shoyu'), ('kab', 'dashi')],
}
SIMMER_VEG = {
    'dai': ('大根', '大根', 'daikon', 100, '大根を厚めのいちょう切りにする。', 'Cut the daikon into thick quarter rounds.', 'g'),
    'ren': ('れんこん', 'れんこん', 'lotus root', 60, 'れんこんを乱切りにして水にさらし、水気を切る。', 'Cut the lotus root into chunks, soak in water and drain.', 'g'),
    'gob': ('ごぼう', 'ごぼう', 'burdock root', 50, 'ごぼうを斜め薄切りにして水にさらし、水気を切る。', 'Slice the burdock root thinly on the diagonal, soak in water and drain.', 'g'),
    'kab': ('かぶ', 'かぶ', 'turnip', 100, 'かぶをくし形に切る。', 'Cut the turnip into wedges.', 'g'),
    'sat': ('里いも', '里いも', 'taro', 80, '里いもの皮をむき、一口大に切る。', 'Peel the taro and cut it into bite-size pieces.', 'g'),
    'jag': ('じゃがいも', 'じゃがいも', 'potato', 100, 'じゃがいもを一口大に切って水にさらす。', 'Cut the potato into bite-size pieces and soak in water.', 'g'),
    'hak': ('白菜', '白菜', 'Chinese cabbage', 120, '白菜をざく切りにする。', 'Chop the Chinese cabbage.', 'g'),
}


def simmer(pid, vid, bid):
    p = PROT[pid]
    vname, vtitle, ven, vqty, vprep, vprep_en, _ = SIMMER_VEG[vid]
    tag, with_en, cuisine, seas, names, names_en = BROTHS[bid]
    done, done_en = cooked_phrase(p)
    ings = [(p['name'], p['qty'], p['unit']), (vname, vqty, 'g')] + seas + [('水', 150, 'mL')]
    method = (p['prep'] + vprep + f'鍋に水と{names}を入れて煮立て、{vname}を加えてふたをし、やわらかくなるまで煮る。'
              f"{p['noun']}を加え、{done}まで煮る。")
    method_en = (f"{p['prep_en']} {vprep_en} Bring the water and {names_en} to a boil, add the {ven}, cover, and simmer until tender. "
                 f"Add the {p['noun_en']} and simmer until {done_en}.")
    d = Dish('main', f'simmer-{pid}-{vid}-{bid}', f"{p['title']}と{vtitle}の{tag}", 20, group_of(p), tidy(ings), method,
             f"{cap(p['en'])} and {ven} {with_en}", method_en, cuisine)
    return d


def simmers():
    return [simmer(pid, vid, bid) for pid, combos in SIMMER.items() for vid, bid in combos]
