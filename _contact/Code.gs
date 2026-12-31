// Skyfellow お問い合わせの受信用コード（Google Apps Script）
// Skyfellow専用アカウントのスプレッドシートに貼り付けて使う。手順は SETUP.md。
// 通知先のメールアドレスはここに書かず、スクリプト プロパティの NOTIFY_TO に入れる。

const SHEET = 'Inquiries';
const TYPES = ['business', 'collector', 'retailer', 'cars', 'other'];
const LIMITS = { name: 100, email: 200, company: 150, country: 100, item: 150, itemId: 10, interest: 300, quantity: 200, message: 4000, lang: 2 };

// 最初に1回だけ実行する。シートを用意し、Googleの許可画面を出す。
function setup() {
  const to = PropertiesService.getScriptProperties().getProperty('NOTIFY_TO');
  if (!to) throw new Error('スクリプト プロパティに NOTIFY_TO（通知先のメールアドレス）を入れてください');
  const book = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = book.getSheetByName(SHEET) || book.insertSheet(SHEET);
  if (sheet.getLastRow() === 0) {
    sheet.appendRow(['id', 'submissionId', 'received', 'type'].concat(Object.keys(LIMITS)));
    sheet.setFrozenRows(1);
  }
  console.log('準備ができました。1日に送れる通知の残り：' + MailApp.getRemainingDailyQuota());
}

function reply(data) {
  return ContentService.createTextOutput(JSON.stringify(data)).setMimeType(ContentService.MimeType.JSON);
}

// 接続の確認用。問い合わせの内容は返さない。
function doGet() { return reply({ service: 'skyfellow-contact', version: 2 }); }

// 「=」などで始まる入力が、表の数式として動かないようにする
function safe(v) { return /^\s*[=+\-@]/.test(v) ? "'" + v : v; }

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website || !(Number(p.elapsed) >= 3000)) return reply({ ok: false });
  const v = {};
  for (const k in LIMITS) {
    v[k] = String(p[k] || '').trim();
    if (v[k].length > LIMITS[k]) return reply({ ok: false });
  }
  if (!TYPES.includes(p.type) || !v.name || !v.message || !/^[^\s@,;<>()\"]+@[^\s@,;<>()\"]+\.[^\s@,;<>()\"]+$/.test(v.email)) return reply({ ok: false });
  if (p.type === 'retailer' && (!v.company || !v.country)) return reply({ ok: false });
  if (!/^[\w-]{8,60}$/.test(p.submissionId || '')) return reply({ ok: false });

  const lock = LockService.getScriptLock();
  let id;
  try {
    lock.waitLock(10000);
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET);
    if (!sheet) throw new Error('sheet not found');
    // 同じ送信が2回届いたときは、記録を増やさず同じ番号を返す
    const last = sheet.getLastRow();
    const seen = last ? sheet.getRange(1, 1, last, 2).getValues().find(function (r) { return String(r[1]) === p.submissionId; }) : null;
    if (seen) return reply({ ok: true, stored: true, id: seen[0] });
    id = 'SF-' + Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyyMMdd') + '-' + Utilities.getUuid().slice(0, 6).toUpperCase();
    sheet.appendRow([id, p.submissionId, new Date(), p.type].concat(Object.keys(LIMITS).map(function (k) { return safe(v[k]); })));
    SpreadsheetApp.flush();
  } catch (err) {
    console.error('store failed: ' + err);
    return reply({ stored: false }); // 保存を確認できない。画面には「受付を確認できませんでした」と出る
  } finally {
    lock.releaseLock();
  }
  // メールに失敗しても、記録は表に残っている
  const confirmed = confirmToSender(p.type, v, id);
  notifyStaff(p.type, v, id, confirmed);
  return reply({ ok: true, stored: true, id: id, confirmed: confirmed });
}

const TOPICS = {
  business: ['Business Development', '事業開発'],
  collector: ['Collectibles, for yourself', 'コレクティブル（個人の方）'],
  retailer: ['Collectibles, for your shop', 'コレクティブル（店舗・法人の方）'],
  cars: ['Classic Cars', 'クラシックカー'],
  other: ['Something else', 'その他']
};

function notifyAddress() { return PropertiesService.getScriptProperties().getProperty('NOTIFY_TO'); }

// 問い合わせた方への確認メール。画面で選んでいた言語で送る。
// 他人のアドレスを入力して宣伝文を送りつける悪用を防ぐため、入力された文章や名前は載せない。
function confirmToSender(type, v, id) {
  try {
    if (MailApp.getRemainingDailyQuota() <= 20) return false; // 担当者への通知の分を残す
    const cache = CacheService.getScriptCache();
    const key = 'confirm:' + v.email.toLowerCase();
    const count = Number(cache.get(key) || 0);
    if (count >= 3) return false; // 同じ宛先には6時間に3通まで
    cache.put(key, String(count + 1), 21600);

    const ja = v.lang === 'ja';
    const topic = TOPICS[type][ja ? 1 : 0];
    const noOrder = type === 'collector' || type === 'retailer';
    const body = ja ? [
      'お問い合わせいただき、ありがとうございます。',
      '次の内容で受け付けました。',
      '',
      '受付番号：' + id,
      'ご用件：' + topic,
      '',
      '内容を確認し、担当者からメールでご連絡します。',
      noOrder ? 'このメールは、ご注文の確定をお知らせするものではありません。' : '',
      '',
      'このメールは自動でお送りしています。お心当たりがない場合は、破棄してください。',
      '',
      'Skyfellow Initiative',
      'https://skyfellow-initiative.com/',
      '個人情報の取り扱い：https://skyfellow-initiative.com/privacy.html'
    ] : [
      'Thank you for contacting Skyfellow Initiative.',
      'We have received your message.',
      '',
      'Reference: ' + id,
      'Topic: ' + topic,
      '',
      'We will read it and reply by email.',
      noOrder ? 'This email does not confirm an order.' : '',
      '',
      'This is an automatic message. If you did not contact us, please ignore it.',
      '',
      'Skyfellow Initiative',
      'https://skyfellow-initiative.com/',
      'Privacy notice: https://skyfellow-initiative.com/privacy.html'
    ];
    MailApp.sendEmail({
      to: v.email,
      subject: ja ? '【Skyfellow Initiative】お問い合わせを受け付けました（' + id + '）' : 'We received your message (' + id + ') | Skyfellow Initiative',
      body: body.join('\n').replace(/\n{3,}/g, '\n\n'),
      name: 'Skyfellow Initiative',
      replyTo: notifyAddress()
    });
    return true;
  } catch (err) {
    console.error('confirm failed: ' + id);
    return false;
  }
}

// 担当者への通知。返信すると、問い合わせた方に届く。
function notifyStaff(type, v, id, confirmed) {
  try {
    const rows = [
      ['受付番号', id],
      ['受付日時', Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd HH:mm') + '（日本時間）'],
      ['用件', TOPICS[type][1]],
      ['お名前', v.name],
      ['メール', v.email],
      ['会社・店舗', v.company],
      ['国・地域', v.country],
      ['商品', v.item + (v.itemId && v.item.indexOf(v.itemId) === -1 ? ' ' + v.itemId : '')],
      ['関心のある商品', v.interest],
      ['数量・時期', v.quantity],
      ['画面の言語', v.lang === 'ja' ? '日本語' : '英語'],
      ['確認メール', confirmed ? '送信しました' : '送っていません']
    ].filter(function (r) { return r[1]; });
    MailApp.sendEmail({
      to: notifyAddress(),
      subject: '[Skyfellow] ' + TOPICS[type][1] + ' ' + id,
      body: '新しいお問い合わせがあります。\nこのメールに返信すると、お問い合わせの方に届きます。\n\n' +
        rows.map(function (r) { return r[0] + '：' + r[1]; }).join('\n') +
        '\n\n--- お問い合わせ内容 ---\n' + v.message,
      name: 'Skyfellow お問い合わせ',
      replyTo: v.email
    });
  } catch (err) { console.error('notify failed: ' + id); }
}
