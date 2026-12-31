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
function doGet() { return reply({ service: 'skyfellow-contact' }); }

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
  if (!TYPES.includes(p.type) || !v.name || !v.message || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.email)) return reply({ ok: false });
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
  // 通知に失敗しても、記録は表に残っている
  try {
    MailApp.sendEmail(PropertiesService.getScriptProperties().getProperty('NOTIFY_TO'), '[Skyfellow] ' + p.type + ' ' + id, '新しいお問い合わせがあります。内容はスプレッドシートで確認してください。');
  } catch (err) { console.error('notify failed: ' + id); }
  return reply({ ok: true, stored: true, id: id });
}
