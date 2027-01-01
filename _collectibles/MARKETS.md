# 販売先の地域・国ごとの確認

`markets.json` を更新する前に読むメモです。公式情報を2027年1月1日に確認した内容で、法律や税務の助言ではありません。制度は変わるため、販売を始める前に公式ページと専門家に確認してください。このファイルも公開されます。原価、利益、登録番号、個人情報は書かないでください。

## 地域の分け方

| `id` | 範囲 |
|---|---|
| `us` | 米国 |
| `ca` | カナダ |
| `uk` | 英国（EU加盟国ではない）。グレートブリテンと北アイルランドで税と商品安全の規則が違う |
| `eu` | EU加盟27か国。販売できるかは国ごとに判断 |
| `europe_other` | スイス、ノルウェーなど、EUに加盟していない欧州の国。国ごとに制度が違う |

## 国を「発送できる」にする
すべてそろった国だけが、サイトに「発送できる国」と出ます。1つでも空欄なら「配送条件を確認中」のままで、その国には販売できません。

1. `countries` に国コードを足します。例：`"CH": {"name": {"en": "Switzerland", "jp": "スイス"}, "region": "europe_other", "delivery": null, "ordering": null, "sales": null, "tax_note": null}`
2. 次の3つは別々の確認です。それぞれ、確認した日付を入れます。
   - `delivery`：配送できる。使う配送方法で、その国に販売品を送れること、梱包後の重さと大きさ、送料、関税の払い方
   - `ordering`：注文を受けられる。決済リンクの配送先の国、通貨、送料、税の設定
   - `sales`：販売してよい。その国の税、商品安全、消費者向けの条件
3. `tax_note` に、税・関税を、だれが、いつ払うかを日英で書きます。
4. その地域の `confirmed` に、`tax`（税の登録と徴収）、`safety`（商品安全と表示）、`consumer`（返品・価格表示・言語・個人情報）を確認した日付を入れます。

eBayで売る場合も、このサイトに販売中と出すなら同じ確認が必要です。

## 2027年1月1日の状況
どの国も、販売できる状態ではありません。

| 項目 | 米国 | カナダ | 英国 | EU | EU以外の欧州 |
|---|---|---|---|---|---|
| サイトの紹介・問い合わせ | できる | できる | できる | できる | できる |
| 配送方法と送料 | 未確定 | 未確定 | 未確定 | 国ごとに条件が違う。未確定 | 国ごとに未確認 |
| 税・関税の負担と登録 | 未確定 | 未確認 | 未確定 | 未確定 | 国ごとに未確認 |
| 商品安全と表示 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 |
| 返品・価格表示・言語 | 未決定 | 未決定 | 未決定 | 未決定 | 未決定 |
| 決済リンクの設定 | なし | なし | なし | なし | なし |

送料は、梱包後の重さと大きさを測り、発送日の料金で決めます。複数の商品をまとめて送る場合は、重さ、送料、税の計算が変わるため、別に確認します。

## 米国
- 日本郵便で2,500ドル以下の販売品を送るときは、差出人が認定事業者のアプリで申告し、関税などを先に払います。[日本郵便](https://www.post.japanpost.jp/service/send/oversea/information/2026/1225_01.html)
- 確認すること：購入者からの受け取り方、州の売上税、玩具・子ども向け商品の安全規則

## カナダ
- 確認すること：関税とGST/HSTなどの扱い、通関手数料、玩具の安全規則、英語とフランス語の表示

## 英国
- **VAT：** 国外にある135ポンド以下の商品を、グレートブリテンの購入者に直接売る場合は、原則として販売者がVATを登録し、販売時に徴収します。135ポンドは、送料などを除いた1回の発送の合計で見ます。[GOV.UK](https://www.gov.uk/guidance/vat-and-overseas-goods-sold-directly-to-customers-in-the-uk)
- **例外：** マーケットプレイス経由の販売、英国のVAT登録番号を示した事業者への販売、北アイルランド宛ては扱いが違います。
- **関税：** 135ポンド以下の関税の免除は、廃止が予定されています。[政府の回答](https://www.gov.uk/government/consultations/reforming-the-customs-treatment-of-low-value-imports-into-the-united-kingdom/outcome/reforming-the-customs-treatment-of-low-value-imports-into-the-united-kingdom-consultation-response)
- **玩具：** 14歳未満の子どもの遊びに使うことを意図した商品は、玩具の規則の対象です。該当すれば、適合の確認、表示、輸入者の名前と住所などが必要です。[GOV.UK](https://www.gov.uk/government/publications/toys-safety-regulations-2011/toys-safety-regulations-2011-great-britain)
- **キャンセル：** 通信販売では、商品が届いてから14日以内のキャンセルの権利を、販売者が知らせる必要があります。[GOV.UK](https://www.gov.uk/online-and-distance-selling-for-businesses)
- 確認すること：必ずかかる費用を含む価格表示、日本から英国への配送条件

## EU
- **郵便で送れる国が限られます。** 日本郵便では、150ユーロ以下の販売品について、次の条件が出ています。個人が売る場合も同じです。[日本郵便 2026年12月28日](https://www.post.japanpost.jp/service/send/oversea/information/2026/1228_01.html)
  - ドイツ：金額にかかわらず、販売品を送れません。
  - アイルランド、オーストリア、ギリシャ、クロアチア、チェコ、ハンガリー、ブルガリア、ポーランド、ルーマニア：送れません。
  - イタリア、エストニア、オランダ、スウェーデン、スペイン、スロバキア、デンマーク、フランス、ベルギー、マルタ、ルクセンブルク：推奨事業者（Zonos）で申告し、差出人が関税とVATを先に払う方法なら送れます。フランス宛てのEMSは、この方法を使えません。
  - キプロス、ポルトガル、ラトビア：1月7日から、同じ方法で送れるようになります。
  - フィンランド、スロベニア、リトアニア：上の国とは別の条件があります。
  - 内容品の種類を「贈物」などと偽って送ってはいけません。
- **関税など：** 日本郵便の案内では、150ユーロ以下の販売品に、内容品ごとに関税3ユーロと取扱手数料2ユーロがかかります。欧州委員会は、関税を「品目の分類ごと」と説明しており（同じTシャツ5枚で3ユーロ）、数え方は申告方法で変わることがあります。期間と対象も限られるため、どの商品でも同じ額とは書かないでください。[欧州委員会](https://taxation-customs.ec.europa.eu/news/guidance-and-legal-text-temporary-flat-fee-low-value-imports-which-will-apply-until-1-july-2028-2026-06-08_en)
- **VAT：** 税率は国ごとに違います。販売時に集めて納めるIOSSは、EU外の事業者の場合、原則としてEU内の代理人が必要です。[欧州委員会](https://vat-one-stop-shop.ec.europa.eu/one-stop-shop/register-oss_en)
- **EU内の責任者：** 一般製品安全規則では、対象の商品に、EU内で責任を負う事業者が必要です。通信販売のページには、製造者と責任者の名前、連絡先などを載せます。[規則 (EU) 2023/988](https://eur-lex.europa.eu/eli/reg/2023/988/oj/eng)
- **玩具：** 該当すればCEマークなどが必要です。14歳以上の収集家向けと商品か包装に見やすく書かれた商品などは、対象外になる場合があります。サイトに「コレクター向け」と書くだけでは足りません。[欧州委員会](https://single-market-economy.ec.europa.eu/sectors/toys/toy-safety_en)
- **キャンセル：** 通信販売では、原則14日以内のキャンセルの権利があります。[Your Europe](https://europa.eu/youreurope/business/dealing-with-customers/consumer-contracts-guarantees/consumer-guarantees/index_en.htm)
- 確認すること：輸入者はだれか、国ごとのVAT率と言語、包装に関する登録

## EU以外の欧州
国ごとに確認します。EUの確認結果をそのまま使わないでください。

- **スイス：** 少額の発送による売上が年10万スイスフラン以上の通信販売事業者は、VATの登録が必要です。それより少ない場合の輸入時の税と手数料は別に確認します。[スイス連邦税務庁](https://www.estv.admin.ch/en/vat-mail-order-trade-and-platform-taxation)
- **ノルウェー：** 1点3,000クローネまでの個人向け商品には、販売者がVATを集める制度（VOEC）があります。売上が5万クローネを超えると登録が必要です。[ノルウェー税関](https://www.toll.no/en/corporate/import/the-voec-scheme)
- 確認すること：その他の国の税、関税、商品安全、返品、言語

## 通貨
価格は米ドルだけです。ポンド、ユーロ、カナダドルの表示は作っていません。足すときは、Stripeで実際に請求する通貨と額を決め、その額を国ごとに書く形にします。為替レートから計算した額は載せません。

先に確認すること：Stripeアカウントの国、使える通貨、入金の通貨と口座、換算の手数料、決済リンクの現地通貨表示（[Adaptive Pricing](https://docs.stripe.com/payments/currencies/localize-prices/adaptive-pricing)）

## 個人情報・Cookie・広告
- このサイトに、Cookieの同意を求める機能はありません。「対応済み」と書かないでください。
- 英国の監督機関は、広告のための保存や読み取りには同意が必要としています。アクセス解析には条件付きの例外があります。[ICO](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guidance-on-the-use-of-storage-and-access-technologies/)
- 確認すること：EU各国の同意の規則、Google アナリティクスの扱い、広告スクリプトの事業者名・データの使い道・同意の方法、`privacy.html` に英国・EUの方への説明（利用の根拠、国外への移転、苦情の申し出先など）を足す必要があるか
