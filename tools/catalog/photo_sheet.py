"""Writes the list of dishes that still need a photo (the ids in tests/awaiting_photos.txt) as a Markdown table."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import collect

root = Path(sys.argv[1])
ids = [line for line in (root / 'tests' / 'awaiting_photos.txt').read_text(encoding='utf-8').split('\n') if line]
by_id = {d.id: d for d in collect.all_dishes()}
ROLE = {'staple': '主食', 'main': '主菜', 'side': '副菜'}
lines = [
    '# 料理の写真リスト（2026年12月8日に足した料理）', '',
    '2026年12月8日に足した料理は、まだ写真がありません。画面には「写真は準備中」と表示されます。',
    'ChatGPT（画像生成）やCodexで作った写真を、次の手順で足してください。', '',
    '## 手順', '',
    '1. 下の表の「英語名」を使い、「共通の指示文」で画像を作ります。数が多いので、20〜30品ずつに分けると進めやすいです。',
    '2. 横3:2（768×512ピクセル）のJPEGで、ファイル名を料理IDにして `assets/dishes/<料理ID>.jpg` に置きます（例：`assets/dishes/pasta-tomato-bacon.jpg`）。',
    '3. 他の料理と同じ画像を使い回さないでください（`tests/test_recipe_images.js` が使い回しを見つけます）。',
    '4. 置いた料理のIDを `tests/awaiting_photos.txt` から消します（残っていても問題はありません）。',
    '5. 画面では「AI生成の盛り付け例」と表示されます。実際の料理とは違うことがあります。', '',
    '## 共通の指示文（コピーして使えます）', '',
    '```text',
    'A realistic photo of a home-cooked meal, plated simply on one dish or bowl, natural window light, shot slightly from above, 3:2 landscape, no text, no people, no hands, no brand logos. The dish: <英語名>. Show the ingredients listed with it.',
    '```', '',
    f'## 料理の一覧（{len(ids)}品）', '',
    '| 料理ID | 区分 | 料理名 | 英語名 | 主な材料（1人分） |', '| --- | --- | --- | --- | --- |',
]
for i in ids:
    d = by_id[i]
    mats = '、'.join(n for n, q, u in d.ings if n not in ('水', '塩', 'こしょう', '油', '酒'))
    lines.append(f'| `{d.id}` | {ROLE[d.role]} | {d.title} | {d.title_en} | {mats} |')
(root / '新しい料理の写真リスト（第2弾）.md').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
print(len(ids))
