#!/usr/bin/env python3
"""Builds the Tiny Finds Japan pages in collectibles/ from the files in this folder.

  python3 _collectibles/build.py            check the data, then write the pages
  python3 _collectibles/build.py --check    check the data only

Uses the Python standard library only. How to update the content: see ADMIN.md.
"""
import argparse, datetime, html, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = 'https://skyfellow-initiative.com/collectibles/'
FORM_EN = 'https://docs.google.com/forms/d/e/1FAIpQLSeTvJIHD_VzCS0k62BAvbBZLiiRW53IRxG9vadKLNTo1fCPhw/viewform?usp=header'
FORM_JP = 'https://docs.google.com/forms/d/e/1FAIpQLScNIMPz_OXVuIODatJYVQcRsLdIjaANQI_PssBytsn-0CDx2g/viewform?usp=publish-editor'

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

def form(cls=''):
    return (link(FORM_EN, 'Open the contact form', f'btn {cls} en') +
            link(FORM_JP, 'お問い合わせフォームを開く', f'btn {cls} jp'))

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

def check_sale(p, w):
    url = p['sales_url']
    if url['stripe'] and not re.match(r'https://buy\.stripe\.com/(?!test_)\w+', url['stripe']):
        errors.append(f'{w}: Stripeは本番の決済リンク（https://buy.stripe.com/…）だけを設定できます')
    if url['ebay'] and not re.match(r'https://www\.ebay\.[a-z.]+/itm/', url['ebay']):
        errors.append(f'{w}: eBayは出品ページのURL（https://www.ebay.…/itm/…）を設定してください')
    if p['status'] != 'on_sale':
        return
    need = {
        'condition': p['condition'], 'price': p['price'], 'currency': p['currency'], 'stock（1以上）': p['stock'],
        'ships_to': p['ships_to'], 'terms_url': p['terms_url'], 'sales_url': url['stripe'] or url['ebay'], 'slug': p['slug'],
        **{f'confirmed.{k}': v for k, v in p['confirmed'].items()},
    }
    missing = [k for k, v in need.items() if not v]
    if missing:
        errors.append(f'{w}: 「販売中」にするには次の項目が必要です: {", ".join(missing)}')
    if p['price'] and not re.fullmatch(r'\d+(\.\d{2})?', str(p['price'])):
        errors.append(f'{w}: price は "12.00" のように文字で書いてください')
    if url['stripe'] and url['ebay']:
        if (p['stock'] or 0) < 2:
            errors.append(f'{w}: 在庫1点の商品をStripeとeBayの両方に出すことはできません（二重販売になります）')
        else:
            warnings.append(f'{w}: StripeとeBayの在庫は自動で連動しません。売れたら両方を手で更新してください')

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

def page(path, title, desc, main, image='og-collectibles.jpg', current='', has_new=False):
    up = '../' * path.count('/')
    url = SITE + ('' if path == 'index.html' else path)
    nav = [('index.html#collection', 'Collection', 'コレクション', 'collection')]
    if has_new:
        nav.append(('index.html#new-arrivals', 'New arrivals', '新着', 'new'))
    nav += [('stories.html', 'Journal', '読み物', 'journal'), ('retailers.html', 'For retailers', 'お店の方へ', 'retailers')]
    navs = ''.join(f'<a href="{up}{h}"{" aria-current=page" if k == current else ""}>{two(e, j)}</a>' for h, e, j, k in nav)
    site = [('index.html', 'Skyfellow Home', 'Skyfellow ホーム'), ('index.html#business', 'Business Development', '事業開発'),
            ('classic-cars/index.html', 'Classic Cars (coming soon)', 'クラシックカー（準備中）'), ('insights.html', 'Insights', 'インサイト'),
            ('index.html#about', 'About', '私たちについて'), ('index.html#contact', 'Contact', 'お問い合わせ')]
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
<body class="lang-en">
<a class="skip" href="#main">{two("Skip to content", "本文へ移動")}</a>
<div class="top"><div class="wrap"><a href="{up}../index.html">← Skyfellow<span class="wide"> Initiative</span></a><a href="{up}../index.html#business">{two("Business Development", "事業開発")}</a><a href="{up}../classic-cars/index.html">{two("Classic Cars (soon)", "クラシックカー（準備中）")}</a></div></div>
<header><div class="wrap">
<a class="brand" href="{up}index.html">Tiny Finds Japan<small>A Skyfellow Initiative project</small></a>
<nav class="hnav" aria-label="Tiny Finds Japan">{navs}</nav>
<div class="lang-tgl"><button type="button" class="lbtn act" data-l="en" aria-pressed="true" aria-label="English">EN</button><button type="button" class="lbtn" data-l="jp" aria-pressed="false" aria-label="日本語">JP</button></div>
</div></header>
<main id="main">
{main}
</main>
<footer><div class="wrap"><nav aria-label="Skyfellow Initiative">{sites}</nav>
<p>{two("Tiny Finds Japan is an independent project run by Skyfellow Initiative. It is not an official store of any toy maker or rights holder. Names and trademarks belong to their owners.", "Tiny Finds JapanはSkyfellow Initiativeが運営する独立した企画です。玩具メーカーや権利者の公式ストアではありません。名称と商標は各権利者に帰属します。")}</p></div></footer>
<script src="{up}site.js"></script>
</body>
</html>
'''

def photo(ph, up='', cut=False, attrs='loading="lazy"', name=None):
    f = ph['cut'] if cut and ph.get('cut') else ph['file']
    jp = f' data-jp="{esc(name)}の写真"' if name else ''
    return f'<img src="{up}images/{f}" alt="{esc(ph["alt"])}"{jp} {attrs} />'

def price(p):
    return f'{p["currency"]} {p["price"]}'

def card(p, up='', dated=False):
    ph = p['photos'][0]
    pic = f'<div class="ph{" c-" + p["category"] if ph.get("cut") else ""}">{photo(ph, up, True, name=p["name"]["jp"])}</div>'
    tag = ''
    if p['status'] != 'introducing':
        s = STATUS[p['status']]
        tag = f'<p class="tag t-{p["status"]}">{two(s[0], s[1])}{" · " + esc(price(p)) if p["status"] == "on_sale" else ""}</p>'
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
def index_page(items, new, stories):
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

<section class="sec tint" id="stories"><div class="wrap">
<h2>{two("From the journal", "読み物")}</h2>
<p class="intro">{two("New to Japanese capsule toys? Start here.", "カプセルトイを初めて知る方は、こちらからどうぞ。")}</p>
<div class="scards">{chr(10).join(story_card(s) for s in stories[:3])}</div>
{"".join(f'<span id="{s["anchor"]}"></span>' for s in stories[3:] if s.get("anchor"))}<p class="more-link"><a href="stories.html">{two("See all stories", "すべての読み物を見る")}</a></p></div></section>

{mystery}

<div class="who">
<div id="collectors"><h2>{two("For collectors", "コレクターの方へ")}</h2>
<p class="big">{two("Spotted something you love, or have a question about it?", "気になるチャームや、聞いてみたいことはありますか？")}</p>
<p>{two("Send us the name of the item and what you would like to know. In the form, choose “Other” as the inquiry type.", "商品名と、知りたいことをお送りください。フォームの種別は「その他」をお選びください。")}</p>{form()}</div>
<div id="shops"><h2>{two("For shops and retailers", "小売店・法人の方へ")}</h2>
<p class="big">{two("Interested in Japanese capsule toys for your shop? Tell us what you are looking for.", "お店で日本のカプセルトイを扱ってみませんか。お探しの商品をお聞かせください。")}</p>
<p>{two("See what we are introducing, how to get in touch, and what is happening in Japan’s capsule toy market.", "ご紹介しているジャンル、お問い合わせの方法、日本のカプセルトイ市場の動きをまとめました。")}</p><a class="btn" href="retailers.html">{two("Information for retailers", "法人向けのご案内を見る")}</a></div>
</div>

<section class="sec about" id="about"><div class="wrap">
<h2>{two("About this project", "この企画について")}</h2>
<p>{two("Tiny Finds Japan is the working title of a Skyfellow Initiative project that introduces small Japanese collectibles to people outside Japan.", "Tiny Finds Japan（仮称）は、日本の小さなコレクションアイテムを海外の方に紹介する、Skyfellow Initiativeの企画です。")}</p>
<p>{two("It is not affiliated with, sponsored by or endorsed by any toy maker, publisher, studio or rights holder. GASHAPON is a registered trademark of Bandai Co., Ltd.", "玩具メーカー、出版社、制作会社、権利者との提携・協賛・公認関係はありません。「ガシャポン」は株式会社バンダイの登録商標です。")}</p>
</div></section>'''
    return page('index.html', 'Tiny Finds Japan | Japanese capsule toys and character charms',
                'See real photos of Japanese capsule toys and character charms, and read the stories behind them. A first look from Skyfellow Initiative.',
                main, current='', has_new=bool(new))

def buy_box(p):
    name = p['name']
    ask = f'''<p>{two(f"To ask about it, write “{esc(name['en'])}” in your message. The form does not fill it in for you.", f"お問い合わせの際は、本文に「{esc(name['jp'])}」とご記入ください（商品名は自動入力されません）。")}</p>'''
    if p['status'] == 'on_sale':
        url, btn = p['sales_url'], ''
        if url['stripe']:
            btn += link(url['stripe'], two('Buy now', '購入する'), 'btn')
        if url['ebay']:
            btn += link(url['ebay'], two('View on eBay', 'eBayで見る'), 'btn line')
        where = esc(', '.join(p['ships_to']))
        return f'''<div class="ask"><p class="price">{esc(price(p))}</p>
<p>{two(f"Condition: {esc(p['condition']['en'])}", f"状態：{esc(p['condition']['jp'])}")}</p>
<p>{two(f"Ships to: {where}", f"配送先：{where}")}. {link(p["terms_url"], two("Shipping and returns", "配送・返品について"))}</p>
<div class="cta">{btn}</div></div>'''
    s = STATUS[p['status']]
    return f'''<div class="ask"><p><strong>{two(s[2], s[3])}</strong></p>{ask}{form()}</div>'''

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
    return page(f'journal/{s["slug"]}.html', f'{s["title_en"]} | Tiny Finds Japan', s['body'][0].strip().split('. ')[0].strip() + '.', main, image=image, current='journal', has_new=has_new)

def retailers_page(items, market, has_new):
    genres = ''
    for k, e, j, le, lj in CATEGORIES:
        first = next((p for p in items if p['category'] == k and p['slug']), None)
        if first:
            ph = first['photos'][0]
            genres += f'''<li class="item"><div class="ph{" c-" + k if ph.get("cut") else ""}">{photo(ph, cut=True, name=first["name"]["jp"])}</div><h3><a href="index.html?category={k}#collection">{two(e, j)}</a></h3><p>{two(le, lj)}</p></li>'''
    figures = ''
    for f in market['figures']:
        if not f['publish']:
            continue
        date(f['checked'], 'market.json checked')
        figures += f'''<div class="fig"><div><p class="num">{T(f["value"])}</p><p class="lead">{T(f["label"])}</p><p>{T(f["note"])}</p><p>{link(f["source"]["url"], T(f["source"]["label"]))}</p></div>
<dl class="facts">{"".join(f"<div><dt>{T(x['name'])}</dt><dd>{T(x['text'])}</dd></div>" for x in f["facts"])}</dl></div>'''
    cuts = [next((p['photos'][0] for p in items if p['category'] == k and p['photos'][0].get('cut')), None) for k in ('games', 'anime')]
    pair = ''.join(photo(c, cut=True, attrs='') for c in cuts if c)
    points = ''.join(f'<li>{T(x["text"])}</li>' for x in market['points'] if x['publish'])
    if points:
        points = f'<h3>{two("Also in the same release", "同じ発表資料から")}</h3><ul class="pts">{points}</ul>'
    main = f'''<div class="rhero"><div class="wrap"><div><h1>{two("Japanese capsule toys for your shop", nb("日本の", "カプセルトイを、", "あなたの", "お店に。"))}</h1>
<p class="say">{two("Do you run an anime, hobby or gift shop outside Japan? Tell us what your customers love, and we will tell you what we can look into.", "海外でアニメショップ、ホビーショップ、ギフトショップを運営されている方へ。お客様の好みをお聞かせください。お手伝いできることをご案内します。")}</p>
<div class="cta">{form()}</div></div><div class="pair">{pair}</div></div></div>
<section class="sec"><div class="wrap"><h2>{two("What we are introducing", "ご紹介しているジャンル")}</h2>
<p class="intro">{two("These are examples from our collection, not a stock list.", "コレクションの一例です。在庫の一覧ではありません。")}</p><ul class="grid">{genres}</ul></div></section>
<section class="sec tint"><div class="wrap two-col"><div><h2>{two("How to get in touch", "お問い合わせの方法")}</h2>
<p>{two("Use the contact form and choose “Other” as the inquiry type. These details help us reply:", "お問い合わせフォームで、種別「その他」をお選びください。次の内容があると、ご案内がスムーズです。")}</p>
<ul class="pts"><li>{two("your country and type of shop", "国と、お店の種類")}</li><li>{two("the characters, themes or items that suit your customers", "お客様に合うキャラクター、テーマ、商品")}</li><li>{two("a rough idea of quantity and timing, if you have one", "数量や時期の目安（お決まりの場合）")}</li></ul>{form()}</div>
<div><h2>{two("What we agree case by case", "個別に確認すること")}</h2>
<p>{two("We are currently exploring potential supply arrangements, so we cannot take orders yet. We check each request individually:", "現在、供給方法を検討しているため、ご注文はまだ承れません。次の点は、ご相談ごとに確認します。")}</p>
<ul class="pts"><li>{two("whether an item can be supplied, and in what quantity", "商品を供給できるか、どのくらいの数量か")}</li><li>{two("price, payment and shipping", "価格、お支払い、配送")}</li><li>{two("export and import rules, including toy safety and labelling in your country", "輸出入の規制、販売国の玩具安全基準や表示")}</li><li>{two("permission to sell branded and character goods", "ブランド商品やキャラクター商品の販売に必要な権利")}</li></ul></div></div></section>
{f'<section class="sec" id="market"><div class="wrap"><h2>{two("Capsule toys in Japan", "日本のカプセルトイ市場")}</h2>{figures}{points}</div></section>' if figures else ""}'''
    return page('retailers.html', 'Japanese capsule toys for retailers | Tiny Finds Japan',
                'For anime, hobby and gift shops outside Japan: the capsule toy genres we introduce, how to contact us, and sourced figures on Japan’s capsule toy market.', main, current='retailers', has_new=has_new)


# ---------------------------------------------------------------- main
def main():
    a = argparse.ArgumentParser()
    a.add_argument('--check', action='store_true', help='check the data only')
    a.add_argument('--data', type=Path, default=HERE, help=argparse.SUPPRESS)   # for testing
    a.add_argument('--out', type=Path, default=HERE.parent / 'collectibles', help=argparse.SUPPRESS)
    a = a.parse_args()
    images = HERE.parent / 'collectibles' / 'images'
    texts = {n: (a.data / n).read_text('utf-8') for n in ('products.json', 'market.json')}
    for n, t in texts.items():
        if re.search(r'\b(sk|rk|pk)_(live|test)_|whsec_', t):
            sys.exit(f'中止: {n} にStripeのキーらしき文字列があります。削除し、Stripeの管理画面でキーを無効にしてください。')
    try:
        data, market = (json.loads(texts[n]) for n in ('products.json', 'market.json'))
    except json.JSONDecodeError as e:
        sys.exit(f'中止: JSONの書き方に誤りがあります（{e}）')
    items = load_products(data, images)
    stories = load_stories(a.data / 'journal', images, {p['id'] for p in data['products']})
    if not errors:
        new = sorted((p for p in items if p['arrived'] and p['slug'] and p['status'] != 'sold_out'), key=lambda p: p['arrived'], reverse=True)[:8]
        n = bool(new)
        pages = {'index.html': index_page(items, new, stories), 'stories.html': journal_page(stories, n), 'retailers.html': retailers_page(items, market, n)}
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
        print(f'問題ありません（{len(pages)}ページ）')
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
    print(f'{len(pages)}ページを確認し、{changed}ページを更新しました')

if __name__ == '__main__':
    main()
