# 水・天然資源ページの更新メモ

このリポジトリは公開されています。未公開の契約、株主、財務、取引先の情報は書かないでください。

## 更新のしかた
1. 文章と数値は `_water/content.py` を編集します。`water/en/` と `water/ja/` のHTMLは直接編集しません。
2. `python3 _water/build.py` を実行すると、日英14ページと入口ページが作り直されます。
3. 見出しを変えたときは `python3 _water/og.py` で共有用画像も作り直します（Google Chromeが必要）。
4. `python3 -m http.server 8793` で http://127.0.0.1:8793/water/ja/index.html を確認します。
5. 日本語と英語の数値、年、単位、出典がそろっているか確認します。

図を直すときは `_water/art.py`（地層の図は `strata.py`）を編集して実行します。図の中に文字は入れず、説明はHTMLに書きます。

配色と余白は `water/style.css`、お問い合わせの件名は `contact.js` の `SUBJECTS` です。

## 数値の出典（2027年1月1日確認）
| 内容 | 出典 | 次に更新を確認する時期 |
|---|---|---|
| 日本の飲料市場、無糖比率、ミネラルウォーターの金額 | 伊藤園 決算説明会資料（2026年12月）4ページ。暦年、金額ベース。2026年は見通し | 半年ごとの決算説明会 |
| 日本の供給量、輸入比率、1人当たり消費量 | 日本ミネラルウォーター協会。海外の1人当たりはユーロモニターの数値 | 4〜5月 |
| 世界のボトル入り飲料水 | 国連大学（UNU-INWEH）2023年報告。2021年、暫定的な推計 | 新しい報告が出たとき |
| 米国 2024年 | IBWA / BMC | 5〜7月 |
| 米国 2016年 | IBWA / BMC「Bottled Water Reporter」2017年7・8月号 | 変更なし |
| 米国 2025年（小売金額、1人当たり、清涼飲料に占める割合） | 業界紙 Vending Market Watch が2026年6月に伝えたIBWA発表。元の発表は未入手 | 元の発表を入手したら差し替え |
| 米国 2025年（容器別の割合、飲料全体の29％） | IBWA「2025 Progress Report」。暫定値 | 確定値が出たら差し替え |
| 安全な水、水ストレス | WHO・UNICEF（2025年8月）、国連SDGs報告2026 | 7〜8月 |
| 水指数と先物 | Nasdaq、CME Group、国連人権高等弁務官事務所 | 指数値は日付つき。古くなったら更新 |
| 水と資金（`funding.html`、2027年1月2日確認） | 世界銀行、AP通信、Amazon.com、Water.org年次報告書、WaterEquity、米州開発銀行、サンパウロ州政府、B3 | Water.orgは年1回。融資案件は事業ページの状況 |
| アマゾンの雨の循環28％、面積0.5％と種の10％、森林と流域の面積、酸素（`amazon.html`、2027年1月2日確認） | アマゾン科学パネル 2021年報告書 第1部。7章（28％は複数研究の中央値、24〜35％）、2章、4章、5章、6章 | 新しい評価報告書が出たとき |
| 淡水魚2,716種、固有63％、河川流量17〜20％ | アマゾン科学パネル 2026年12月の声明。2021年報告書の2,406種、16〜22％より新しい | 同上 |
| 人口約4,700万人、先住民約220万人、400超の集団、300超の言語、森林の17％ | アマゾン科学パネル 要約版の発表資料（2021年9月）。人口の集計年は資料に記載なし | 同上 |
| 酸素：陸の光合成の約16％、酸素生産の約半分は海、大気の蓄積は数億年 | アマゾン科学パネル 2021年報告書 6章、NOAA。「80％」「20％を供給」は根拠がないため事実として書かない | 新しい評価報告書が出たとき |
| 森林減少 5,731km²（2025年確定）、3,335km²（2026年速報） | INPE PRODES。対象は法定アマゾン（ブラジル9州）、8月〜翌7月 | 2026年の確定値が出たら差し替え |
| ANSWの事業 | ANSW公式サイト、英国ショップ、Companies House、Leyton Orient公式発表 | 公表内容が変わったとき |

URLは `content.py` の冒頭にまとめています。CME、国連人権高等弁務官事務所、米州開発銀行のページは、自動確認では403になりますがブラウザーでは開けます。

## 守ること
- 見通しを実績として書かない。金額と数量、ボトル入り飲料水全体とミネラルウォーターを混ぜない。
- 日本語では「ボトル水」を使わない。統計の対象に合わせて「ボトル入り飲料水」「ミネラルウォーター」「天然水」を使い分ける。
- 日本語の容量はL、mL。1米ガロン＝3.785411784L。1人当たりは小数第1位、総量は1億L単位に四捨五入し、元のガロンの値を添える。
- 米国の1人当たり124.1L（ユーロモニター）と180.6L（IBWA）は調査範囲が違うため、同じグラフに入れない。
- 土地の所有、水源の権利、採水の許認可、生産設備、生産能力、実際の生産を区別する。
- 水と資金の記事では、目標額、承認額、調達額、実績を分ける。Amazon.comとANSWは別の会社であることを必ず書く。登場する人物や団体がANSWに関わっているように書かない。
- 公開資料で確かめられないANSWの情報は載せない。健康効果、投資の勧誘、「公式日本サイト」「日本総代理店」という表現は使わない。

## 画像
| ファイル | 権利 |
|---|---|
| `strata.svg`、`strata-card.svg`、ボトルの大きさの図 | このサイトのために作図（`strata.py`、`content.py`） |
| `waterfall-gramado-pexels-772481.jpg` | Renan Bomtempo / Pexels（Pexelsライセンス）。ブラジル・グラマードの滝。ANSWの水源ではないことを必ず添える |
| `life-*.svg`、`pipes.svg`、`pool.svg`、`amazon-water*.svg`（番号付きは記事用、`-plain` はANSWページ用）、商品になるまでの5つの図 | このサイトのために作図（`art.py`、`content.py`）。実在の場所、クラブ、ANSWの設備ではない |
| `og-*.jpg` | `og.py` で作成 |

## ANSWの画像（`water/images/answ/`）
鈴木英道が提供し、使用を許可した画像です。提供者のクレジットは表示しません。色や絵柄は加工しません。

| ファイル | 内容 | 使っている場所 |
|---|---|---|
| `bottle-300ml.webp`、`bottle-500ml.webp`、`bottle-1l.webp` | 3サイズのブランド画像 | 概要の冒頭、商品 |
| `bottle-sunset.webp` | 実際の商品写真。水源の説明の隣に置かない | 概要のブランド紹介 |
| `bottles-pitch.webp` | 実際の商品写真。競技場で撮影されているため、クラブ名の隣には置かない。キャプションは付けない | 提携のご相談 |
| `logo-on-dark.webp` | ロゴ。背景は `#004A2F`。公式サイトと誤解されるため、ヘッダーには置かない | ブランド紹介 |

ラベルのマークの内容（森林保護、リサイクル）を、このサイトの主張として書かないでください。

## ANSWの文章のきまり
- 日本は「連携を検討」、米国は「規制対応と準備」までとする。FDAは食品や輸入者を承認する機関ではないため、「FDA承認」「FDA承認中」とは書かない。
- 商品の節のボタンは購入ページ（`AMZBUY`）、販売状況の表はストア（`AMZUK`）につなぐ。
- Amazon.co.ukのストアは2027年1月2日に鈴木英道が表示を確認。在庫、価格、販売者、配送先は書かない。リンク切れの自動確認はできないため、ときどきブラウザーで開く。
- アマゾンの記事は地域全般の話として書き、ANSWの水源と結びつけない。アマゾンの図や地図にANSWの水源を描かない。
- 「世界の酸素の20％」は誤りとして紹介する場合だけ使う。熱帯雨林、川流域、法定アマゾンの数値を混ぜない。
- 森林保全の寄付は、ANSWが公開している内容だけを書く。金額は公式サイトの「1Lにつき最低0.05ブラジルレアル」を使い、米ドルはブラジル中央銀行のレート（PTAX、売値）で換算する。「0.05米ドル」とは書かない。レートと日付は `content.py` の `DONATION_TERMS`、支払い実績は公開の承認後に `DONATIONS` に入れる。試算と実績を混ぜない。寄付先と植樹本数は、承認を確認するまで載せない。
- 植樹の図は想定による試算。「植えた」「植える予定」とは書かない。1本25レアルの根拠は `content.py` の `TREE` の注記にある。割合や本数の説明文は手書きなので、単価を変えたら文章も直す。
- 寄付を理由に、商品を「環境負荷ゼロ」「カーボンニュートラル」と書かない。
- 水源、帯水層、水質は、ANSW公式サイトと英国のショップに載っている範囲だけを書き、出典番号を付ける。
- 地下水の図はANSWの水源の説明と離して置き、「一般的なイメージ図」と添える。
- 土地、採水の権利、許認可、生産能力、水源の所在地、評価額は、公開の承認と最新の確認が済むまで書かない。社内資料の内容をこのリポジトリに置かない。
- Skyfellowの運営であること、取締役の兼任は、必ず表示する。

## ESG in numbers (answ.html#esg, added 2 January 2027)

- `esg(l)` in `content.py`. Industry benchmarks (1.25 L of water and 18.41 g CO2e per litre) are 2022 North American plant averages from IBWA. Never present them as ANSW's figures. They exclude making the bottle and transport.
- The "Published by ANSW" column records what the public pages showed on 2 January 2027. Update it only when ANSW publishes a figure.
- ANSW's main website says its bottles are "100% fully recyclable"; the UK shop says "100% recycled rPET". These are different claims. Do not state a recycled-content figure until there is supporting evidence.
- No ESG score, certification or "carbon neutral" wording, and never set seedlings against emissions.
- Japanese and US PET recycling rates use different methods; keep the note beside the chart.
