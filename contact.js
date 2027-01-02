// Skyfellow contact form. No dependencies.
(function () {
  'use strict';
  var form = document.getElementById('cf');
  if (!form) return;
  var cfg = window.SKYFELLOW_CONTACT || {};
  var connected = /^https:\/\//.test(cfg.endpoint || '') && !!cfg.privacyUrl;
  var TYPES = ['business', 'collector', 'retailer', 'cars', 'other'];
  var $ = function (id) { return document.getElementById(id); };
  var jp = function () { return document.body.classList.contains('lang-jp'); };
  var item = $('cf-item'), status = $('cf-status'), send = $('cf-send'), copy = $('cf-copy');
  var started = Date.now(), sending = false, linked = null, submissionId = '';

  var T = {
    required: ['Please fill in this field.', 'この項目を入力してください。'],
    type: ['Please choose a topic.', 'ご用件を選んでください。'],
    email: ['Please check the email address.', 'メールアドレスの形式をご確認ください。'],
    check: ['Please check the fields marked in red.', '赤く表示された項目をご確認ください。'],
    copied: ['Copied, but not sent yet. Open the Google Form and paste the text into “Message”.', 'コピーしました。まだ送信されていません。Googleフォームを開き、お問い合わせ内容の欄に貼り付けてください。'],
    manual: ['Your message has not been sent. Select and copy the text below, then paste it into the Google Form.', 'まだ送信されていません。下の文章を選んでコピーし、Googleフォームに貼り付けてください。'],
    sending: ['Sending…', '送信しています…'],
    done: ['Your message has been received. Reference: ', 'お問い合わせを受け付けました。受付番号：'],
    mailed: [' We have also sent you a confirmation email.', '確認メールもお送りしました。'],
    unsure: ['We could not confirm that your message arrived. What you entered is still here, so you can try again. The same message will not be recorded twice.', '受付を確認できませんでした。入力内容は残っていますので、もう一度お試しください。同じ内容が二重に記録されることはありません。'],
    rejected: ['Your message was not accepted. Please check what you entered, or use the Google Form.', '受け付けできませんでした。入力内容をご確認いただくか、Googleフォームをご利用ください。']
  };
  // ?topic=water-… puts a subject line at the top of the message (older links from the Water pages; they now open contact-answ.html)
  var SUBJECTS = {
    'water-distribution': ['Water / ANSW: beverage and distribution partnership', '水・ANSW：飲料・流通のパートナーシップ'],
    'water-hospitality': ['Water / ANSW: hotels, restaurants and sport', '水・ANSW：ホテル・レストラン・スポーツ'],
    'water-company': ['Water / ANSW: company and business information', '水・ANSW：企業情報・事業について'],
    'water-forest': ['Water / ANSW: forest conservation and sustainability', '水・ANSW：森林保全・サステナビリティの連携'],
    'water-media': ['Water / ANSW: media and interviews', '水・ANSW：メディア・取材']
  };
  var subject = null, filled = '';
  function subjectLine() { return subject ? (jp() ? '【' + subject[1] + '】' : '[' + subject[0] + ']') + '\n\n' : ''; }
  function fillSubject() { // never overwrites what the visitor has typed
    var m = form.elements.message;
    if (subject && m.value === filled) m.value = filled = subjectLine();
  }
  var lastMessage = null;
  function say(key, kind, extra, mailed) {
    lastMessage = key ? [key, kind, extra, mailed] : null;
    status.className = 'cf-status' + (kind ? ' ' + kind : '');
    $('cf-alt').hidden = key !== 'unsure' && key !== 'rejected'; // offer the Google Form when sending fails
    status.textContent = key ? T[key][jp() ? 1 : 0] + (extra || '') + (mailed ? (jp() ? '。' : '.') + T.mailed[jp() ? 1 : 0] : '') : '';
  }

  /* ---- topic ---- */
  // contact-answ.html has no topic buttons: a hidden type, and optional check boxes called "topics"
  var answ = form.dataset.form === 'answ', radios = form.querySelectorAll('input[type="radio"][name="type"]');
  function type() { var r = form.querySelector('input[name="type"]:checked') || (answ && form.elements.type); return r ? r.value : ''; }
  function refresh() {
    var t = type();
    form.querySelectorAll('[data-for]').forEach(function (box) {
      var on = box.dataset.for.split(' ').indexOf(t) !== -1;
      box.hidden = !on;
      box.querySelectorAll('input,textarea,select').forEach(function (el) { el.disabled = !on; });
    });
    form.querySelectorAll('[data-required-for]').forEach(function (el) {
      var need = !el.disabled && el.dataset.requiredFor.split(' ').indexOf(t) !== -1;
      el.required = need;
      var mark = form.querySelector('label[for="' + el.id + '"] .opt');
      if (mark) mark.hidden = need;
      var req = form.querySelector('label[for="' + el.id + '"] .req');
      if (req) req.hidden = !need;
    });
  }
  function itemName(p) { return (jp() ? p.jp : p.en) + ' (' + p.id + ')'; }

  // ?type= and ?item= are only compared with known values, never written to the page as given
  var q = new URLSearchParams(location.search);
  var wanted = q.get('type');
  if (!answ && Object.prototype.hasOwnProperty.call(SUBJECTS, q.get('topic'))) subject = SUBJECTS[q.get('topic')];
  if (answ) form.querySelectorAll('input[name="topics"]').forEach(function (c) { if (c.value === q.get('topic')) c.checked = true; });
  else if (TYPES.indexOf(wanted) !== -1) form.querySelector('input[name="type"][value="' + wanted + '"]').checked = true;
  var items = window.TFJ_ITEMS || [];
  linked = items.filter(function (p) { return p.slug === q.get('item'); })[0] || null;
  function fillItems() {
    if (!item) return;
    var list = $('cf-items');
    list.replaceChildren.apply(list, items.map(function (p) { var o = document.createElement('option'); o.value = itemName(p); return o; }));
    if (linked) item.value = itemName(linked);
  }
  if (item) item.addEventListener('input', function () { linked = null; });
  form.addEventListener('change', function (e) { if (e.target.name === 'type') { refresh(); clear(e.target); } });

  /* ---- checks ---- */
  function box(el) { return el.closest('.f') || el.closest('fieldset'); }
  function clear(el) {
    var b = box(el); if (!b) return;
    b.classList.remove('bad');
    var m = b.querySelector('.err'); if (m) { m.textContent = ''; m.removeAttribute('data-key'); }
    el.removeAttribute('aria-invalid');
  }
  function fail(el, key) {
    var b = box(el), m = b.querySelector('.err');
    b.classList.add('bad'); m.dataset.key = key; m.textContent = T[key][jp() ? 1 : 0];
    el.setAttribute('aria-invalid', 'true');
  }
  function valid() {
    var bad = [];
    if (radios.length) clear(radios[0]);
    if (!type()) { fail(radios[0], 'type'); bad.push(radios[0]); }
    ['name', 'email', 'company', 'country', 'message'].forEach(function (n) {
      var el = form.elements.namedItem(n); if (el.disabled) return;
      clear(el);
      var v = el.value.trim();
      if (n === 'message' && filled && v === filled.trim()) v = ''; // only the subject line, nothing written yet
      if (el.required && !v) { fail(el, 'required'); bad.push(el); }
      else if (n === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) { fail(el, 'email'); bad.push(el); }
    });
    if (bad.length) { say('check', 'bad'); bad[0].focus(); }
    return !bad.length;
  }
  form.addEventListener('input', function (e) { if (e.target.id === 'cf-text') return; submissionId = ''; $('cf-out').hidden = true; if (lastMessage && lastMessage[1] === 'info') say(''); if (e.target.name && box(e.target)) clear(e.target); });

  /* ---- the ANSW form: its name and the chosen areas go on top of the message, because the receiver keeps a fixed set of columns ---- */
  function fullMessage() {
    var m = form.elements.message.value.trim();
    if (!answ) return m;
    var ja = jp(), chosen = Array.prototype.map.call(form.querySelectorAll('input[name="topics"]:checked'), function (c) { return c.closest('label').querySelector(ja ? '.t .jp' : '.t .en').textContent; });
    return ja ? '【ANSW専用フォーム】\nご関心のある内容：' + (chosen.join('、') || '選択なし') + '\n\n' + m
      : '[ANSW enquiry form]\nArea of interest: ' + (chosen.join('; ') || 'none selected') + '\n\n' + m;
  }

  /* ---- the message as plain text ---- */
  function text() {
    var i = jp() ? 1 : 0, rows = [];
    if (!answ) rows.push([['Topic', 'ご用件'][i], form.querySelector('input[name="type"]:checked').closest('label').querySelector(jp() ? '.t .jp' : '.t .en').textContent]);
    [['company', 'Company or shop', '会社名・店舗名'], ['country', 'Country or region', '国・地域'], ['item', 'Item', '商品'], ['interest', 'Products of interest', '関心のある商品'], ['quantity', 'Quantity and timing', '数量・時期']].forEach(function (r) {
      var el = form.elements.namedItem(r[0]);
      if (el && !el.disabled && el.value.trim()) rows.push([r[1 + i], el.value.trim()]);
    });
    return rows.map(function (r) { return r[0] + ': ' + r[1]; }).join('\n') + '\n\n' + fullMessage();
  }

  /* ---- not connected: help the visitor move the text to the Google Form ---- */
  copy.addEventListener('click', function () {
    if (!valid()) return;
    var out = $('cf-text');
    out.value = text(); $('cf-out').hidden = false;
    var done = function (ok) { say(ok ? 'copied' : 'manual', 'info'); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(out.value).then(function () { done(true); }, function () { done(false); });
    else done(false);
  });

  /* ---- connected: success is shown only when the server says the message was stored ---- */
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!connected || sending || !valid()) return;
    sending = true; send.disabled = true; say('sending', 'info');
    if (!submissionId) submissionId = crypto.randomUUID ? crypto.randomUUID() : Date.now() + '-' + Math.random().toString(36).slice(2);
    var body = new URLSearchParams();
    new FormData(form).forEach(function (v, k) { if (k !== 'topics') body.append(k, k === 'message' ? fullMessage() : String(v).trim()); });
    body.append('itemId', linked && !item.disabled ? linked.id : '');
    body.append('lang', jp() ? 'ja' : 'en');
    body.append('elapsed', Date.now() - started);
    body.append('submissionId', submissionId);
    var stop = new AbortController(), timer = setTimeout(function () { stop.abort(); }, 20000);
    fetch(cfg.endpoint, { method: 'POST', body: body, signal: stop.signal })
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) {
        if (j && j.ok === true && j.stored === true && j.id) {
          $('cf-fields').hidden = true; say('done', 'good', String(j.id), j.confirmed === true); status.focus();
        } else if (j && j.ok === false) { say('rejected', 'bad'); submissionId = ''; }
        else throw 0;
      })
      .catch(function () { say('unsure', 'bad'); })
      .then(function () { clearTimeout(timer); sending = false; send.disabled = false; });
  });

  /* ---- start ---- */
  // on <html>, because switching language replaces the classes on <body>
  document.documentElement.classList.add(connected ? 'cf-on' : 'cf-off');
  send.disabled = !connected;
  if (connected) document.querySelectorAll('.cf-privacy').forEach(function (a) { a.href = cfg.privacyUrl; });
  function relabel() {
    fillItems(); fillSubject();
    form.querySelectorAll('.err[data-key]').forEach(function (m) { m.textContent = T[m.dataset.key][jp() ? 1 : 0]; });
    if (lastMessage) say.apply(null, lastMessage);
  }
  document.querySelectorAll('.lbtn').forEach(function (b) { b.addEventListener('click', relabel); });
  refresh(); relabel();
})();
