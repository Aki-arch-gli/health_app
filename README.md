# 暮らしの食卓

夕食の献立、地域の相談先、従来の健康記録と交流機能をまとめたアプリです。

## 起動方法

Windowsでは「起動.cmd」を開きます。Streamlitなどの依存パッケージが未設定の場合は、初回起動時にインストールします。手動で起動する場合は、このフォルダで次を実行します。

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

「ホーム」「献立」「健康記録」「交流・思い出」「設定」の5つがメインタブです。「ホーム」に生活相談があります。「献立」では、食材から夕食を組み合わせる方法と、従来の朝・昼・夕の献立、週間献立、思い出レシピ投票、冷蔵庫検索、お気に入りが使えます。検索結果には、料理ごとのAI生成の盛り付け例（画像）を表示します。

「献立」→「今日の献立」→「食材から夕食」では、1人1食の予算、安さや野菜の量で候補を選べます。予算の基準を「買い足す食材だけ」にすると、家にある食材を除いて絞り込めます。`data/ingredient_prices.json` の参考単価と、使う食材の分量から費用を計算します。買い足す食材の金額も、使用分の目安です。

同じ画面の利用中は、タブを移っても直前に検索した条件を呼び出せます。「別の献立を探す」は条件を保った候補に入れ替えます。

ログインして保存した夕食は「献立」→「お気に入り」で次回も見返せます。ゲスト中に保存した夕食も、同じ画面でログインした後に「ゲストで保存した夕食を引き継ぐ」を選べます。

「献立」→「外食マップ」では、西東京市と近隣の登録店を距離・予算・料理の種類・野菜料理付きの条件で探せます。結果は近い順または掲載メニューが安い順に並べられます。店とメニュー例は `data/dining_directory.json` に出典と確認日付きで登録しています。現在地を使うにはブラウザーで許可してください。駅名でも検索できます。未登録の地域は外部マップに検索を引き継ぎます。

## ログインと従来のデータ

献立、生活相談、今日のスタンプのお試しは登録なしで使えます。Supabaseを設定していない場合は、アプリが動くPCにアカウントと記録を保存します。既存のSupabase設定を使う場合は、従来のアカウントでログインします。この作業フォルダと元のアプリでは、データの保存先がそれぞれ異なります。

接続には `SUPABASE_URL` と `SUPABASE_KEY` を使います。ログイン保持の設定は `COOKIES_PASSWORD` です。施設職員・家族・管理者の切り替えは、それぞれ `FACILITY_PASSWORD`、`FAMILY_PASSWORD`、`ADMIN_PASSWORD` を使います。設定値は Streamlit の Secrets または環境変数に置きます。

施設職員が担当利用者の記録を扱うには、管理者が確認した組み合わせを Streamlit の Secrets の `[FACILITY_CLIENTS]` に登録します。キーは職員のユーザーID、値は担当利用者のユーザーIDの配列です。担当の登録がない職員は、自分の健康記録を利用できます。

```toml
[FACILITY_CLIENTS]
"staff-example" = ["member-example"]
```

## 毎日の記録と見守り

ホームで気分や食欲、今日の小さな一歩を記録できます。スタンプは日本時間で1日1つです。今日のひとこととスタンプは取り消せます。会員の記録は次にログインしたときも見返せます。健康記録では直近30日から日付を選び、入力した水分・体重・血圧の項目ごとに保存・取り消しできます。

本人が「設定」の「見守りの共有」で招待コードを発行し、相手が自分のアカウントで受け取ったコードを入力します。コードの有効期間は24時間で、使えるのは1回です。相手は「交流・思い出」で共有開始日以降の直近7日分のスタンプを見られます。本人は個々の相手について気分と食欲を共有するか選べます。本人も相手も共有を停止できます。

「設定」で保存したプロフィールは、他の記録と同じアプリの保存先から再ログイン時に読み込みます。写真アルバムは「自分だけ」が初期値です。過去の家族・施設限定投稿は投稿者の画面で確認できます。

## QRコードでの共有

`127.0.0.1` はアプリを起動した機器を指すアドレスです。会場外向けの一時公開では、Streamlitに接続した[Cloudflare Quick Tunnel](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/)のHTTPSアドレスから試用リンクとQRコードを作ります。受け取った人は試用コードの入力なしで開けます。リンクとQRコード自体に入場権限があるため、試用参加者のみに配布します。

Windowsのエクスプローラーで「試用版を開始.cmd」をダブルクリックすると、このPCのブラウザーでアプリが開きます。黒いウィンドウに表示されるHTTPSリンクと「試用版QR.png」は参加者向けです。Cloudflareが前の接続を失っている場合は、新しいリンクとQRコードが発行されます。

公開中はこのPCを起動したままインターネットに接続します。「試用版を停止.cmd」で公開を停止できます。Cloudflareの実行ファイルが見つからない場合は、[cloudflaredをインストール](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/)して再度開きます。

試用モードは `KURASHI_TRIAL_MODE=1`、16文字以上のランダムな `KURASHI_TRIAL_CODE`、別の絶対パスを指定する `KURASHI_DATA_DIR` で起動します。同じ試用データフォルダを使えば、公開をやり直しても会員の試用記録は残ります。参加者にはニックネームと架空の健康データで試してもらいます。

## Streamlit Community Cloudでの公開

[Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud)では、GitHubに置いたソースコードから `app.py` を公開できます。GitHubに登録するのはコード、依存関係、献立データ、画像素材です。個人の記録、投稿写真、試用QR、接続設定はGitHubの管理対象から除外します。

[Community Cloudのローカルファイルは永続化が保証されません](https://docs.streamlit.io/develop/concepts/connections/connecting-to-data)。アカウントや日々の記録を残す試用を移行する場合は、永続データベースへの接続と、ログイン後に記録を復元できることの確認が必要です。

## 生活相談

相談先は区分と地域から探せます。西東京市では、困りごとが複数ある場合に福祉丸ごと相談窓口を表示します。高齢の方やご家族のことも相談する場合は、担当の地域包括支援センターを町名から確認できます。タブを移っても、開いている間は相談条件とメモを見返せます。相談メモを編集・保存し、利用者から窓口へ電話や面談で伝えます。成人向けのローカル試用でAIを使うには、`ENABLE_LOCAL_CONSULT_AI=true` と `GEMINI_API_KEY` を設定します。選択したテーマと項目だけを、同意後にGeminiへ送ります。

### 地域包括支援センターへの案内と連携の準備

ホームの「地域包括支援センターを探す」から、相談したい方の居住地を選びます。西東京市の8センターは、町名ごとの担当、所在地、開設時間、電話、行き方が分かります。遠方の家族が相談するときも、本人が住む地域で探します。「初めての相談・つながらなかったとき」で、電話で伝えることと別の相談先を確認できます。保存するメモには窓口情報と次の連絡日の記入欄が含まれます。

現在の案内は、市の公開情報をもとに利用者自身が窓口に連絡する方式です。連携を試行する際は、市の高齢者支援課地域支援係や担当センターと、次の点を確認します。

1. 受け付けられる相談の範囲、案内してよい電話・来所・訪問の手順、担当外だった場合の窓口をすり合わせます。
2. 本人の同意を得た紹介を扱う場合は、連絡する担当者、共有する最小限の項目、受け取る方法、連絡がつかない場合の対応を双方で決めます。
3. 試行には架空の相談事例を使い、利用者と職員が迷った箇所を確認します。窓口情報の更新担当と確認時期を決め、受付情報が変わったときに更新します。

[西東京市の地域包括支援センター一覧](https://www.city.nishitokyo.lg.jp/kenko_hukusi/koreisyasien/chiikihoukatu.html)

## GitHub Pagesでの公開と更新

[暮らしの食卓の公開サイト](https://aki-arch-gli.github.io/health_app/)では、日本語と英語で、写真付きの献立検索、食材費の目安、外食の探し方（Google マップと公式の一覧へのリンク）、生活相談の窓口案内、ブラウザー内の献立保存を登録なしで使えます。英語版を直接案内する場合は、URLの末尾に `?lang=en` を付けます。5タブと会員機能を含む統合版は `app.py` から起動します。

公開サイトの「献立を探す」では、朝食・昼食・夕食のいずれか、または朝・昼・夕の3食を選べます。「今日」「1週間」を組み合わせて、人数、所要時間、調理方法で絞り込みます。予算は「使う食材すべて」または「買い足す食材だけ」の、1人1食分の使用量で各食に適用します。食材費に使う単価は試算用です。材料ごとの単価と使用量を掛けて合計し、表示と予算絞り込みでは1円単位に切り上げます。買い物リストの費用は、選んだ人数と表示した回数で計算した使用分の合計です。単価が未登録の食材がある献立は、0円とは扱わず候補から外します。

最初の画面の「朝食」「昼食」「夕食」ボタンで、今日の1食をすぐ探せます。条件に合う献立がない食事は、どの食事が見つからないかと、条件を保ったまま変えると増える選択肢（予算を上げる・時間を延ばす・買い足しを減らす・加熱しない献立をやめる・「買い足す食材だけ」で数える）を「ボタン1つで試す」形で示します。苦手な食材の除外は自動では外しません。1週間の表示は日ごとに開閉でき、同じ主菜は候補が足りない場合だけ繰り返します。「今の条件をこの端末に覚える」を選ぶと、次に開いたときに同じ条件で探します（ブラウザー内にのみ保存し、いつでも消せます）。保存した献立には、任意で「作った」の記録とメモを残せます。これらもすべてブラウザー内に保存し、「保存と記録をすべて削除」で消せます。

献立は主食39種・主菜919種・副菜265種（合計1,223品）から組み合わせます（以前は6・21・11種）。2026年12月7日に足した61品（節約向け10品と「ごちそう・充実」51品）に続き、2026年12月8日に1,073品を足しました。和食だけでなく、洋食（ハンバーグ、ソテー、シチュー、ドリアなど）、中華（チャーハン、麻婆風、餃子、焼きそばなど）、韓国・アジア風（ビビンバ、チャプチェ、ガパオなど）、パスタ、カレー、丼、麺、サンドイッチやオートミールまで広げ、チャーハンやハンバーグのように親しまれている料理も、油を控えめにして野菜を多く使うなど、ふだんの家庭で作りやすい形にしました（栄養成分の数値や効果は書いていません）。ご飯・麺・パンを含む「一品で完結する料理」（チャーハン、パスタ、丼、カレー、サンドイッチなど224品）は別の主食をつけず、同じ地域の味付けのサラダやスープなどの副菜だけを合わせます（画面では「主食と主菜」と表示）。「料理のジャンル」（おまかせ・和食・洋食・中華・アジア）を選べます。主食がいつもご飯にならないよう、主食や味付けの地域もばらけさせています。料理が1,000品を超えたため、主菜ごとに組み合わせの候補を限って選びます（`planner.js` の `candidatesFor`。予算に合う組み合わせは取りこぼしません）。新しい料理は `tools/catalog/` の生成プログラムで作り、材料の単価、調味料の書き忘れ、生の肉・魚介の「中まで加熱する」注意、英語の文言、題名の重複をまとめて点検しています（`tests/test_meal_planner.js` でも検査）。組み合わせには決まりがあり、汁物どうしや、ご飯と無糖ヨーグルトの副菜は組みません。パンは和風の主菜と、みそ汁系の汁物はパンと組みません。朝食向け（オートミール・トースト・ヨーグルトボウルなど）、昼食向け（うどん・そば）などの時間帯も区別します。新しい料理の食材の単価は、公的な調査で確認できたもの以外は目安です（`data/ingredient_prices_notes.md`）。第2弾の1,073品にも各料理に合わせた参考画像があります。料理IDの一覧は `新しい料理の写真リスト（第2弾）.md` にあります。献立カードの「主食を替える」「副菜を替える」で、主食と副菜をそれぞれ別々に替えられます（時間・予算・使う食材の条件に合い、組み合わせて不自然でないものから選びます。主食を替えるときは、いまの主食と同じ種類（パンならパン）を避けます。一品完結の料理には主食を替えるボタンは出ません）。押したときは、その献立カードだけを入れ替え、押したボタンが画面の同じ位置に残るので、ページの上へ戻る必要はありません。

画面は、献立カードの「調理時間」「食材費の目安（1人）」「買い足し分（1人）」を大きな数字の行で示し、「同じ条件で別の献立」を目立つボタンにしています。「家にある食材」「使わない食材」の一覧は、主食・肉魚卵・豆腐大豆・野菜・乳製品・調味料のグループに分けています。保存した献立では、料理名とそれぞれの盛り付け例も見返せます。スマホの幅（320px〜）では、ヘッダーを1段にまとめ、タップ範囲を44px以上にしています。英語表示では、1件のときは「1 meal」「1 slice」のように単数形で表示します。買い物リスト（画面と印刷）も食品グループごとに並べ、「家にある食材」「使わない食材」は折りたたんで選んだ件数を見出しに表示します。1週間・3食の献立では、同じ食材（トマトやきゅうりなど）に偏らないように選びます。外食の画面は、場所・気をつけたいこと・料理の種類を選ぶと Google マップの検索を開き、公式の一覧へのリンクも並べます（外食でも食事を整えるコツ付き）。文字を2倍に拡大しても横にはみ出さないようにしています。

外食の画面は、お店の名前・価格・メニューをデータとして持たず、Google マップと公式情報へのリンクで構成しています（2026年12月7日にリンク先が開けることを確認し、画面にも確認日を表示）。内容は次の2つです。チェーン店は、知られていて自分で調べやすいため載せていません。(1) 場所（駅名・町名。空欄なら Google マップが現在地や表示中の地図の付近を使います）、気をつけたいこと（野菜を多く／栄養バランス／塩分控えめ／安く済ませたい）、料理の種類から作る Google マップの検索。(2) 東京都「からだ気くばりメニュー店」の保健所ごとの一覧（多摩小平・多摩府中・多摩立川・南多摩）、TOKYO WALKING MAP「コース周辺情報検索」、スマートミール「外食認証店舗」、農林水産省の食事バランスガイドと食塩の情報、とうきょう健康ステーション。店の一覧を持たない理由は次のとおりです。個人店の価格は公式の情報にほとんどなく、確認できないまま「安い」「健康的」と示せないこと。チェーン店のメニューと価格は頻繁に変わり、画面に載せた価格が古くなりうること。東京都ウォーキングマップの規約が、掲載内容の二次利用に管理者への事前相談を求めていること（2026年12月7日に確認）。Google マップ プラットフォームの規約が、店舗情報の保存や別の用途での利用に制限を置いていること。経緯として、最初はチェーン店20店・5チェーンの価格つき一覧（コミット `cb51678`）、続いて個人店29店（`20028ce`）を登録していましたが、個人店は規約を確認する前だったため取り下げ（`e8dbabb`）、チェーン店の一覧と、チェーン店ごとのリンクも取り下げました。過去の一覧を調べるときは、`e8dbabb` の `dining.js` と `data/dining_directory.json` が手がかりになります。`data/dining_directory.json` は、統合版（`app.py`）が引き続き使います。

「今日は自炊が難しい」から、近くの外食や食費・食事の用意に関する窓口案内を開けます。「外国人・留学生の相談先を探す」では、地域に合わせて西東京市・東京都・全国向けの相談先を案内します。英語表示でも窓口で見せる日本語のメモを作れます。外食の画面は、位置情報を使いません（現在地を使いたいときは、場所を空にして Google マップに任せます）。

初回のみ GitHub のリポジトリで「Settings」→「Pages」→「Build and deployment」の「Source」を「GitHub Actions」にします。「Actions」から「Publish the public website」を実行できます。

相談先の受付時間・対象・言語は、市と東京都の公式ページで確認した内容を `support.js`（公開サイト）と `data/support_directory.json`（`app.py`・`serve.py`）に記載しています。画面にも確認日（2026年12月6日）を表示し、窓口との連携を示すものではないことを明記しています。受付時間や対象は変わることがあるため、公開前や年度の切り替え時に公式ページで見直してください。

ホーム画面に追加して使う場合は、`manifest.webmanifest` と `assets/icon-*.png`、`assets/apple-touch-icon.png` が使われます。公開URLは変わらないため、配布済みのQRコードもそのまま使えます。

公開ページの本文は `index.html`、見た目は `style.css`、献立データは `recipes.js`、英語の文言は `i18n.js`、食材費は `data/ingredient_prices.json`、外食のリンクと検索の言葉は `dining.js` と `index.html` を編集します（`data/dining_directory.json` は統合版 `app.py` 用です）。ブラウザー版の動作は `tests/test_meal_planner.js`（`node --test`）で確認できます。`main` に変更が入るとワークフローが実行され、同じ公開URLに反映されます。「Actions」で実行が緑のチェックになったことを確認し、公開URLを再読み込みしてください。公開処理にはウェブサイト用に指定したファイルを使用します。公開時にワークフローが、読み込むファイル名の末尾にコミットの識別子（`?v=…`）を付けるため、更新直後に古いキャッシュと新しいファイルが混ざることを防ぎます。

古いAndroid端末やアプリ内ブラウザー（2018年ごろのChrome・WebView以降）でも開けるよう、公開ページのスクリプト（`i18n.js`・`recipes.js`・`planner.js`・`support.js`・`app.js`・`dining.js`）では、`?.`・`??`・`replaceChildren`・`Object.hasOwn`・`flat`・`flatMap`・`Object.fromEntries` など新しい書き方や機能を使いません。`tests/test_old_browsers.js` が公開のたびにそれを確かめます。それでもスクリプトが途中で止まったときは、空のページではなく「ブラウザーが古い可能性があります」という案内を日本語と英語で表示します。

ローカルで同じブラウザー版を確認するには、このフォルダで `python serve.py` を起動します。

## 写真素材

公開版の献立カードには、主食・主菜・副菜の各料理に合わせた画像を並べます。保存した献立でも同じ料理の画像を確認できます。組み込みのImageGenで、`recipes.js` の料理名、1人分の材料、作り方をもとに、家庭での盛り付けを写実的に生成しました。画像は横3:2、自然光、器1つで、その料理の材料に沿った例です。全1,223品の画像を `assets/dishes/<料理ID>.jpg` に収録しています。料理を追加するときは、そのIDの写真を追加し、`node --test tests/test_recipe_images.js` で対応を確認します。追加した61品の料理名と料理IDは `新しい料理の写真リスト.md` で確認できます。

トップの写真は組み込みのImageGenで制作し、[assets/dinner-hero.jpg](assets/dinner-hero.jpg) に収録しています。

> Use case: photorealistic-natural. Asset type: wide homepage hero photo for a Japanese community food and wellbeing app. Create a realistic warm overhead-angled editorial photograph of a Japanese everyday home dinner with a handmade ceramic bowl of steamed white rice, glazed grilled salmon with a small wedge of citrus, a small side bowl of bright green vegetables and sesame, and an ochre cup of miso soup. Oatmeal linen on a light honey oak table, subtle tactile detail and natural late afternoon window light, neutral cream, olive greens, soft browns. Relaxed generously spaced arrangement, honestly home-cooked, compelling food texture, main plate centered, composition must crop gracefully to a 3:2 card and to 16:9. Cozy Japanese cookbook photography, no restaurant plating, hands, people, letters, logos or watermark.

ホームの食卓イラストも組み込みのImageGenで制作し、[assets/dinner-illustration.jpg](assets/dinner-illustration.jpg) に収録しています。

> Use case: illustration-story. Asset type: wide header artwork for a Japanese community dinner planner. Draw an original slice-of-life anime-style illustration, an overhead view of an everyday Japanese bento tray with rice, a piece of grilled salmon, a side portion of leafy greens, and a small cup of soup. A little folded cloth and chopsticks on a pale warm cream kitchen table. Clean hand-drawn dark green outlines, flat gouache-like colors with gentle paper texture, a few restrained mustard yellow and persimmon accents. Friendly, legible shapes and a mostly flat two-tone background. Compact composition, meal fully visible, 3:2 landscape crop. Warm grown-up illustration for a local community newsletter. No gradient, 3D render, photographic detail, human figures, letters, logo or watermark.
