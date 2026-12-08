"""Shared data model and ingredient master for the generated part of the dish catalog.

A dish is written as a Dish; the build script turns the whole list into recipes.js entries, unit prices,
English texts and the control sets the planner reads (lunch / breakfast / soup / complete / cuisine ...).
"""
from dataclasses import dataclass, field


@dataclass
class Dish:
    role: str            # 'staple' | 'main' | 'side'
    id: str
    title: str
    minutes: int
    group: str           # 主食 / 肉 / 魚 / 卵 / 豆 / 副菜
    ings: list           # [(name, qty, unit)]
    method: str
    title_en: str
    method_en: str
    cuisine: str = 'any'  # wa | yo | chu | kr | eth | any
    flags: set = field(default_factory=set)
    # flags: lunch, breakfast, breakfast_only, soup, complete, noheat, daytime


# name: (English name, {unit: price in yen}, kind)
# kind: staple | protein | soy | veg (counts as a side-dish vegetable) | food (other fresh/other food) | dairy | seasoning
NEW_INGREDIENTS = {
    # staples
    '乾燥パスタ': ('Dried pasta', {'g': 0.5}, 'staple'),
    '全粒粉パスタ': ('Whole-wheat dried pasta', {'g': 0.9}, 'staple'),
    '中華麺': ('Steamed Chinese noodles', {'g': 0.45}, 'staple'),
    'ビーフン': ('Rice vermicelli', {'g': 1.0}, 'staple'),
    '春雨': ('Glass noodles', {'g': 1.5}, 'staple'),
    'ロールパン': ('Dinner rolls', {'個': 25}, 'staple'),
    'ベーグル': ('Bagel', {'個': 90}, 'staple'),
    'イングリッシュマフィン': ('English muffin', {'個': 55}, 'staple'),
    'トルティーヤ': ('Tortilla', {'枚': 30}, 'staple'),
    'ライ麦パン': ('Rye bread', {'枚': 50}, 'staple'),
    'フランスパン': ('French bread', {'枚': 30}, 'staple'),
    '餃子の皮': ('Dumpling wrappers', {'枚': 7}, 'staple'),
    # protein
    '合いびき肉': ('Mixed ground beef and pork', {'g': 1.2}, 'protein'),
    'ベーコン': ('Bacon', {'g': 3.0}, 'protein'),
    'ハム': ('Ham', {'g': 3.5}, 'protein'),
    'しらす': ('Dried baby sardines', {'g': 5.0}, 'protein'),
    'かに風味かまぼこ': ('Imitation crab sticks', {'g': 2.5}, 'protein'),
    'キムチ': ('Kimchi', {'g': 1.8}, 'food'),
    # soy
    '絹ごし豆腐': ('Silken tofu', {'g': 0.33}, 'soy'),
    '豆乳': ('Soy milk', {'mL': 0.2}, 'soy'),
    'ミックスビーンズ': ('Mixed beans', {'g': 1.2}, 'soy'),
    '高野豆腐': ('Freeze-dried tofu', {'枚': 22}, 'soy'),
    # vegetables
    'ズッキーニ': ('Zucchini', {'g': 1.0}, 'veg'),
    'セロリ': ('Celery', {'g': 0.6}, 'veg'),
    '小ねぎ': ('Small green onion', {'g': 1.5}, 'veg'),
    'オクラ': ('Okra', {'g': 2.0}, 'veg'),
    'アスパラガス': ('Asparagus', {'g': 2.5}, 'veg'),
    'カリフラワー': ('Cauliflower', {'g': 0.9}, 'veg'),
    'さやいんげん': ('Green beans', {'g': 1.8}, 'veg'),
    '水菜': ('Mizuna', {'g': 1.2}, 'veg'),
    'ほうれん草': ('Spinach', {'g': 1.0}, 'veg'),
    'チンゲン菜': ('Bok choy', {'g': 0.7}, 'veg'),
    'かぶ': ('Turnip', {'g': 0.5}, 'veg'),
    '里いも': ('Taro', {'g': 0.8}, 'veg'),
    'エリンギ': ('King oyster mushrooms', {'g': 1.0}, 'veg'),
    'マッシュルーム': ('Button mushrooms', {'g': 1.8}, 'veg'),
    'なめこ': ('Nameko mushrooms', {'g': 1.0}, 'veg'),
    '切り干し大根': ('Dried daikon strips', {'g': 8.0}, 'veg'),
    'ひじき': ('Dried hijiki seaweed', {'g': 4.0}, 'veg'),
    'とうもろこし缶': ('Canned corn', {'g': 0.9}, 'veg'),
    'グリーンピース': ('Frozen green peas', {'g': 1.2}, 'veg'),
    'ゴーヤ': ('Bitter melon', {'g': 1.0}, 'veg'),
    '豆苗': ('Pea shoots', {'g': 1.0}, 'veg'),
    'りんご': ('Apple', {'g': 0.6}, 'food'),
    # dairy
    'ピザ用チーズ': ('Shredded pizza cheese', {'g': 2.8}, 'dairy'),
    'バター': ('Butter', {'g': 3.2}, 'dairy'),
    # seasonings and other pantry goods
    '粉チーズ': ('Grated Parmesan', {'小さじ': 12}, 'seasoning'),
    'ケチャップ': ('Ketchup', {'大さじ': 9}, 'seasoning'),
    'ウスターソース': ('Worcestershire sauce', {'小さじ': 3}, 'seasoning'),
    'マヨネーズ': ('Mayonnaise', {'大さじ': 11}, 'seasoning'),
    'オイスターソース': ('Oyster sauce', {'小さじ': 6}, 'seasoning'),
    '豆板醤': ('Doubanjiang chili bean paste', {'小さじ': 6}, 'seasoning'),
    'コチュジャン': ('Gochujang', {'小さじ': 8}, 'seasoning'),
    'ナンプラー': ('Fish sauce', {'小さじ': 5}, 'seasoning'),
    'コンソメ': ('Bouillon granules', {'小さじ': 15}, 'seasoning'),
    '鶏がらスープの素': ('Chicken stock granules', {'小さじ': 12}, 'seasoning'),
    '和風だし': ('Dashi granules', {'小さじ': 12}, 'seasoning'),
    'ポン酢': ('Ponzu', {'小さじ': 4, '大さじ': 12}, 'seasoning'),
    'めんつゆ': ('Noodle soup base', {'大さじ': 10}, 'seasoning'),
    '粒マスタード': ('Whole-grain mustard', {'小さじ': 6}, 'seasoning'),
    'パン粉': ('Bread crumbs', {'大さじ': 3}, 'seasoning'),
    '梅干し': ('Pickled plum', {'個': 25}, 'seasoning'),
}

# Extra units for ingredients that already have a price in another unit.
EXTRA_UNITS = {'小麦粉': {'小さじ': 1.1}, '片栗粉': {'大さじ': 6}}

# Seasonings that must be listed whenever a method names them (and the other way round); the planner test uses the same list.
SEASONINGS = ['しょうゆ', 'みそ', 'ごま油', '酢', '塩', 'こしょう', '砂糖', 'みりん', '白ごま', 'カレー粉', '酒', 'オリーブ油',
              'ドライハーブ', '片栗粉', '小麦粉', '粉チーズ', 'ケチャップ', 'ウスターソース', 'マヨネーズ', 'オイスターソース',
              '豆板醤', 'コチュジャン', 'ナンプラー', 'コンソメ', '鶏がらスープの素', '和風だし', 'ポン酢', 'めんつゆ',
              '粒マスタード', 'パン粉', 'バター']

COOKED_THROUGH = '中心|火が通|火を通'


def amount(qty):
    """Quantities are written without a trailing .0."""
    return int(qty) if float(qty).is_integer() else qty
