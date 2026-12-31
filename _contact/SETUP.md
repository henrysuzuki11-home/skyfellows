# お問い合わせページ 接続メモ

`contact.html` は、まだ送信先につながっていません。いまは「このページからは、まだ送信できません」と表示し、送信ボタンを止め、既存のGoogleフォームへ案内しています。

HTMLだけでは、メールの受信も表への保存もできません。受け取る側の仕組み（送信先）が必要です。

**このリポジトリは公開されています。** パスワード、APIキー、個人のメールアドレス、スプレッドシートのIDは、ここに書かないでください。カネックスなど、他社の送信先も使わないでください。

## 先に決めること

| 決めること | 現在 |
|---|---|
| Skyfellow専用の受付メールアドレス | 未定 |
| 送信先を管理するGoogleアカウント（またはサービス）と管理者 | 未定 |
| 問い合わせを見る人、保存する期間、削除の方法 | 未定 |
| 個人情報の取り扱いページ（日英）のURL | 未作成 |
| 迷惑メールが増えたときの対策 | 未定 |

## 方法の比較

| 方法 | 向いている場合 | 注意 |
|---|---|---|
| Google Apps Script＋スプレッドシート | 表で管理したい | 専用アカウントで作る。アカウントの設定によっては、匿名での公開ができない |
| フォーム受信サービス | 設定を簡単にしたい | 料金、保存場所、個人情報の扱いを確認する。`contact.js` の応答判定を合わせる修正が必要 |
| 現在のGoogleフォームを続ける | 急がない | 追加の作業は不要。別ページに移動する |

おすすめは、Google Apps Scriptです。`contact.js` は下の応答形式に合わせてあります。

## Google Apps Scriptでの手順
1. Skyfellow専用のGoogleアカウントで、新しいスプレッドシートを作ります。
2. 「拡張機能」→「Apps Script」を開き、下のコードを貼り付けます。
3. 「プロジェクトの設定」→「スクリプト プロパティ」に、次の2つを入れます。
   - `SHEET_ID`：スプレッドシートのID
   - `NOTIFY_TO`：通知を受けるメールアドレス
4. 「デプロイ」→「ウェブアプリ」。実行ユーザーは自分、アクセスできるユーザーは「全員」にします。
5. 表示された `https://script.google.com/macros/s/…/exec` を、`contact-config.js` の `endpoint` に入れます。
6. 個人情報の取り扱いページのURLを `privacyUrl` に入れます。両方が埋まるまで、送信ボタンは動きません。

```js
const TYPES = ['business', 'collector', 'retailer', 'cars', 'other'];
const LIMITS = { name: 100, email: 200, company: 150, country: 100, item: 150, itemId: 10, interest: 300, quantity: 200, message: 4000, lang: 2 };

function reply(data) {
  return ContentService.createTextOutput(JSON.stringify(data)).setMimeType(ContentService.MimeType.JSON);
}
// 「=」などで始まる入力が、表の数式として動かないようにする
function safe(v) { return /^[\s]*[=+\-@]/.test(v) ? "'" + v : v; }

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website || Number(p.elapsed) < 3000) return reply({ ok: false });
  const v = {};
  for (const k in LIMITS) {
    v[k] = String(p[k] || '').trim();
    if (v[k].length > LIMITS[k]) return reply({ ok: false });
  }
  if (!TYPES.includes(p.type) || !v.name || !v.message || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.email)) return reply({ ok: false });
  if (p.type === 'retailer' && (!v.company || !v.country)) return reply({ ok: false });
  if (!/^[\w-]{8,60}$/.test(p.submissionId || '')) return reply({ ok: false });

  const props = PropertiesService.getScriptProperties();
  const lock = LockService.getScriptLock();
  let id;
  try {
    lock.waitLock(10000);
    const sheet = SpreadsheetApp.openById(props.getProperty('SHEET_ID')).getSheets()[0];
    const last = sheet.getLastRow();
    // 同じ送信が2回届いたときは、記録を増やさず同じ番号を返す
    const seen = last ? sheet.getRange(1, 1, last, 2).getValues().find(r => String(r[1]) === p.submissionId) : null;
    if (seen) return reply({ ok: true, stored: true, id: seen[0] });
    id = 'SF-' + Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyyMMdd') + '-' + Utilities.getUuid().slice(0, 6).toUpperCase();
    sheet.appendRow([id, p.submissionId, new Date(), p.type].concat(Object.keys(LIMITS).map(k => safe(v[k]))));
    SpreadsheetApp.flush();
  } catch (err) {
    return reply({ stored: false }); // 保存を確認できない。画面には「確認できませんでした」と出る
  } finally {
    lock.releaseLock();
  }
  // 通知に失敗しても、記録は表に残っている
  try {
    MailApp.sendEmail(props.getProperty('NOTIFY_TO'), '[Skyfellow] ' + p.type + ' ' + id, '新しいお問い合わせがあります。内容はスプレッドシートで確認してください。');
  } catch (err) { console.error('notify failed ' + id); }
  return reply({ ok: true, stored: true, id: id });
}
```

このコードは見本です。実際のアカウントでは、まだ動かしていません。

## 公開前のテスト
`contact-config.js` を手元だけで変更し、公開する前に確かめます。

- [ ] 5種類の用件を日英で送り、表に1行ずつ記録される
- [ ] 通知メールが届く
- [ ] 必須項目が空のとき、送信されない
- [ ] 送信ボタンを続けて押しても、記録は1件だけ
- [ ] 通信を切って送ると、エラーが表示され、入力内容が残る
- [ ] スプレッドシートを開けない設定にすると、受付番号が表示されない
- [ ] 個人情報の取り扱いページが、日英で開く

すべて確認できたら、`contact-config.js` をCommitしてPushします。Googleフォームは、しばらく残しておくと安心です。元に戻すときは、`endpoint` を `''` にします。

## 迷惑送信と個人情報
- 入力欄に見えない項目、送信までの時間、文字数、二重送信の確認を入れています。すべての迷惑送信は防げません。
- 送信先のURLは、公開ページから誰でも見られます。急に増えた場合は、Cloudflare Turnstileなどの追加を検討します。
- 入力内容は、送信するまで外部に送られません。ブラウザにも保存しません。アクセス解析にも送りません。
- 住所、電話番号、生年月日は求めていません。

## 用件を選んだ状態で開くリンク

| 用件 | リンク |
|---|---|
| 事業開発 | `contact.html?type=business` |
| コレクティブル・個人 | `contact.html?type=collector` |
| 商品を指定 | `contact.html?type=collector&item=商品のslug` |
| コレクティブル・法人 | `contact.html?type=retailer` |
| クラシックカー | `contact.html?type=cars` |
| その他 | `contact.html?type=other` |

登録のない値は無視します。商品名は `collectibles/items-data.js`（自動で作成）と一致したときだけ入ります。
