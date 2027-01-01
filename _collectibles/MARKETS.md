# 販売先の地域・国ごとの確認

`markets.json` を更新する前に読むメモです。公式情報を2027年1月1日に確認した内容で、法律や税務の助言ではありません。制度は変わるため、販売を始める前に公式ページと専門家に確認してください。このファイルも公開されます。原価、利益、登録番号、個人情報は書かないでください。

## 国・地域の分け方
`markets.json` の `policy` で、3つに分けています。

| `policy` | 対象（`id`） | サイトの表示 |
|---|---|---|
| `priority`：優先して調べる | 米国 `us`、カナダ `ca`、英国 `uk`、スイス `ch`、オーストラリア `au` | 配送・販売条件を確認中 |
| `hold`：当面保留 | EU加盟27か国 `eu` | 販売開始を当面保留 |
| `individual`：個別に確認 | EU以外のほかの欧州 `europe_other`、それ以外 `other` | 個別に確認します |

- 英国とスイスは、地理では欧州ですが、EU加盟国ではありません。「欧州は保留」と書かず、「EU加盟国向けの販売は保留」と書きます。
- オーストラリアは、欧州の区分に入れません。
- 英国は、グレートブリテンと北アイルランドで、税と商品安全の規則が違います。

## 国を「発送できます」にする
すべてそろった国だけが対象です。1つでも空欄なら「確認中」のままで、その国には販売できません。優先国として載せただけでは、何も有効になりません。

1. `countries` の国ごとに、次の3つを別々に確認し、日付を入れます。
   - `delivery`：配送できる。その国に販売品を送れること、梱包後の重さと大きさ、送料、関税の払い方
   - `ordering`：注文を受けられる。決済リンクの配送先の国、通貨、送料、税の設定
   - `sales`：販売してよい。その国の税、商品安全、消費者向けの条件
2. `tax_note` に、税・関税を、だれが、いつ払うかを日英で書きます。
3. その地域の `confirmed` に、確認した日付を入れます。
   - `tax`：税の登録と徴収
   - `safety`：商品安全と表示
   - `consumer`：返品、キャンセル、価格表示、言語
   - `payment`：Stripeで使う通貨、現地通貨の表示、入金
   - `privacy`：個人情報、Cookie、広告の同意
4. 国を足すときは、既存の国の1行をコピーします。例：ノルウェーは `"NO"`、`"region": "europe_other"`。地域の確認が済んでいても、国ごとの確認は省けません。

EUは、`policy` が `hold` の間、全部の日付を入れても有効になりません。再開すると決めたときだけ、`priority` か `individual` に変えます。

## 2027年1月1日の状況
どの国にも販売していません。「未確認」は、自分の商品と取引に当てはめた確認が終わっていないという意味です。

| 項目 | 米国 | カナダ | 英国 | スイス | オーストラリア | EU |
|---|---|---|---|---|---|---|
| 日本郵便の航空便（国際エアパケットを含む） | 差出可。申告と関税の前払いが必要 | 差出可 | 差出可 | 差出可。HSコード推奨 | 差出可 | 国ごとに制限 |
| 送料の地帯 | 第4 | 第3 | 第3 | 第3 | 第3 | 国ごとに確認 |
| 梱包後の重さ・大きさ | 未計測 | 未計測 | 未計測 | 未計測 | 未計測 | 保留 |
| 税・関税の負担者と額 | 未確定 | 未確定 | 未確定 | 未確定 | 未確定 | 保留 |
| 税の登録の要否 | 未確認 | 未確認 | 未確認（直販は原則必要） | 未確認（売上規模による） | 未確認（売上規模による） | 保留 |
| 商品安全・表示 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 保留 |
| 返品・キャンセル条件 | 未決定 | 未決定 | 未決定 | 未決定 | 未決定 | 保留 |
| Stripe・通貨 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 保留 |
| 個人情報・Cookie・広告 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 | 未確認 |

## 5か国に共通：配送
- 日本郵便の「差出可」は、その国への航空便を受け付けているという意味です。自分の商品を輸入してよいという確認ではありません。[差出可否早見表](https://www.post.japanpost.jp/service/send/oversea/information/overview.pdf)、[国別の条件と禁制品](https://www.post.japanpost.jp/cgi-kokusai/index_ja.php)
- 国際エアパケットは、2kgまでの追跡付きの航空便です。国の状況によって、追跡できない場合があります。[日本郵便](https://www.post.japanpost.jp/service/send/oversea/list/delivery/airpacket.html)
- 料金は2027年2月1日に変わります（下の表）。重さを測るまで、この額を使うとは決まりません。[料金改定](https://www.post.japanpost.jp/service/send/oversea/information/fee_revision_2027/)
- 複数の商品をまとめて送る場合は、重さ、送料、税の計算を別に確認します。

### 発送方法の方針（2027年1月1日決定）
**国際エアパケットを基本にします。** 8〜10ドルの商品1点では、EMSの送料が商品代の数倍になるためです。これは発送方法の方針で、販売や配送の開始を決めたものではありません。

| 宛先 | 国際エアパケット 100gまで：1月31日まで | 同：2月1日から | EMS 500gまで：1月31日まで | EMS 1kgまで：2月1日から |
|---|---|---|---|---|
| 米国（第4地帯） | 1,200円 | 1,680円 | 3,900円 | 7,400円 |
| カナダ、英国、スイス、オーストラリア（第3地帯） | 880円 | 1,190円 | 3,150円 | 5,100円 |

EMSは、次の場合だけ個別に検討します。
- **高額な商品：** EMSの損害賠償は、申し出がなければ2万円までです。超える額は、追加料金を払って申し出ます。[日本郵便](https://www.post.japanpost.jp/service/send/oversea/list/damage.html)
- **まとめ買い：** 2月1日から、EMSは1kgまで同じ料金です。何点からEMSが合うかは、梱包後の重さを測ってから計算します。
- **急ぎの発送**

EMSでも、関税、VAT・GST、商品安全の確認は省けません。国際エアパケットには損害賠償がありません（[日本郵便の英語版](https://www.post.japanpost.jp/service/send/oversea/list/delivery/airpacket_en.html)に「Compensation: Not provided」）。破損や不着のときの負担者を、販売前に決めます。

出典：[現在のEMS料金](https://www.post.japanpost.jp/int/charge/list/ems_all.html)、[2月1日からの新料金表](https://www.post.japanpost.jp/service/send/oversea/information/fee_revision_2027/charges.pdf)

## 米国
- **関税：** 日本郵便で2,500ドル以下の販売品を送るときは、差出人が認定事業者のアプリで申告し、関税などを先に払います。購入者が受け取るときに払う方法は使えません。免税の場合も、事業者の手数料がかかります。[日本郵便](https://www.post.japanpost.jp/service/send/oversea/information/2026/1225_01.html)
- **2027年1月20日から：** 301条などの追加関税の対象品と、ほかの省庁が規制する品は、新しい電子申告が必須になります。商品が当たるか、認定事業者のアプリが対応するかは未確認です。販売前に確認します。[米国税関](https://content.govdelivery.com/accounts/USDHSCBP/bulletins/42f29b6)
- **商品安全：** 主に12歳以下の子ども向けの商品は、第三者の試験と証明書が必要な場合があります。証明書が必要な輸入品は、金額が少なくても電子申告の対象です。大人向けの収集品に当たるかは、商品の見た目や売り方も含めて判断されます。[CPSC](https://www.cpsc.gov/FAQ/eFiling-Frequently-Asked-Questions-FAQ)、[子ども向け商品の考え方](https://www.cpsc.gov/Business--Manufacturing/Business-Education/Childrens-Products)
- **注文後：** 発送が遅れる場合の連絡や返金に規則があります。[FTC](https://www.ftc.gov/legal-library/browse/rules/mail-internet-or-telephone-order-merchandise-rule)
- **確認すること：** 関税の率、購入者からの受け取り方、州の売上税、返品の条件

## カナダ
- **税：** 郵便で届く20カナダドル以下の商品は、原則として輸入時のGST/HSTがかかりません。超えると、関税やGST/HSTの対象です。[カナダ国境サービス庁](https://www.cbsa-asfc.gc.ca/import/postal-postale/dtytx-drttx-eng.html)
- **商品安全：** 3歳未満の子どもが使いそうな玩具では、小さな部品が禁止されています。対象年齢の表示だけでは外れません。[カナダ保健省](https://www.canada.ca/en/health-canada/services/consumer-product-safety/reports-publications/industry-professionals/industry-guide-safety-requirements-children-toys-related-products-summary/guidance-document.html)
- **確認すること：** 販売者のGST/HST登録、通関手数料、州ごとの税と返品の規則、英語とフランス語の表示

## 英国
- **VAT：** 国外にある135ポンド以下の商品を、グレートブリテンの購入者に直接売る場合は、原則として販売者がVATを登録し、販売時に徴収します。135ポンドは、送料などを除いた1回の発送の合計で見ます。[GOV.UK](https://www.gov.uk/guidance/vat-and-overseas-goods-sold-directly-to-customers-in-the-uk)
- **例外：** マーケットプレイス経由の販売、英国のVAT登録番号を示した事業者への販売、北アイルランド宛ては扱いが違います。
- **関税：** 135ポンド以下の関税の免除は、廃止が予定されています。[政府の回答](https://www.gov.uk/government/consultations/reforming-the-customs-treatment-of-low-value-imports-into-the-united-kingdom/outcome/reforming-the-customs-treatment-of-low-value-imports-into-the-united-kingdom-consultation-response)
- **商品安全：** 14歳未満の子どもの遊びに使うことを意図した商品は、玩具の規則の対象です。該当すれば、適合の確認、表示、輸入者の名前と住所などが必要です。[GOV.UK](https://www.gov.uk/government/publications/toys-safety-regulations-2011/toys-safety-regulations-2011-great-britain)
- **キャンセル：** 通信販売では、商品が届いてから14日以内のキャンセルの権利を、販売者が知らせる必要があります。[GOV.UK](https://www.gov.uk/online-and-distance-selling-for-businesses)
- **確認すること：** 必ずかかる費用を含む価格表示、輸入者はだれか

## スイス
- **VAT：** 少額の発送による売上が年10万スイスフラン以上の通信販売事業者は、登録が必要です。国外の事業者には、スイス国内の税務代理人も必要です。[スイス連邦税務庁](https://www.estv.admin.ch/en/vat-mail-order-trade-and-platform-taxation)
- **輸入時の税：** 登録していない事業者からの発送では、税額が5スイスフラン以下なら輸入税がかかりません。超えると購入者側で税がかかります。[スイス連邦消費者局](https://www.konsum.admin.ch/en/frequently-asked-questions-faq)
- **商品安全：** 14歳未満の子ども向けの玩具には、スイスの玩具の規則と警告表示があります。EUの確認で代用できるとは限りません。[スイス連邦食品安全獣医局](https://blv.admin.ch/blv/de/home/gebrauchsgegenstaende/kinderartikel.html)
- **返品：** 消費者局は、撤回の権利があるのは特定の種類の契約だけと説明しています。通信販売での扱いと、自分で決める返品条件を確認します。
- **確認すること：** 通関手数料と負担者、必要な言語

## オーストラリア
- **GST：** 1,000豪ドル以下の商品を国外から消費者に売り、オーストラリア向けの売上が年75,000豪ドル以上になる事業者は、登録してGSTを集める必要があります。マーケットプレイス経由では、運営者が集める場合があります。[豪州国税庁](https://www.ato.gov.au/businesses-and-organisations/international-tax-for-business/gst-for-non-resident-businesses/gst-on-low-value-imported-goods)（ページを自動で開けず、同庁の検索結果で確認。販売前に本文を読むこと）
- **商品安全：** 36か月以下の子ども向けの玩具には、小さな部品などの義務規格があります。年上向けと表示しても、対象と判断される場合があります。インターネット販売も対象です。[ACCC](https://www.productsafety.gov.au/business/search-mandatory-standards/toys-for-children-up-to-and-including-36-months-of-age-mandatory-standard)
- **返品：** オーストラリアの消費者に直接売る国外の事業者も、不良品などについての消費者保証を守る必要があります。気が変わっただけの返品は、この保証の対象外です。[ACCC](https://www.accc.gov.au/consumers/buying-products-and-services/buying-online)
- **確認すること：** 輸入時の関税と手数料、検疫・禁制品、売上規模の数え方

## EU（当面保留）
サイトの閲覧と問い合わせは止めていません。販売と注文は無効です。

- **日本郵便で送れる国が限られます。** 日本郵便の取扱条件で、ほかの配送会社の条件は未確認です。EUへの発送や販売が法律で禁止されているという意味ではありません。150ユーロ以下の販売品について、次の条件が出ています。個人が売る場合も同じです。[日本郵便 2026年12月28日](https://www.post.japanpost.jp/service/send/oversea/information/2026/1228_01.html)
  - ドイツ：金額にかかわらず、販売品を送れません。
  - アイルランド、オーストリア、ギリシャ、クロアチア、チェコ、ハンガリー、ブルガリア、ポーランド、ルーマニア：送れません。
  - イタリア、エストニア、オランダ、スウェーデン、スペイン、スロバキア、デンマーク、フランス、ベルギー、マルタ、ルクセンブルク：推奨事業者（Zonos）で申告し、差出人が関税とVATを先に払う方法なら送れます。フランス宛てのEMSは、この方法を使えません。
  - キプロス、ポルトガル、ラトビア：1月7日から、同じ方法で送れるようになります。
  - フィンランド、スロベニア、リトアニア：上の国とは別の条件があります。
  - 内容品の種類を「贈物」などと偽って送ってはいけません。
- **関税など：** 日本郵便の案内では、150ユーロ以下の販売品に、内容品ごとに関税3ユーロと取扱手数料2ユーロがかかります。欧州委員会は、関税を「品目の分類ごと」と説明しており（同じTシャツ5枚で3ユーロ）、数え方は申告方法で変わることがあります。販売前に、使う配送会社へ単位と計算方法を確認します。期間と対象も限られるため、どの商品でも同じ額とは書かないでください。[欧州委員会](https://taxation-customs.ec.europa.eu/news/guidance-and-legal-text-temporary-flat-fee-low-value-imports-which-will-apply-until-1-july-2028-2026-06-08_en)
- **VAT：** 税率は国ごとに違います。販売時に集めて納めるIOSSは、EU外の事業者の場合、原則としてEU内の代理人が必要です。[欧州委員会](https://vat-one-stop-shop.ec.europa.eu/one-stop-shop/register-oss_en)
- **EU内の責任者：** 一般製品安全規則では、対象の商品に、EU内で責任を負う事業者が必要です。通信販売のページには、製造者と責任者の名前、連絡先などを載せます。[規則 (EU) 2023/988](https://eur-lex.europa.eu/eli/reg/2023/988/oj/eng)
- **玩具：** 該当すればCEマークなどが必要です。14歳以上の収集家向けと商品か包装に見やすく書かれた商品などは、対象外になる場合があります。サイトに「コレクター向け」と書くだけでは足りません。[欧州委員会](https://single-market-economy.ec.europa.eu/sectors/toys/toy-safety_en)
- **キャンセル：** 通信販売では、原則14日以内のキャンセルの権利があります。[Your Europe](https://europa.eu/youreurope/business/dealing-with-customers/consumer-contracts-guarantees/consumer-guarantees/index_en.htm)
- 確認すること：輸入者はだれか、国ごとのVAT率と言語、包装に関する登録

## その他の国・地域
国ごとに確認します。EUや優先国の結果をそのまま使わないでください。例：ノルウェーには、1点3,000クローネまでの個人向け商品のVATを販売者が集める制度（VOEC）があります。[ノルウェー税関](https://www.toll.no/en/corporate/import/the-voec-scheme)

## 通貨とStripe
価格は米ドルだけです。ポンド、スイスフラン、豪ドル、カナダドル、ユーロの額は載せません。足すときは、Stripeで実際に請求する通貨と額を決め、その額を国ごとに書く形にします。

Stripeの公式資料では、決済リンクの現地通貨表示（Adaptive Pricing）は常に有効で、切り替えられません。現地通貨を選んだ購入者は、2〜4％の換算手数料を含む額を払います。[Stripe](https://docs.stripe.com/payments/currencies/localize-prices/adaptive-pricing)

先に管理画面で確認すること：アカウントの国での対応、5か国で表示される通貨、入金の通貨と口座、事業者が払う換算手数料、住所の入力、配送先の国、送料と税の表示

## 個人情報・Cookie・広告
- このサイトに、Cookieの同意を求める機能はありません。「対応済み」と書かないでください。
- 英国の監督機関は、広告のための保存や読み取りには同意が必要としています。アクセス解析には条件付きの例外があります。[ICO](https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guidance-on-the-use-of-storage-and-access-technologies/)
- 確認すること：EU各国の同意の規則、Google アナリティクスの扱い、広告スクリプトの事業者名・データの使い道・同意の方法、`privacy.html` に英国・EUの方への説明（利用の根拠、国外への移転、苦情の申し出先など）を足す必要があるか
