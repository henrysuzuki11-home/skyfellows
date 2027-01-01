#!/usr/bin/env python3
"""Builds the Tiny Finds Japan pages in collectibles/ from the files in this folder.

  python3 _collectibles/build.py            check the data, then write the pages
  python3 _collectibles/build.py --check    check the data only

Uses the Python standard library only. How to update the content: see ADMIN.md.
"""
import argparse, datetime, html, json, re, sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = 'https://skyfellow-initiative.com/collectibles/'
CONTACT = '../contact.html'  # from collectibles/; the page itself decides how a message is sent

CATEGORIES = [  # key, English, Japanese, line for the retailers page
    ('animals', 'Animals', '動物', 'Cats and dogs with a sense of humour', '表情やポーズが楽しい猫や犬'),
    ('games', 'Games', 'ゲーム', 'Characters from Japanese video games', '日本のゲームに登場するキャラクター'),
    ('anime', 'Anime and characters', 'アニメ・キャラクター', 'Figures and objects from anime and cartoons', 'アニメに登場する人物や道具'),
    ('kawaii', 'Kawaii mascots', 'かわいいマスコット', 'Small, round and glossy mascots', '丸くてつやのある小さなマスコット'),
]
STATUS = {  # key: label shown to visitors, sentence shown on the item page
    'introducing': ('On show', 'ご紹介中', 'This item is on show only. It is not for sale at the moment.', '現在はご紹介のみで、販売はしていません。'),
    'preparing': ('Getting ready', '販売準備中', 'We are getting this item ready for sale. Price and shipping will be shown here once they are confirmed.', '販売に向けて準備中です。価格と配送条件は、確定後にこのページでご案内します。'),
    'on_sale': ('For sale', '販売中', '', ''),
    'sold_out': ('Sold out', '売り切れ', 'This item is no longer available.', 'この商品の販売は終了しました。'),
}
EU = set('AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE'.split())   # 27 member states
EUROPE_OTHER = set('AD AL BA FO GI IS LI MC MD ME MK NO RS SM UA VA XK'.split())
OWN_REGION = {'US': 'us', 'CA': 'ca', 'GB': 'uk', 'CH': 'ch', 'AU': 'au'}   # handled one by one; GB and CH are not in the EU
REGION_CHECKS = {'tax', 'safety', 'consumer', 'payment', 'privacy'}
policies = {'priority': [], 'hold': [], 'individual': []}   # regions of markets.json by policy
open_countries = {}   # country code: entry of markets.json, only when every check is dated
errors, warnings = [], []


# ---------------------------------------------------------------- helpers
esc = lambda s: html.escape(str(s), quote=True)

def two(en, jp):
    return f'<span class="en">{en}</span><span class="jp" lang="ja">{jp}</span>'

def T(d):
    return two(esc(d['en']), esc(d['jp']))

def nb(*parts):  # keeps Japanese phrases together when a heading wraps
    return ''.join(f'<span class="nb">{p}</span>' for p in parts)

def heading_jp(s):  # allow line breaks after particles and punctuation, or before a long katakana word
    return ''.join(f'<span class="nb">{esc(p)}</span>' for p in re.split(r'(?<=[のをはに、。）])(?=[^のをはに、。）])', s) if p)

def link(url, text, cls=''):
    ext = ' target="_blank" rel="noopener noreferrer"' if url.startswith('http') else ''
    return f'<a href="{esc(url)}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{ext}>{text}</a>'

def contact(kind, en, jp, up='', item=None, cls=''):
    q = f'?type={kind}' + (f'&item={item}' if item else '')
    return f'<a class="btn {cls}" href="{esc(up + CONTACT + q)}">{two(en, jp)}</a>'

def date(s, where):
    if not s:
        return None
    try:
        d = datetime.date.fromisoformat(s)
    except ValueError:
        errors.append(f'{where}: 日付は 2026-12-31 の形で書いてください（{s}）')
        return None
    if d > datetime.date.today():
        errors.append(f'{where}: 未来の日付は使えません（{s}）')
    return d

def show_date(d):
    return two(f'{d.day} {d:%B %Y}', f'{d.year}年{d.month}月{d.day}日')


# ---------------------------------------------------------------- load and check
def load_products(data, images):
    items = data['products']
    seen = set()
    for p in items:
        w = p.get('id', '?')
        for key in ('id', 'slug'):
            v = p.get(key)
            if v and v in seen:
                errors.append(f'{w}: {key} が重複しています（{v}）')
            seen.add(v)
        if p['slug'] and not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', p['slug']):
            errors.append(f'{w}: slug は半角の小文字・数字・ハイフンだけにしてください')
        if p['status'] not in STATUS:
            errors.append(f'{w}: status は {" / ".join(STATUS)} のどれかにしてください')
            p['status'] = 'introducing'
        if p['category'] not in [c[0] for c in CATEGORIES] + [None]:
            errors.append(f'{w}: 未登録のカテゴリーです（{p["category"]}）')
        if p['slug'] and not p['category']:
            errors.append(f'{w}: 商品ページを作る商品には category が必要です')
        if p['series'] and p['series'] not in data['series']:
            errors.append(f'{w}: series が見つかりません（{p["series"]}）')
        if not p['photos']:
            errors.append(f'{w}: 写真がありません')
        for ph in p['photos']:
            for f in (ph['file'], ph.get('cut')):
                if f and not (images / f).is_file():
                    errors.append(f'{w}: 写真が見つかりません（{f}）')
        for k in ('added_to_site', 'arrived'):
            p[k] = date(p.get(k), f'{w} {k}')
        for k, v in p['confirmed'].items():
            date(v, f'{w} confirmed.{k}')
        check_sale(p, w)
    return [p for p in items if p['publish']]

READY = {  # products.json "sales_ready": site-wide checks before anything can go on sale
    'payments': '決済と入金の機能が使えること', 'seller_info': '販売者情報・特定商取引法に基づく表示',
    'returns': '返品・キャンセル・問い合わせの対応', 'hosting': '公開先の利用規約', 'owner_approval': '販売を始めるという本人の決定',
}

def check_ready(data):
    """Only once a product is set to on_sale: every site-wide check needs a date, and the seller page must exist."""
    r = data['sales_ready']
    if set(r) != set(READY) | {'seller_info_url'}:
        errors.append(f'sales_ready: 使える項目は {" / ".join(READY)} / seller_info_url だけです')
        return
    done = {k: date(r[k], f'sales_ready.{k}') for k in READY}
    for site in ('stripe', 'ebay'):
        urls = [u for p in data['products'] if (v := p['sales_url'][site]) for u in (set(v.values()) if isinstance(v, dict) else [v])]
        for u in sorted({u for u in urls if urls.count(u) > 1}):
            errors.append(f'同じ販売先のURLが2つ以上の商品に入っています（{u}）')
    if any(p['status'] == 'on_sale' for p in data['products']):
        missing = [f'{k}（{v}）' for k, v in READY.items() if not done[k]] + ([] if r['seller_info_url'] else ['seller_info_url（販売者情報のページ）'])
        if missing:
            errors.append(f'sales_ready: 「販売中」の商品を出す前に、次の確認が必要です: {", ".join(missing)}')

def load_markets(data):
    """Each country needs its own delivery, ordering and sales checks. Naming a region never opens it, and "hold" keeps it closed."""
    regions = {r['id']: r for r in data['regions']}
    date(data['checked'], 'markets.json checked')
    for r in data['regions']:
        if r['policy'] not in policies:
            errors.append(f'markets.json {r["id"]}: policy は {" / ".join(policies)} のどれかにしてください')
            continue
        policies[r['policy']].append(r)
        if set(r['confirmed']) != REGION_CHECKS:
            errors.append(f'markets.json {r["id"]}: confirmed は {" / ".join(sorted(REGION_CHECKS))} の5つです')
        for k, v in r['confirmed'].items():
            date(v, f'markets.json {r["id"]} confirmed.{k}')
    for code, c in data['countries'].items():
        w = f'markets.json {code}'
        right = OWN_REGION.get(code) or ('eu' if code in EU else 'europe_other' if code in EUROPE_OTHER else 'other')
        if not re.fullmatch('[A-Z]{2}', code) or code in ('UK', 'EL', 'EU', 'JP'):
            errors.append(f'{w}: 使えない国コードです（英国は GB、ギリシャは GR。EUは国ごとに書きます）')
            continue
        if c['region'] != right:
            errors.append(f'{w}: region は {right} です（英国とスイスはEUに、オーストラリアは欧州に入れません）')
            continue
        done = [date(c[k], f'{w} {k}') for k in ('delivery', 'ordering', 'sales')]
        if regions[right]['policy'] != 'hold' and all(done) and c['tax_note'] and all(regions[right]['confirmed'].values()):
            open_countries[code] = c

def check_sale(p, w):
    url = p['sales_url']
    ind = p.get('indicative_price_usd')
    if ind is not None:
        if not isinstance(ind, str) or not re.fullmatch(r'[1-9]\d*\.\d{2}', ind):
            errors.append(f'{w}: indicative_price_usd は "12.00" のように、セントまで文字で書いてください')
        if not p['slug'] or p['status'] not in ('introducing', 'preparing'):
            errors.append(f'{w}: 参考価格は、商品ページがあり、まだ販売していない商品だけに付けられます（販売中・売り切れでは null にします）')
    if url['stripe'] and not isinstance(url['stripe'], dict):
        errors.append(f'{w}: sales_url の stripe は {{"国コード": "決済リンク"}} の形で書いてください')
        url['stripe'] = None
    if not all(re.fullmatch(r'https://buy\.stripe\.com/(?!test_)\w+', str(u)) for u in (url['stripe'] or {}).values()):
        errors.append(f'{w}: Stripeは本番の決済リンク（https://buy.stripe.com/…）だけを設定できます')
    if url['ebay'] and not re.match(r'https://www\.ebay\.[a-z.]+/itm/', url['ebay']):
        errors.append(f'{w}: eBayは出品ページのURL（https://www.ebay.…/itm/…）を設定してください')
    if p['status'] != 'on_sale':
        return
    need = {
        'condition': p['condition'], 'price': p['price'], 'currency': p['currency'], 'stock（1以上）': p['stock'],
        'ships_to': p['ships_to'], 'shipping_usd': p['shipping_usd'], 'taxes_usd': p['taxes_usd'], 'terms_url': p['terms_url'], 'sales_url': url['stripe'] or url['ebay'], 'slug': p['slug'],
        **{f'confirmed.{k}': v for k, v in p['confirmed'].items()},
    }
    missing = [k for k, v in need.items() if not v]
    if missing:
        errors.append(f'{w}: 「販売中」にするには次の項目が必要です: {", ".join(missing)}')
    if p['price'] and not re.fullmatch(r'\d+(\.\d{2})?', str(p['price'])):
        errors.append(f'{w}: price は "12.00" のように文字で書いてください')
    for k in ('shipping_usd', 'taxes_usd'):
        if set(p[k]) != set(p['ships_to']) or not all(re.fullmatch(r'\d+\.\d{2}', str(v)) for v in p[k].values()):
            errors.append(f'{w}: {k} には、ships_to のすべての国の額を {{"国コード": "0.00"}} の形で書いてください')
    closed = [c for c in p['ships_to'] if c not in open_countries]
    if closed:
        errors.append(f'{w}: 確認が終わっていない国、保留中の国には販売できません（{", ".join(closed)}）。markets.json を確認してください')
    if p['currency'] and p['currency'] != 'USD':
        errors.append(f'{w}: 送料と合計を計算するため、currency は USD にしてください')
    if url['stripe']:
        cap, links = p.get('stripe_payment_limit'), len(set(url['stripe'].values()))
        if type(cap) is not int or type(p['stock']) is not int or cap < 1 or cap * links > p['stock']:
            errors.append(f'{w}: 各決済リンクに設定した支払い回数の上限を、stripe_payment_limit に入れてください（1以上。上限×リンクの本数が stock 以下）')
        if not set(url['stripe']) <= set(p['ships_to']):
            errors.append(f'{w}: 決済リンクの国が ships_to にありません')
    if url['stripe'] and url['ebay']:
        if (p['stock'] or 0) < 2:
            errors.append(f'{w}: 在庫1点の商品をStripeとeBayの両方に出すことはできません（二重販売になります）')
        else:
            warnings.append(f'{w}: StripeとeBayの在庫は自動で連動しません。売れたら両方を手で更新してください')

def load_personal(data, images, items):
    """The owner's own collection: shown for reading only, so sales and price fields are refused."""
    allowed = {'slug', 'group', 'name', 'series_label', 'summary', 'photo', 'cut', 'same_design'}
    byid = {p['id']: p for p in items}
    seen = set()
    for x in data['items']:
        w = f'personal.json {x.get("slug", "?")}'
        if set(x) != allowed:
            errors.append(f'{w}: 使える項目は {" / ".join(sorted(allowed))} だけです（価格や販売の項目は書けません）')
            continue
        if x['slug'] in seen:
            errors.append(f'{w}: slug が重複しています')
        seen.add(x['slug'])
        if x['group'] not in [g['id'] for g in data['groups']]:
            errors.append(f'{w}: groups にない分類です（{x["group"]}）')
        if not re.fullmatch(r'personal-[a-z0-9-]+\.jpg', x['photo']) or not (images / x['photo']).is_file():
            errors.append(f'{w}: 写真が見つからないか、名前が personal-○○.jpg の形ではありません（{x["photo"]}）')
        if not re.fullmatch(r'personal-[a-z0-9-]+-cut\.webp', x['cut']) or not (images / x['cut']).is_file():
            errors.append(f'{w}: 切り抜き写真が見つからないか、名前が personal-○○-cut.webp の形ではありません（{x["cut"]}）')
        if x['same_design'] and not (byid.get(x['same_design']) or {}).get('slug'):
            errors.append(f'{w}: same_design の商品ページが見つかりません（{x["same_design"]}）')
    for x in data['items']:   # same design as one of the owner's own pieces: may be the very same object
        p = byid.get(x.get('same_design'))
        if p and (p.get('indicative_price_usd') or p['status'] == 'on_sale') and not date(p.get('separate_from_personal'), f'{p["id"]} separate_from_personal'):
            errors.append(f'{p["id"]}: 個人コレクションに同じデザインがあります。別の現物と確認した日を separate_from_personal に入れるまで、価格は付けられません')
    return data['items'] if data['publish'] else []

def load_stories(folder, images, ids):
    out = []
    for f in sorted(folder.glob('*.md')):
        m = re.match(r'---\n(.*?)\n---\n(.*)', f.read_text('utf-8'), re.S)
        if not m:
            errors.append(f'{f.name}: 先頭の --- で囲んだ部分がありません')
            continue
        s = {'slug': f.stem, 'sources': []}
        for line in m[1].splitlines():
            k, _, v = line.partition(':')
            if k == 'source':
                s['sources'].append([x.strip() for x in v.rsplit('|', 1)])
            elif k.strip():
                s[k.strip()] = v.strip()
        if s.get('publish') != 'yes':
            continue
        lacking = [k for k in ('title_en', 'title_jp', 'summary_en', 'summary_jp', 'published', 'photo') if not s.get(k)]
        body = re.split(r'<!-- (?:en|jp) -->', m[2])
        if lacking or len(body) != 3:
            errors.append(f'{f.name}: 不足している項目があります: {", ".join(lacking) or "<!-- en --> と <!-- jp --> の本文"}')
            continue
        if not (images / s['photo']).is_file():
            errors.append(f'{f.name}: 写真が見つかりません（{s["photo"]}）')
        for src in s['sources']:
            if len(src) != 2 or not src[1].startswith('http'):
                errors.append(f'{f.name}: source は「表示名 | URL」の形で書いてください')
        s['body'] = body[1], body[2]
        if s.get('ads') == 'yes' and (len(body[1].split()) < 100 or len(body[2].strip()) < 200):
            errors.append(f'{f.name}: 本文が短いため広告を付けられません（ads: yes は英語100語・日本語200字以上の記事だけ）')
        s['published'] = date(s['published'], f'{f.name} published')
        s['updated'] = date(s.get('updated'), f'{f.name} updated')
        if s['updated'] and s['published'] and s['updated'] < s['published']:
            errors.append(f'{f.name}: updated が published より前になっています')
        s['related'] = [x.strip() for x in s.get('related', '').split(',') if x.strip()]
        for x in s['related']:
            if x not in ids:
                errors.append(f'{f.name}: related の商品が見つかりません（{x}）')
        out.append(s)
    order = ['capsule-toys', 'mejirushi', 'character-charms']  # first three share a date: keep reading order
    out.sort(key=lambda s: (-(s['published'] or datetime.date.min).toordinal(), order.index(s['anchor']) if s.get('anchor') in order else -1))
    return out

def markdown(text):  # paragraphs, ## headings, - lists, **bold**, [links](url)
    def inline(s):
        s = esc(s)
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: link(html.unescape(m[2]), m[1]), s)
    out = []
    for b in re.split(r'\n\s*\n', text.strip()):
        if b.startswith('## '):
            out.append(f'<h2>{inline(b[3:])}</h2>')
        elif b.startswith('- '):
            out.append('<ul>' + ''.join(f'<li>{inline(x[2:])}</li>' for x in b.splitlines()) + '</ul>')
        else:
            out.append(f'<p>{inline(b)}</p>')
    return ''.join(out)


# ---------------------------------------------------------------- page parts
GA = '''<!-- Google tag (gtag.js): same property as the rest of the site, loaded only on the live domain -->
<script>
if(location.hostname==='skyfellow-initiative.com'){
  var g=document.createElement('script');g.async=true;g.src='https://www.googletagmanager.com/gtag/js?id=G-QJZBGP9JZZ';document.head.appendChild(g);
  window.dataLayer=window.dataLayer||[];
  function gtag(){dataLayer.push(arguments);}
  gtag('js',new Date());gtag('config','G-QJZBGP9JZZ');
}
</script>'''

def page(path, title, desc, main, image='og-collectibles.jpg', current='', has_new=False, body='', ads=False):
    up = '../' * path.count('/')
    ad_note = f'<p class="wrap tiny ad-note">{two("This page carries third-party ads. An ad may open in a new tab when you click, or appear over the page.", "このページには外部の広告があります。ページ内を押したときに新しいタブで開いたり、画面に重なって表示されたりする場合があります。")} {link(up + "../privacy.html", two("Privacy notice", "個人情報の取り扱い"))}</p>\n' if ads else ''
    ad_code = '<!-- Third-party ad script supplied by the site owner. Not for the home, contact or item pages. -->\n' + (Path(__file__).with_name('ad-script.txt')).read_text('utf-8') if ads else ''
    url = SITE + ('' if path == 'index.html' else path)
    nav = [('index.html#collection', 'Collection', 'コレクション', 'collection')]
    if has_new:
        nav.append(('index.html#new-arrivals', 'New arrivals', '新着', 'new'))
    nav += [('stories.html', 'Journal', '読み物', 'journal'), ('retailers.html', 'For retailers', 'お店の方へ', 'retailers')]
    navs = ''.join(f'<a href="{up}{h}"{" aria-current=page" if k == current else ""}>{two(e, j)}</a>' for h, e, j, k in nav)
    site = [('index.html', 'Skyfellow Home', 'Skyfellow ホーム'), ('index.html#business', 'Business Development', '事業開発'),
            ('classic-cars/index.html', 'Classic Cars (coming soon)', 'クラシックカー（準備中）'), ('insights.html', 'Insights', 'インサイト'),
            ('index.html#about', 'About', '私たちについて'), ('contact.html', 'Contact', 'お問い合わせ')]
    sites = ''.join(f'<a href="{up}../{h}">{two(e, j)}</a>' for h, e, j in site)
    return f'''<!DOCTYPE html>
<!-- Generated by _collectibles/build.py. Edit the files in _collectibles/, not this page. -->
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
<link rel="canonical" href="{url}" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:type" content="website" />
<meta property="og:url" content="{url}" />
<meta property="og:image" content="{SITE}images/{image}" />
{GA}
<link rel="stylesheet" href="{up}style.css" />
</head>
<body class="lang-en"{body}>
<a class="skip" href="#main">{two("Skip to content", "本文へ移動")}</a>
<div class="top"><div class="wrap"><a href="{up}../index.html">← Skyfellow<span class="wide"> Initiative</span></a><a href="{up}../index.html#business">{two("Business Development", "事業開発")}</a><a href="{up}../classic-cars/index.html">{two("Classic Cars (soon)", "クラシックカー（準備中）")}</a></div></div>
<header><div class="wrap">
<a class="brand" href="{up}index.html">Tiny Finds Japan<small>A Skyfellow Initiative project</small></a>
<nav class="hnav" aria-label="Tiny Finds Japan">{navs}</nav>
<div class="lang-tgl"><button type="button" class="lbtn act" data-l="en" aria-pressed="true" aria-label="English">EN</button><button type="button" class="lbtn" data-l="jp" aria-pressed="false" aria-label="日本語">JP</button></div>
</div></header>
<main id="main">
{ad_note}{main}
</main>
<footer><div class="wrap"><nav aria-label="Skyfellow Initiative">{sites}</nav>
<p>{two("Tiny Finds Japan is an independent project run by Skyfellow Initiative. It is not an official store of any toy maker or rights holder. Names and trademarks belong to their owners.", "Tiny Finds JapanはSkyfellow Initiativeが運営する独立した企画です。玩具メーカーや権利者の公式ストアではありません。名称と商標は各権利者に帰属します。")}</p></div></footer>
<script src="{up}site.js"></script>
{ad_code}</body>
</html>
'''

def photo(ph, up='', cut=False, attrs='loading="lazy"', name=None):
    f = ph['cut'] if cut and ph.get('cut') else ph['file']
    jp = f' data-jp="{esc(name)}の写真"' if name else ''
    return f'<img src="{up}images/{f}" alt="{esc(ph["alt"])}"{jp} {attrs} />'

def price(p):
    return f'{p["currency"]} ${p["price"]}'

def card(p, up='', dated=False):
    ph = p['photos'][0]
    pic = f'<div class="ph{" c-" + p["category"] if ph.get("cut") else ""}">{photo(ph, up, True, name=p["name"]["jp"])}</div>'
    tag = ''
    if p['status'] != 'introducing':
        s = STATUS[p['status']]
        tag = f'<p class="tag t-{p["status"]}">{two(s[0], s[1])}{" · " + two(esc(price(p)) + " + shipping", esc(price(p)) + "＋送料") if p["status"] == "on_sale" else ""}</p>'
    when = f'<p class="ser">{two("Arrived ", "入荷日 ")}{show_date(p["arrived"])}</p>' if dated else ''
    title = T(p['name'])
    if p['slug']:
        title = f'<a href="{up}items/{p["slug"]}.html">{title}</a>'
    label = f'<p class="ser">{T(p["series_label"])}</p>' if p['series_label'] else ''
    data = f' data-g="{p["category"]}"' if p['category'] else ''
    anchor = f' id="item-{p["old_anchor"]}"' if p.get('old_anchor') and not dated and not up else ''
    return f'<li class="item"{anchor}{data}>{pic}<h3>{title}</h3>{label}{when}<p>{T(p["summary"])}</p>{tag}</li>'

def story_card(s, up='', h='h3'):
    i = f' id="{s["anchor"]}"' if s.get('anchor') and not up else ''
    return f'''<article class="sc {s.get("color") or "blue"}"{i}><div class="pic"><img src="{up}images/{s["photo"]}" alt="" loading="lazy" /></div><div class="tx"><{h}><a href="{up}journal/{s["slug"]}.html">{two(esc(s["title_en"]), heading_jp(s["title_jp"]))}</a></{h}><p>{two(esc(s["summary_en"]), esc(s["summary_jp"]))}</p></div></article>'''


# ---------------------------------------------------------------- pages
def personal_section(personal):
    pick = [x for s in ('luma-spoon-charm', 'pikmin-ice', 'kuromi-little-devil', 'attention-cat-tuxedo') for x in personal if x['slug'] == s] or personal[:4]
    pics = ''.join(f'<a class="ph c-own" href="personal-collection.html#{x["slug"]}"><img src="images/{x["cut"]}" alt="{esc(x["name"]["en"])}" data-jp="{esc(x["name"]["jp"])}" loading="lazy" /></a>' for x in pick)
    return f'''<section class="sec" id="personal-collection"><div class="wrap two-col pc"><div><h2>{two("Personal Collection", "個人コレクション")}</h2>
<p>{two("Selected pieces from a personal collection, from a serious cat to a see-through Pikmin.", "真剣な顔の猫から透きとおるピクミンまで、個人のコレクションから選びました。")}</p>
<p class="tag">{two("Personal collection · Sale undecided", "個人コレクション／売却未定")}</p>
<a class="btn line" href="personal-collection.html">{two("See the personal collection", "個人コレクションを見る")}</a></div><div class="pc-pics">{pics}</div></div></section>''' if personal else ''

def personal_page(personal, groups_of, items, has_new):
    byid = {p['id']: p for p in items}
    def one(x):
        p = byid.get(x['same_design'])
        same = f'<p class="tiny">{link(f"items/{p["slug"]}.html", two("Same design in our main collection", "同じデザインの紹介ページ"))}</p>' if p else ''
        img = f'<img src="images/{x["cut"]}" alt="{esc(x["name"]["en"])}, {esc(x["series_label"]["en"])}. Open the unedited photo" data-jp="{esc(x["name"]["jp"])}。加工前の写真を開く" loading="lazy" />'
        ser = '' if x['series_label'] in [g['name'] for g in groups_of] else f'<p class="ser">{T(x["series_label"])}</p>'
        return f'<li class="item" id="{x["slug"]}"><a class="ph c-own" href="images/{x["photo"]}">{img}</a><h3>{T(x["name"])}</h3>{ser}<p>{T(x["summary"])}</p>{same}</li>'
    groups = ''
    shown = [(g, [x for x in personal if x['group'] == g['id']]) for g in groups_of]
    for g, mine in shown:
        if mine:
            groups += f'<section class="pc-g" id="{g["id"]}" aria-labelledby="g-{g["id"]}"><h2 id="g-{g["id"]}">{T(g["name"])}</h2><ul class="grid">{"".join(one(x) for x in mine)}</ul></section>'
    jump = ''.join(f'<li><a href="#{g["id"]}">{T(g["name"])}</a></li>' for g, mine in shown if mine)
    ask = contact('collector', 'Ask about this collection', 'このコレクションについて問い合わせる')
    main = f'''<div class="wrap"><p class="crumb"><a href="index.html">{two("← Tiny Finds Japan", "← Tiny Finds Japan トップ")}</a></p>
<div class="pc-top"><h1>{two("Personal Collection", "個人コレクション")}</h1>
<p class="lead">{two("Selected pieces from a personal collection.", "個人のコレクションから選んだチャームです。")}</p>
<p>{two(f"{len(personal)} small designs, mostly from Japanese capsule toy machines.", f"小さな{len(personal)}デザイン。多くは日本のカプセルトイです。")}</p>
<div class="pc-note"><p class="tag">{two("Personal collection · Sale undecided", "個人コレクション／売却未定")}</p>
<p>{two("We have not decided whether to sell them, so no prices are shown.", "売却は決まっていないため、価格は載せていません。")}</p></div></div>
<nav aria-labelledby="pc-jump"><p class="vh" id="pc-jump">{two("Jump to a series", "シリーズへ移動")}</p><ul class="pc-jump">{jump}</ul></nav>
{groups}
<div class="ask pc-ask"><h2>{two("Have a question about this collection?", "このコレクションが気になる方へ")}</h2>
<p>{two("Ask us about a character, a series or a photo. Sending a message does not reserve or buy a piece.", "キャラクターやシリーズ、写真について、お気軽にお尋ねください。お問い合わせだけで、予約や購入が成立することはありません。")}</p>{ask}</div>
<div class="fine"><p>{two("Photos: we removed the backgrounds and toned down the blue light. Colours may still differ from the actual item. Select a picture to see the photo before these changes.", "写真は、背景を取り除き、青い照明の映り込みを抑えています。色は実物と異なる場合があります。写真を選ぶと、加工前の写真が開きます。")}</p>
<p>{two("Names were matched to published product information. That does not confirm authenticity or condition.", "名称は、公開されている商品情報と照合したものです。真正性や状態を確認したものではありません。")}</p></div></div>'''
    return page('personal-collection.html', 'Personal Collection: Japanese character charms | Tiny Finds Japan',
                'Selected pieces from a personal collection of Japanese capsule toys and character charms, with photos and short notes.', main, image=personal[0]['photo'], current='', has_new=has_new)

def region_names(regions):
    en = [('the ' if r['name']['en'].startswith('United') else '') + esc(r['name']['en']) for r in regions]
    return ', '.join(en[:-1]) + ' and ' + en[-1] if len(en) > 1 else ''.join(en), '、'.join(esc(r['name']['jp']) for r in regions)

def destinations(selling):
    opened = {c['region'] for c in open_countries.values()}
    rows = ''
    for r in policies['priority']:
        state = two('Delivery available', '発送できます') if r['id'] in opened else two('Delivery and sales conditions being checked', '配送・販売条件を確認中')
        rows += f'<div><dt>{T(r["name"])}</dt><dd>{state}</dd></div>'
    for r in policies['hold']:
        rows += f'<div><dt>{T(r["name"])}</dt><dd>{two("Sales on hold for now. We are checking delivery, tax and product safety requirements.", "販売開始を当面保留しています。配送、税金、商品の安全などの条件を確認中です。")}</dd></div>'
    others = [c['name'] for c in open_countries.values() if c['region'] in [r['id'] for r in policies['individual']]]
    more = two('Delivery available: ' + ', '.join(esc(n['en']) for n in others) + '. ', '発送できる国：' + '、'.join(esc(n['jp']) for n in others) + '。') if others else ''
    rows += f'<div><dt>{two("Other countries and regions", "その他の国・地域")}</dt><dd>{more}{two("Checked case by case", "個別に確認します")}</dd></div>'
    en, jp = region_names(policies['priority'])
    lead = '' if opened else f'''<p>{two(f"We are looking into serving customers in {en}.", f"{jp}への販売を検討しています。")}</p>
<p>{two("Shipping, taxes, product requirements and availability are still being reviewed.", "送料、税金、商品に関する条件、在庫状況などは確認中です。")}</p>'''
    closed = '' if selling else f'<p><strong>{two("We are not accepting orders yet.", "現在、注文は受け付けていません。")}</strong></p>'
    hold = f'<p>{two("Orders to EU countries are on hold while we review the requirements.", "EU加盟国向けの販売は、必要な条件を確認するまで保留しています。")}</p>' if any(r['id'] == 'eu' for r in policies['hold']) else ''
    # Pre-sale wording: it disappears once something is on sale, so write new text then.
    bundle = '' if selling else f'''<h3>{two("Interested in more than one?", "気になる商品が2つ以上ある方へ")}</h3>
<p>{two("Small items can often travel together in one parcel, which may lower the shipping cost per item. We are not accepting orders yet, but you are welcome to tell us which items you like.", "小さな商品は、1つの荷物にまとめると、1点あたりの送料を抑えられることがあります。現在、注文は受け付けていませんが、気になる商品をお気軽にお知らせください。")}</p>
<p><a href="../contact.html?type=collector">{two("Tell us what you like", "気になる商品を知らせる")}</a></p>'''
    return f'''<section class="sec" id="destinations"><div class="wrap two-col"><div><h2>{two("Delivery by destination", "地域別の配送状況")}</h2>
{lead}{closed}{hold}
<p class="fine">{two("Prices are shown in US dollars only. We are not taking payments yet.", "価格は米ドルだけで表示しています。現在、お支払いは受け付けていません。")}</p>
{bundle}</div>
<dl class="facts">{rows}</dl></div></section>'''

def index_page(items, new, stories, personal=()):
    shown = [p for p in items if p['slug']]
    unknown = [p for p in items if not p['slug']]
    byslug = {p['slug']: p for p in shown}
    hero = [byslug[s]['photos'][0] for s in ('attention-cat-ginger', 'banzai-cat', 'sleepy-bulldog') if s in byslug]
    if len(hero) < 3:
        hero = [p['photos'][0] for p in shown if p['photos'][0].get('cut')][:3]
    used = [c for c in CATEGORIES if any(p['category'] == c[0] for p in shown)]
    buttons = ''.join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{two(e, j)}</button>'
                      for k, e, j in [('all', 'All', 'すべて')] + [c[:3] for c in used])
    selling = any(p['status'] == 'on_sale' for p in shown)
    status = '' if selling else f'<p class="status">{two("A first look at our collection. Sales and shipping details are still being prepared.", "コレクションを先行してご紹介しています。販売・配送については準備中です。")}</p>'
    if new:
        arrivals = f'''<section class="sec" id="new-arrivals"><div class="wrap"><h2>{two("New arrivals", "新着")}</h2><ul class="grid">{"".join(card(p, dated=True) for p in new)}</ul></div></section>'''
    else:
        arrivals = f'''<section class="soon" id="new-arrivals"><div class="wrap"><h2>{two("New arrivals", "新着")}</h2><p>{two("We are getting this section ready. Items will appear here once they have reached us and been checked.", "新着情報は準備中です。入荷して確認が済んだ商品から、こちらでご紹介します。")}</p></div></section>'''
    mystery = f'''<section class="sec un" id="unidentified"><div class="wrap">
<h2>{two("Still a mystery", "まだ分からないもの")}</h2>
<p class="intro">{two("We have not confirmed the details of these, so we describe only what we can see. If you recognise one, let us know.", "詳細を確認できていないものです。見た目だけを紹介しています。心当たりのある方は、ぜひお知らせください。")}</p>
<ul class="grid">{"".join(card(p) for p in unknown)}</ul></div></section>''' if unknown else ''
    main = f'''<div class="hero"><div class="wrap">
<div><h1>{two("Small treasures. Big stories.", nb("小さな宝物に、", "大きな物語。"))}</h1>
<p class="say">{two("Discover Japanese capsule toys, character charms and the stories behind them.", "日本のカプセルトイとキャラクターチャーム、その背景にある物語を紹介します。")}</p>
<div class="cta"><a class="btn" href="#collection">{two("Explore the collection", "コレクションを見る")}</a><a class="btn line" href="retailers.html">{two("For shops and retailers", "小売店・法人の方へ")}</a></div>
{status}</div>
<div class="stage">{"".join(f'<div>{photo(ph, cut=True, attrs="")}</div>' for ph in hero)}</div>
</div></div>

<section class="sec" id="collection"><div class="wrap">
<h2>{two("Explore the collection", "コレクションを見る")}</h2>
<p class="intro">{two("Every picture shows an item we photographed. Choose one for larger photos and the story behind it.", "どれも実物の写真です。選ぶと、大きな写真と解説をご覧いただけます。")}</p>
<div class="filters" role="group" aria-label="Filter by category">{buttons}</div>
<p class="count" aria-live="polite"><span id="count">{len(shown)}</span> {two("designs", "デザイン")}</p>
<ul class="grid" id="grid">
{chr(10).join(card(p) for p in shown)}
</ul>
<p class="fine">{two("Some pictures have the background removed. Colours are not corrected, and bluish light may make items look different in person.", "一部の写真は背景を取り除いています。色は補正していないため、青みのある照明の影響で実物と異なって見える場合があります。")}</p>
</div></section>

{arrivals}

{personal_section(personal)}

<section class="sec tint" id="stories"><div class="wrap">
<h2>{two("From the journal", "読み物")}</h2>
<p class="intro">{two("New to Japanese capsule toys? Start here.", "カプセルトイを初めて知る方は、こちらからどうぞ。")}</p>
<div class="scards">{chr(10).join(story_card(s) for s in stories[:3])}</div>
{"".join(f'<span id="{s["anchor"]}"></span>' for s in stories[3:] if s.get("anchor"))}<p class="more-link"><a href="stories.html">{two("See all stories", "すべての読み物を見る")}</a></p></div></section>

{mystery}

<div class="who">
<div id="collectors"><h2>{two("For collectors", "コレクターの方へ")}</h2>
<p class="big">{two("Spotted something you love, or have a question about it?", "気になるチャームや、聞いてみたいことはありますか？")}</p>
<p>{two("Send us the name of the item and what you would like to know.", "商品名と、知りたいことをお送りください。")}</p>{contact("collector", "Ask a question", "問い合わせる")}</div>
<div id="shops"><h2>{two("For shops and retailers", "小売店・法人の方へ")}</h2>
<p class="big">{two("Interested in Japanese capsule toys for your shop? Tell us what you are looking for.", "お店で日本のカプセルトイを扱ってみませんか。お探しの商品をお聞かせください。")}</p>
<p>{two("See what we are introducing, how to get in touch, and what is happening in Japan’s capsule toy market.", "ご紹介しているジャンル、お問い合わせの方法、日本のカプセルトイ市場の動きをまとめました。")}</p><a class="btn" href="retailers.html">{two("Information for retailers", "法人向けのご案内を見る")}</a></div>
</div>

{destinations(selling)}

<section class="sec about" id="about"><div class="wrap">
<h2>{two("About this project", "この企画について")}</h2>
<p>{two("Tiny Finds Japan is the working title of a Skyfellow Initiative project that introduces small Japanese collectibles to people outside Japan.", "Tiny Finds Japan（仮称）は、日本の小さなコレクションアイテムを海外の方に紹介する、Skyfellow Initiativeの企画です。")}</p>
<p>{two("It is not affiliated with, sponsored by or endorsed by any toy maker, publisher, studio or rights holder. GASHAPON is a registered trademark of Bandai Co., Ltd.", "玩具メーカー、出版社、制作会社、権利者との提携・協賛・公認関係はありません。「ガシャポン」は株式会社バンダイの登録商標です。")}</p>
</div></section>'''
    return page('index.html', 'Tiny Finds Japan | Japanese capsule toys and character charms',
                'See real photos of Japanese capsule toys and character charms, and read the stories behind them. A first look from Skyfellow Initiative.',
                main, current='', has_new=bool(new))

def buy_box(p):
    if p['status'] == 'on_sale':
        url, btn = p['sales_url'], ''
        for c, u in (url['stripe'] or {}).items():
            n = open_countries[c]['name']
            btn += link(u, two(f'Buy now: {esc(n["en"])}', f'購入する（{esc(n["jp"])}）'), 'btn')
        if url['ebay']:
            btn += link(url['ebay'], two('View on eBay', 'eBayで見る'), 'btn line')
        rows = ''
        for c in p['ships_to']:
            v, t, total = p['shipping_usd'][c], p['taxes_usd'][c], sum(Decimal(x) for x in (p['price'], p['shipping_usd'][c], p['taxes_usd'][c]))
            rows += f'<div><dt>{T(open_countries[c]["name"])}</dt><dd>{two(f"Total USD ${total:.2f}", f"合計 {total:.2f}米ドル")}<br />{two(f"Shipping ${v}, taxes and charges ${t}", f"送料 {v}ドル、税金など {t}ドルを含む")}<br />{T(open_countries[c]["tax_note"])}</dd></div>'
        return f'''<div class="ask"><p class="price">{esc(price(p))}</p>
<p>{two(f"Condition: {esc(p['condition']['en'])}", f"状態：{esc(p['condition']['jp'])}")}</p>
<dl class="facts">{rows}</dl>
<p>{link(p["terms_url"], two("Shipping and returns", "配送・返品について"))} · {link(p["seller_info_url"], two("Seller information", "販売者情報"))}</p>
<div class="cta">{btn}</div></div>'''
    s = STATUS[p['status']]
    guide = ''
    if p.get('indicative_price_usd'):
        n, places = esc(p['indicative_price_usd']), region_names(policies['priority'])
        guide = f'''<p class="price">{two(f"Indicative price: USD&nbsp;${n}", f"参考価格：{n.removesuffix('.00')}米ドル")}</p>
<p>{two("Shipping, taxes and availability to be confirmed.", "送料、税金、在庫状況は確認中です。")}</p>
<p class="tiny">{two("An estimate for one item, not an offer to sell. Shipping is not included, and we expect the buyer to pay it. Taxes and import duties are not included either; how they will be handled is still being checked.", "1個あたりの目安で、販売のご案内ではありません。送料は含まず、購入される方のご負担となる予定です。税金と関税も含みません。その扱いは確認中です。")}</p>
<p>{two(f"Delivery and sales conditions are being checked for {places[0]}.", f"{places[1]}への配送・販売条件を確認中です。") + " " if not open_countries else ""}{two("Sales to EU countries are on hold.", "EU加盟国向けの販売は保留しています。") + " " if any(r["id"] == "eu" for r in policies["hold"]) else ""}<a href="../index.html#destinations">{two("Status by destination", "地域別の状況")}</a></p>
'''
    return f'''<div class="ask">{guide}<p><strong>{two(s[2], s[3])}</strong></p>
<p>{two("Have a question about it? The item name will be filled in for you.", "気になることがあれば、お問い合わせください。商品名は自動で入力されます。")}</p>{contact("collector", "Ask about this item", "この商品について問い合わせる", "../", p["slug"])}</div>'''

def item_page(p, items, stories, series, has_new):
    e, j = p['name']['en'], p['name']['jp']
    shots = p['photos']
    thumbs = ''
    if len(shots) > 1:
        thumbs = '<div class="thumbs">' + ''.join(
            f'<button type="button" class="th" aria-pressed="{"true" if i == 0 else "false"}" aria-label="Photo {i + 1} / {len(shots)}">{photo(ph, "../", attrs="", name=j)}</button>'
            for i, ph in enumerate(shots)) + f'<span>{two(f"{len(shots)} photos of this design", f"このデザインの写真{len(shots)}枚")}</span></div>'
    line = ''
    if p['series']:
        s = series[p['series']]
        rows = [(two('Series', 'シリーズ'), T(s['line'])), (two('Maker', 'メーカー'), T(s['maker']))]
        if s['designs']:
            rows.append((two('Designs in the series', '種類数'), two(s['designs'], f'全{s["designs"]}種')))
        rows.append((two('Released in Japan', '日本での発売'), T(s['released_in_japan'])))
        if s['maker_age_guidance']:
            rows.append((two('Maker’s age guidance', 'メーカーの対象年齢'), two(f'{s["maker_age_guidance"]} and over', f'{s["maker_age_guidance"]}才以上')))
        line = f'''<section class="sec tint"><div class="wrap two-col"><div><h2>{two("About the series", "シリーズについて")}</h2>
<p>{two("This comes from the maker’s own page and describes the series, not the item in our photo. English series names are our translation.", "メーカーのページに基づく、シリーズ全体の情報です。写真の実物について保証するものではありません。")}</p>
<p>{link(s["maker_url"], two("See the maker’s page (Japanese)", "メーカーのページを見る"))}</p></div>
<dl class="facts">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)}</dl></div></section>'''
    same = [q for q in items if q['slug'] and q is not p and q['series'] and q['series'] == p['series']]
    more = same + [q for q in items if q['slug'] and q is not p and q not in same and q['category'] == p['category']]
    more = f'''<section class="sec"><div class="wrap"><h2>{two("You may also like", "ほかの商品")}</h2><ul class="grid">{"".join(card(q, "../") for q in more[:4])}</ul></div></section>''' if more else ''
    reads = [s for s in stories if p['id'] in s['related']]
    reads = f'''<section class="sec tint"><div class="wrap"><h2>{two("Read more", "関連する読み物")}</h2><div class="scards">{"".join(story_card(s, "../") for s in reads[:3])}</div></div></section>''' if reads else ''
    main = f'''<div class="wrap"><p class="crumb"><a href="../index.html#collection">{two("← Back to the collection", "← コレクションに戻る")}</a></p>
<div class="detail"><div class="d-pic"><div class="d-main">{photo(shots[0], "../", attrs="", name=j)}</div>{thumbs}
<p class="tiny">{two("Photographed under bluish light. Colours are not corrected and may differ from the actual item.", "青みのある照明で撮影しています。色は補正しておらず、実物と異なる場合があります。")}</p></div>
<div class="d-txt"><p class="ser">{T(p["series_label"])}</p><h1>{T(p["name"])}</h1><p class="alt-name">{two(f'<span lang="ja">{esc(j)}</span>', esc(e))}</p>
<p class="lead">{T(p["summary"])}</p>{"".join(f"<p>{T(d)}</p>" for d in p["detail"])}
{buy_box(p)}
<p class="tiny">{two("We matched the name to published product information. That does not confirm authenticity or condition.", "名称は、公開されている商品情報と照合したものです。真正性や状態を確認したものではありません。")}</p></div></div></div>
{line}
{reads if line == "" else reads.replace("sec tint", "sec")}
{more}'''
    desc = f'{p["summary"]["en"]} See photos and the story behind this {p["series_label"]["en"]} charm from Japan.'
    return page(f'items/{p["slug"]}.html', f'{e}, {p["series_label"]["en"]} | Tiny Finds Japan', desc, main, image=shots[0]['file'], current='collection', has_new=has_new)

def journal_page(stories, has_new):
    main = f'''<section class="sec"><div class="wrap"><h1>{two("Journal", "読み物")}</h1>
<p class="intro">{two("Short reads about Japanese capsule toys and charms.", "日本のカプセルトイとチャームについての、短い読み物です。")}</p>
<div class="scards">{chr(10).join(story_card(s, h='h2') for s in stories)}</div></div></section>'''
    return page('stories.html', 'Journal: stories about Japanese capsule toys | Tiny Finds Japan',
                'Short reads about Japanese capsule toys, mejirushi accessories and character charms.', main, current='journal', has_new=has_new)

def story_page(s, items, stories, has_new):
    rel = [p for p in items if p['id'] in s['related'] and p['slug']]
    src = ''.join(f'<li>{link(u, esc(n))}</li>' for n, u in s['sources'])
    updated = f' · {two("Updated ", "更新 ")}{show_date(s["updated"])}' if s['updated'] else ''
    others = [x for x in stories if x is not s][:2]
    main = f'''<article class="wrap read"><p class="crumb"><a href="../stories.html">{two("← Journal", "← 読み物一覧")}</a></p>
<h1>{two(esc(s["title_en"]), heading_jp(s["title_jp"]))}</h1><p class="lead">{two(esc(s["summary_en"]), esc(s["summary_jp"]))}</p>
<p class="tiny">{two("Published ", "公開 ")}{show_date(s["published"])}{updated}</p>
<div class="pic {s.get("color") or "blue"}"><img src="../images/{s["photo"]}" alt="" /></div>
<div class="body"><div class="en">{markdown(s["body"][0])}</div><div class="jp" lang="ja">{markdown(s["body"][1])}</div></div>
{f'<h2 class="src-h">{two("Sources", "参考")}</h2><ul class="src">{src}</ul>' if src else ""}</article>
{f'<section class="sec"><div class="wrap"><h2>{two("In this story", "この記事に登場する商品")}</h2><ul class="grid">{"".join(card(p, "../") for p in rel[:4])}</ul></div></section>' if rel else ""}
{f'<section class="sec tint"><div class="wrap"><h2>{two("Keep reading", "ほかの読み物")}</h2><div class="scards">{"".join(story_card(x, "../") for x in others)}</div></div></section>' if others else ""}'''
    image = s['photo'].replace('-cut.webp', '.jpg')
    return page(f'journal/{s["slug"]}.html', f'{s["title_en"]} | Tiny Finds Japan', s['body'][0].strip().split('. ')[0].strip() + '.', main, image=image, current='journal', has_new=has_new, ads=s.get('ads') == 'yes')

KIND = {'fact': ('Survey', '調査結果'), 'report': ('Published source', '公表資料'), 'view': ('Our view', '私たちの見方'), 'open': ('Not confirmed', '未確認')}

def rows(items):
    return '<ul class="rows">' + ''.join(f'<li><span class="k k-{x["kind"]}">{two(*KIND[x["kind"]])}</span><p>{T(x["text"])}</p></li>' for x in items) + '</ul>'

def yen(v):  # v is in units of 100 million yen (億円)
    return two(f'¥{v / 10:g} billion', f'{v:,}億円')

def usd(v, rate):
    m = round(v * 100 / rate)  # million US dollars
    jp = (f'{m // 100}億' if m >= 100 else '') + (f'{m % 100 * 100:,}万' if m % 100 else '')
    return two(f'US${m:,} million', f'{jp}ドル')

def fx_line(fx):
    d = date(fx['date'], 'market.json fx.date')
    return f"""{two("US dollar amounts are reference conversions, with US$1 = ¥" + f"{fx['jpy_per_usd']:g}" + " used for every year. They do not show the market’s actual dollar value in each year. ", f"米ドルは参考換算です。すべての年を1ドル＝{fx['jpy_per_usd']:g}円で計算しており、各年の実際の為替レートによる市場規模ではありません。")}{T(fx["note"])}{two(", ", "、")}{show_date(d)}{two(". ", "。")}{link(fx["url"], two("Rate source", "レートの出典"))}"""

def survey(y):
    return two(f'{y} survey', f'{y}年度調査')

def multiple(m):
    return f"{m['series'][-1]['jpy_100m'] / m['series'][0]['jpy_100m']:.1f}"

def check_series(m):
    last = None
    for x in m['series']:
        date(x['released'], f"market.json {x['year']} released")
        if last:
            if x['year'] != last['year'] + 1:
                errors.append(f"market.json: {last['year']}年度の次が{x['year']}年度です。抜けた年を推測で埋めず、連続する年だけを載せてください")
            g = round((x['jpy_100m'] / last['jpy_100m'] - 1) * 100, 1)
            if g != x['change']:
                errors.append(f"market.json: {x['year']}年度の増加率が計算と合いません（計算 {g}％、change {x['change']}％）")
        last = x

def chart(m):
    rate, s = m['fx']['jpy_per_usd'], m['series']
    top = -(-max(x['jpy_100m'] for x in s) // 500) * 500  # the axis always starts at zero
    steps = range(top, -1, -500)
    ticks = ''.join(f'<span style="bottom:{t / top * 100:.4g}%">{two(f"{t / 10:g}", f"{t:,}")}</span>' for t in steps)
    lines = ''.join(f'<i style="bottom:{t / top * 100:.4g}%"></i>' for t in steps)
    cols = ''.join(f'<div class="col"><strong>{two(f"{x["jpy_100m"] / 10:g}", f"{x["jpy_100m"]:,}")}</strong><div class="fill" style="height:{x["jpy_100m"] / top * 100:.2f}%"></div></div>' for x in s)
    names = ''.join(f'<div><b>{two(x["year"], f"{x["year"]}年度")}</b><span>{two(f"US$<wbr>{x["jpy_100m"] * 100 / rate:,.0f}m", f"{x["jpy_100m"] / rate:.2f}億<wbr>ドル")}</span></div>' for x in s)
    return f"""<figure class="chart"><figcaption><strong>{two("Capsule toy market in Japan, estimated", "日本国内のカプセルトイ市場（推計）")}</strong><span>{two("¥ billion, approximate. US dollars below each year are for reference.", "単位：億円（概数）。年度の下は米ドルの参考換算です。")}</span></figcaption>
<div class="cols" aria-hidden="true"><div class="y">{ticks}</div><div class="plot">{lines}{cols}</div><div class="x">{names}</div></div>
<p class="tiny">{T(m["scope"])} {two("Source: Japan Capsule Toy Association, surveys for " + f"{s[0]['year']} to {s[-1]['year']}" + " (links in the table).", f"出典：日本カプセルトイ協会、{s[0]['year']}〜{s[-1]['year']}年度の調査（リンクは表にあります）。")}</p>
<p class="tiny">{fx_line(m["fx"])}</p></figure>"""

def market_table(m):
    rate = m['fx']['jpy_per_usd']
    body = ''
    for x in m['series']:
        d = date(x['released'], 'market.json released')
        change = f'+{x["change"]}%' if x['change'] is not None else two('First survey shown', '掲載の最初の年')
        body += f'<tr><th scope="row">{survey(x["year"])}</th><td>{yen(x["jpy_100m"])}</td><td>{usd(x["jpy_100m"], rate)}</td><td>{change}</td><td>{x["makers"]}</td><td>{link(x["url"], show_date(d))}</td></tr>'
    return f"""<div class="tbl" tabindex="0" role="region" aria-label="Market figures"><table><caption>{two("The same figures as a table (all approximate)", "同じ数字の表（いずれも概数）")}</caption>
<thead><tr><th scope="col">{two("Survey", "調査")}</th><th scope="col">{two("Japanese yen", "日本円")}</th><th scope="col">{two("US dollars, for reference", "米ドル（参考換算）")}</th><th scope="col">{two("Change in yen", "前年度からの増減（円）")}</th><th scope="col">{two("Makers that replied", "回答メーカー数")}</th><th scope="col">{two("Source, release date", "出典（発表日）")}</th></tr></thead>
<tbody>{body}</tbody></table></div>"""

def compare(m):
    return f'<h3>{two("When comparing the years", "比べるときの注意")}</h3><ul class="pts">' + ''.join(f'<li>{T(x)}</li>' for x in m['compare']) + '</ul>'

def retailers_page(items, m, has_new):
    genres = ''
    for k, e, j, le, lj in CATEGORIES:
        first = next((p for p in items if p['category'] == k and p['slug']), None)
        if first:
            ph = first['photos'][0]
            genres += f'''<li class="item"><div class="ph{" c-" + k if ph.get("cut") else ""}">{photo(ph, cut=True, name=first["name"]["jp"])}</div><h3><a href="index.html?category={k}#collection">{two(e, j)}</a></h3><p>{two(le, lj)}</p></li>'''
    ask = contact('retailer', 'Contact us about your shop', '店舗・法人のお問い合わせ')
    main = f'''<div class="p-hero"><div class="wrap"><h1>{two("Japanese capsule toys for international retailers", nb("海外の店舗の方へ、", "日本のカプセルトイの", "ご案内。"))}</h1>
<p class="say">{two("We introduce small Japanese collectibles to anime, hobby and gift shops outside Japan. Tell us about your shop and what your customers enjoy.", "日本の小さなコレクションアイテムを、海外のアニメショップ、ホビーショップ、ギフトショップの方にご紹介しています。お店のことや、お客様の好みをお聞かせください。")}</p>
<div class="cta">{ask}<a class="btn line" href="#market">{two("See the market preview", "市場レポートの要点を見る")}</a></div>
<p class="now"><strong>{two("We are not taking orders yet.", "現在、ご注文は承っていません。")}</strong> {two("We are exploring how items could be supplied. Supply, wholesale terms, prices, quantities and shipping countries are not decided.", "供給の方法を検討している段階です。供給の可否、卸売条件、価格、数量、発送できる国は決まっていません。")}</p></div></div>

<section class="sec"><div class="wrap two-col"><div><h2>{two("Who we would like to hear from", "ご相談いただきたい方")}</h2>
<ul class="pts"><li>{two("Anime and character shops", "アニメ・キャラクターショップ")}</li><li>{two("Hobby, model and collectible shops", "ホビー、模型、コレクション商品の店舗")}</li><li>{two("Gift, stationery and design shops", "ギフト、文具、雑貨の店舗")}</li></ul></div>
<div><h2>{two("What you can ask us", "ご相談いただけること")}</h2>
<ul class="pts"><li>{two("Which kinds of capsule toys might suit your customers", "お客様に合いそうなカプセルトイの種類")}</li><li>{two("The background of a series or character", "シリーズやキャラクターの背景")}</li><li>{two("Items you are looking for, so that we can look into them", "お探しの商品（調べられるかどうかを確認します）")}</li></ul></div></div></section>

<section class="sec tint"><div class="wrap"><h2>{two("Genres in our collection", "ご紹介しているジャンル")}</h2>
<p class="intro">{two("Examples of items we have photographed. This is not a stock list.", "実物を撮影した商品の一例です。在庫の一覧ではありません。")}</p><ul class="grid">{genres}</ul></div></section>

<section class="sec"><div class="wrap two-col"><div><h2>{two("Checked for each request", "ご相談ごとに確認すること")}</h2>
<p>{two("Every shop and country is different, so we look at these points one by one. We cannot promise the result in advance.", "お店や国によって条件が異なるため、一つずつ確認します。事前に結果をお約束することはできません。")}</p></div>
<dl class="facts"><div><dt>{two("Supply", "供給")}</dt><dd>{two("Whether an item can be sourced, and in what quantity", "商品を調達できるか、どのくらいの数量か")}</dd></div><div><dt>{two("Terms", "取引条件")}</dt><dd>{two("Price, payment and minimum order", "価格、お支払い、最低数量")}</dd></div><div><dt>{two("Delivery", "配送")}</dt><dd>{two("Shipping country, cost, import duty and tax", "発送先の国、送料、輸入時の関税・税金")}</dd></div><div><dt>{two("Rules and rights", "規制と権利")}</dt><dd>{two("Toy safety, labelling and permission to sell branded goods", "玩具の安全基準、表示、ブランド商品の販売に必要な権利")}</dd></div></dl></div></section>

<section class="sec tint" id="market"><div class="wrap"><p class="ser">{two("Market preview", "市場レポートの要点")}</p><h2>{two(f"Japan’s capsule toy market: about {multiple(m)} times larger in the published figures, {m['series'][0]['year']} to {m['series'][-1]['year']}", nb("日本のカプセルトイ市場、", f"{m['series'][0]['year']}〜{m['series'][-1]['year']}年度の", f"公表値で約{multiple(m)}倍"))}</h2>
<div class="fig">{chart(m)}<div>{rows(m["summary"])}<p class="more-link"><a href="market-report.html">{two("Read the market report", "市場レポートを読む")}</a></p></div></div>{market_table(m)}<div class="cmp">{compare(m)}</div></div></section>

<section class="sec p-end"><div class="wrap"><h2>{two("Tell us about your shop", "お店のことをお聞かせください")}</h2>
<p class="intro">{two("Your country, the kind of shop you run and the products you have in mind are enough to start.", "国、お店の種類、気になっている商品をお知らせください。")}</p>{ask}</div></section>'''
    return page('retailers.html', 'Japanese capsule toys for international retailers | Tiny Finds Japan',
                'For anime, hobby and gift shops outside Japan: the capsule toy genres we introduce, what we check for each request, and a sourced preview of Japan’s capsule toy market.', main, current='retailers', has_new=has_new, body=' data-look="pro"')

def report_page(m, has_new):
    pub, upd = date(m['published'], 'market.json published'), date(m['updated'], 'market.json updated')
    chk = date(m['sources_checked'], 'market.json sources_checked')
    check_series(m)
    if pub and upd and upd < pub:
        errors.append('market.json: updated が published より前になっています')
    toc = [('summary', 'Executive summary', '要約'), ('size', 'Market size', '市場規模')] + [(x['id'], x['title']['en'], x['title']['jp']) for x in m['sections']] + [('limits', 'Limitations', 'ご利用にあたって'), ('sources', 'Methodology and sources', '調査方法と出典')]
    secs = ''.join(f'<section id="{x["id"]}"><h2>{T(x["title"])}</h2>{rows(x["rows"])}</section>' for x in m['sections'])
    main = f'''<div class="p-hero"><div class="wrap"><p class="crumb"><a href="retailers.html">{two("← For retailers", "← お店の方へ")}</a></p>
<h1>{two("Japan’s capsule toy market: a short guide for international retailers", nb("日本のカプセルトイ市場", "海外の小売店向けガイド"))}</h1>
<p class="say">{two("What the latest Japanese survey says, how we read it, and what to check before you buy.", "日本の最新調査の内容、私たちの見方、仕入れの前に確認したいことをまとめました。")}</p>
<p class="tiny">{two("Skyfellow Initiative", "Skyfellow Initiative")} · {two("Published ", "公開 ")}{show_date(pub)}{f' · {two("Updated ", "更新 ")}{show_date(upd)}' if upd else ''} · {two("Sources checked ", "出典の確認 ")}{show_date(chk)}</p></div></div>
<div class="wrap rep"><nav class="toc" aria-label="Contents">{"".join(f'<a href="#{i}">{two(e, j)}</a>' for i, e, j in toc)}</nav>
<article>
<p class="key">{two("Each point is marked so you can tell survey results from our own reading.", "調査で確認できた内容と、私たちの見方を区別して記載しています。")}</p>
<section id="summary"><h2>{two("Executive summary", "要約")}</h2>{rows(m["summary"])}</section>
<section id="size"><h2>{two("Market size", "市場規模")}</h2><p>{two(f"Across the four published figures, the association’s estimate for {m['series'][-1]['year']} is about {multiple(m)} times the one for {m['series'][0]['year']}.", f"4年分の公表値を比べると、{m['series'][-1]['year']}年度の推計は{m['series'][0]['year']}年度の約{multiple(m)}倍です。")}</p>{chart(m)}{market_table(m)}{compare(m)}</section>
{secs}
<section id="limits"><h2>{two("Limitations", "ご利用にあたって")}</h2><ul class="pts">{"".join(f"<li>{T(x)}</li>" for x in m["limits"])}</ul></section>
<section id="sources"><h2>{two("Methodology and sources", "調査方法と出典")}</h2>
<dl class="facts">{"".join(f"<div><dt>{T(x['name'])}</dt><dd>{T(x['text'])}</dd></div>" for x in m["definition"])}
<div><dt>{two("Dollar conversion", "ドル換算")}</dt><dd>{two(f"Yen amount ÷ {m['fx']['jpy_per_usd']:g}, rounded to the nearest US$1 million", f"円の金額÷{m['fx']['jpy_per_usd']:g}（100万ドル未満を四捨五入）")}</dd></div></dl>
<ul class="src">{"".join(f'<li>{link(x["url"], two(f"Japan Capsule Toy Association, {x["year"]} Capsule Toy Market Survey (Japanese)", f"日本カプセルトイ協会「カプセルトイ市場動向調査」{x["year"]}年度 結果報告"))}</li>' for x in m["series"])}{"".join(f'<li><span class="en">{link(x["url_en"], esc(x["label"]["en"]))}</span><span class="jp" lang="ja">{link(x["url_jp"], esc(x["label"]["jp"]))}</span></li>' for x in m["other_sources"])}<li>{link(m["fx"]["url"], two("Bank of Japan, Foreign Exchange Rates (Daily)", "日本銀行「外国為替市況（日次）」"))}</li></ul>
<p class="tiny">{two("Points marked “Survey” come from the association’s releases and those marked “Published source” from the company report above, summarised in our own words. Neither has reviewed or endorsed this report.", "「調査結果」は協会の発表資料を、「公表資料」は上記の企業レポートをもとに要約したものです。本レポートは、いずれの監修や推薦も受けていません。")}</p></section>
<div class="ask"><p><strong>{two("Thinking about capsule toys for your shop?", "お店での取り扱いを検討されていますか？")}</strong></p><p>{two("Tell us what you have in mind. We are not taking orders yet.", "お考えのことをお聞かせください。現在、ご注文は承っていません。")}</p>{contact("retailer", "Contact us about your shop", "店舗・法人のお問い合わせ")}</div>
</article></div>'''
    return page('market-report.html', 'Japan’s capsule toy market: a guide for retailers | Tiny Finds Japan',
                'A short, sourced guide to Japan’s capsule toy market for shops outside Japan: market size in yen and dollars, retail trends, and what to check before buying.', main, current='retailers', has_new=has_new, body=' data-look="pro"', ads=m.get('ads') is True)


# ---------------------------------------------------------------- main
def main():
    a = argparse.ArgumentParser()
    a.add_argument('--check', action='store_true', help='check the data only')
    a.add_argument('--data', type=Path, default=HERE, help=argparse.SUPPRESS)   # for testing
    a.add_argument('--out', type=Path, default=HERE.parent / 'collectibles', help=argparse.SUPPRESS)
    a = a.parse_args()
    images = HERE.parent / 'collectibles' / 'images'
    texts = {n: (a.data / n).read_text('utf-8') for n in ('products.json', 'market.json', 'personal.json', 'markets.json')}
    for n, t in texts.items():
        if re.search(r'\b(sk|rk|pk)_(live|test)_|whsec_', t):
            sys.exit(f'中止: {n} にStripeのキーらしき文字列があります。削除し、Stripeの管理画面でキーを無効にしてください。')
    try:
        data, market, own, markets = (json.loads(texts[n]) for n in ('products.json', 'market.json', 'personal.json', 'markets.json'))
    except json.JSONDecodeError as e:
        sys.exit(f'中止: JSONの書き方に誤りがあります（{e}）')
    load_markets(markets)
    items = load_products(data, images)
    check_ready(data)
    for p in items:
        p['seller_info_url'] = data['sales_ready'].get('seller_info_url')
    personal = load_personal(own, images, items)
    stories = load_stories(a.data / 'journal', images, {p['id'] for p in data['products']})
    if not errors:
        new = sorted((p for p in items if p['arrived'] and p['slug'] and p['status'] != 'sold_out'), key=lambda p: p['arrived'], reverse=True)[:8]
        n = bool(new)
        pages = {'index.html': index_page(items, new, stories, personal), 'stories.html': journal_page(stories, n), 'retailers.html': retailers_page(items, market, n), 'market-report.html': report_page(market, n)}
        if personal:
            pages['personal-collection.html'] = personal_page(personal, own['groups'], items, n)
        listed = [{'id': p['id'], 'slug': p['slug'], 'en': p['name']['en'], 'jp': p['name']['jp']} for p in items if p['slug']]
        pages['items-data.js'] = '// Generated by _collectibles/build.py: item names for the contact form\nwindow.TFJ_ITEMS = ' + json.dumps(listed, ensure_ascii=False, indent=1) + ';\n'
        pages.update({f'items/{p["slug"]}.html': item_page(p, items, stories, data['series'], n) for p in items if p['slug']})
        pages.update({f'journal/{s["slug"]}.html': story_page(s, items, stories, n) for s in stories})
    for w in warnings:
        print('注意:', w)
    if errors:
        print('ページは書き換えていません。次の点を直してください。')
        for e in errors:
            print(' -', e)
        sys.exit(1)
    if a.check:
        print(f'問題ありません（{len(pages)}ファイル）')
        return
    changed = 0
    for path, text in pages.items():
        f = a.out / path
        f.parent.mkdir(parents=True, exist_ok=True)
        if not f.is_file() or f.read_text('utf-8') != text:
            f.write_text(text, 'utf-8')
            changed += 1
    for d in ('items', 'journal'):
        for f in (a.out / d).glob('*.html'):
            if f'{d}/{f.name}' not in pages:
                print(f'注意: {d}/{f.name} は非公開になりましたが、ファイルが残っています。不要なら削除してください')
    print(f'{len(pages)}ファイルを確認し、{changed}ファイルを更新しました')

if __name__ == '__main__':
    main()
