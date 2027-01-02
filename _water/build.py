#!/usr/bin/env python3
"""Builds water/en/*.html, water/ja/*.html and water/index.html. Run: python3 _water/build.py
Edit the text here or in content_*.py, not in the generated pages. Every figure is listed with its source in _water/README.md."""
import html, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://skyfellow-initiative.com/'
CHECKED = {'en': '1 January 2027', 'ja': '2027年1月1日'}
CHECKED2 = {'en': '2 January 2027', 'ja': '2027年1月2日'}     # pages added or re-checked later
esc = html.escape

def L(l, en, ja): return en if l == 'en' else ja
def jh(t):  # Japanese headings: "|" marks where a line may break
    return ''.join(f'<span class="nb">{p}</span>' for p in t.split('|')) if '|' in t else t
def ext(u, t): return f'<a href="{u}" target="_blank" rel="noopener noreferrer">{t}</a>'

VIDEO_AD = (Path(__file__).with_name('video-ad.js.txt')).read_text('utf-8').strip()   # same zone as insights.html

# ---------------------------------------------------------------- charts (HTML lists)
def fig(l, title, unit, body, cap): return f'<figure class="ch"><figcaption>{title}</figcaption><p class="unit">{unit}</p>{body}<p class="cap">{cap}</p></figure>'
def bars(rows, me=None):
    top = max(v for _, v in rows); f = (lambda v: f'{v:,.1f}') if any(v % 1 for _, v in rows) else (lambda v: f'{v:,}')
    return f'<ul class="bars{"" if me else " all"}">' + ''.join(f'<li{" class=me" if n == me else ""}><span>{n}</span><span class="b"><i style="--v:{v/top:.3f}"></i><span class="v">{f(v)}</span></span></li>' for n, v in rows) + '</ul>'
def scale(rows):  # (name, value, text shown, 'fc' for a target that has not been reached)
    top = max(r[1] for r in rows)
    return '<ul class="bars wide">' + ''.join(f'<li class="me{" fc" if k else ""}"><span>{n}</span><span class="b"><i style="--v:{v/top:.3f}"></i><span class="v">{t}</span></span></li>' for n, v, t, k in rows) + '</ul>'
def cols(rows, fc=None, suffix=''):
    top = max(v for _, v in rows)
    return '<ul class="colsch">' + ''.join(f'<li{" class=fc" if y == fc else ""}><span class="v">{v:,}{suffix}</span><i style="--v:{v/top:.3f}"></i><span class="y">{y}</span></li>' for y, v in rows) + '</ul>'

# ---------------------------------------------------------------- page shell
# same keys and wording as the check boxes in contact-answ.html
TOPICS = [('distribution', 'Product sales and distribution', '商品の販売・流通'),
          ('hospitality', 'Hotels, restaurants, sports and events', 'ホテル・レストラン・スポーツ・イベント'),
          ('company', 'Company and business information', '企業情報・事業について'),
          ('forest', 'Forest conservation and sustainability', '森林保全・サステナビリティ'),
          ('media', 'Media enquiries', 'メディア・取材'),
          ('other', 'Other', 'その他')]
SUB = [('index.html', 'Overview', '概要'), ('answ.html', 'ANSW', 'ANSWの事業'), ('market.html', 'Markets', '水の市場'), ('resources.html', 'Water resources', '水資源'), ('amazon.html', 'The Amazon', 'アマゾンと水'), ('funding.html', 'Water finance', '水と資金'), ('futures.html', 'Water futures', '水の先物')]

def relation(l):
    return L(l, '<p>This page is published by Skyfellow Initiative and is not an official ANSW website. Our co-founder Hidemichi Suzuki is also a director of Amazon Natural Spring Waters Limited.</p>',
'<p>本ページはSkyfellow Initiativeが運営しており、ANSWの公式サイトではありません。共同創設者の鈴木英道は、Amazon Natural Spring Waters Limitedの取締役を兼ねています。</p>')

def ask(l):
    li = ''.join(f'<li><a href="../../contact-answ.html?topic={k}"><span>{L(l, e, j)}</span><span aria-hidden="true">→</span></a></li>' for k, e, j in TOPICS)
    return f'''<section class="ask" id="contact"><div class="container"><h2>{L(l, "Talk to us about water", jh("水の事業について、|お問い合わせ"))}</h2>
<p>{L(l, "Choose a topic to open the enquiry form for Amazon Natural Spring Waters (ANSW).", "項目を選ぶと、Amazon Natural Spring Waters（ANSW）のお問い合わせページが開きます。")}</p>
<ul>{li}</ul>
<p class="sm">{L(l, "These pages are for information only. They are not an offer or invitation to buy or sell shares or any other financial product, and they are not investment advice.", "このページは情報提供を目的としています。株式その他の金融商品の募集や売買の勧誘、投資の助言を行うものではありません。")}</p></div></section>'''

def page(l, name, title, desc, main, sources, og):
    day = (CHECKED2 if name in ('funding.html', 'answ.html', 'amazon.html', 'market.html') else CHECKED)[l]
    o = L(l, 'ja', 'en'); ogl = L(l, 'en_US', 'ja_JP')
    url = lambda k: f'{SITE}water/{k}/' + ('' if name == 'index.html' else name)
    sub = ''.join(f'<a href="{f}"{' aria-current="page"' if f == name else ""}>{L(l, e, j)}</a>' for f, e, j in SUB)
    soon = f'<span class="soon">{L(l, "Soon", "準備中")}</span>'
    nav = [('../../index.html#business', 'Business Development', '事業開発', ''), ('index.html', 'Water', '水・天然資源', ' aria-current="page"'), ('../../collectibles/index.html', 'Collectibles', 'コレクティブル', ''),
           ('../../classic-cars/index.html', 'Classic Cars' + soon, 'クラシックカー' + soon, ''), ('../../insights.html', 'Insights', 'インサイト', ''), ('../../index.html#about', 'About', '私たちについて', ''), ('../../contact.html?type=business', 'Contact', 'お問い合わせ', '')]
    a = lambda c: ''.join(f'<a href="{h}"{c}{x}>{L(l, e, j)}</a>' for h, e, j, x in nav)
    tgl = ''.join(f'<a class="lbtn" href="{"" if k == l else "../" + k + "/"}{name}" lang="{k}" hreflang="{k}"{' aria-current="true"' if k == l else ""}>{n}</a>' for k, n in (('en', 'English'), ('ja', '日本語')))
    src = ''.join(f'<li id="s{i}">{s}</li>' for i, s in enumerate(sources, 1))
    src = f'<section class="src"><div class="container"><h2>{L(l, "Sources", "出典")}</h2><ol>{src}</ol><p>{L(l, f"Links and figures checked on {day}. Charts were drawn by Skyfellow Initiative from the published figures.", f"リンクと数値は{day}に確認しました。グラフは、公表された数値をもとにSkyfellow Initiativeが作成したものです。")}</p></div></section>' if src else ''
    return f'''<!DOCTYPE html>
<!-- Generated by _water/build.py. Edit the files in _water/, not this page. -->
<html lang="{l}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{esc(title)} | Skyfellow Initiative</title>
<meta name="description" content="{esc(desc)}" />
<link rel="canonical" href="{url(l)}" />
<link rel="alternate" hreflang="en" href="{url("en")}" />
<link rel="alternate" hreflang="ja" href="{url("ja")}" />
<link rel="alternate" hreflang="x-default" href="{url("en")}" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:type" content="{"website" if name == "index.html" else "article"}" />
<meta property="og:site_name" content="Skyfellow Initiative" />
<meta property="og:locale" content="{ogl}" />
<meta property="og:url" content="{url(l)}" />
<meta property="og:image" content="{SITE}water/images/{og}" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="{esc(title)}" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{esc(title)}" />
<meta name="twitter:description" content="{esc(desc)}" />
<meta name="twitter:image" content="{SITE}water/images/{og}" />
<!-- Google tag (gtag.js): same property as the rest of the site, loaded only on the live domain -->
<script>
if(location.hostname==='skyfellow-initiative.com'){{
  var g=document.createElement('script');g.async=true;g.src='https://www.googletagmanager.com/gtag/js?id=G-QJZBGP9JZZ';document.head.appendChild(g);
  window.dataLayer=window.dataLayer||[];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js',new Date());gtag('config','G-QJZBGP9JZZ');
}}
</script>
<link rel="stylesheet" href="../style.css" />
</head>
<body>
<a class="skip" href="#main">{L(l, "Skip to content", "本文へ移動")}</a>
<header><div class="container"><div class="hd">
<a href="../../index.html" class="brand-logo" aria-label="Skyfellow Initiative"><img src="../../skyfellow-logo.jpg" alt="" width="34" height="34" /><span>Skyfellow Initiative</span></a>
<nav aria-label="Skyfellow Initiative">{a(' class="nav-a"')}</nav>
<div class="hd-r"><div class="lang-tgl" role="group" aria-label="{L(l, "Language", "言語")}">{tgl}</div>
<button class="ham" type="button" aria-label="{L(l, "Menu", "メニュー")}" aria-expanded="false" aria-controls="mob-nav"><span></span><span></span><span></span></button></div>
</div></div><div class="mob-nav" id="mob-nav">{a("")}</div>
<nav class="sub" aria-label="{L(l, "Water and Natural Resources", "水・天然資源")}"><div class="container">{sub}</div></nav></header>
<main id="main">
{main}
</main>
{ask(l)}
{src}
<footer><div class="container ft"><div><strong>Skyfellow Initiative</strong></div><div class="ft-links">{a("")}<a href="../../privacy.html">{L(l, "Privacy", "個人情報の取り扱い")}</a></div><div>&copy; Skyfellow Initiative</div><p class="ft-ad">{L(l, "A third-party video ad may appear over this page. The ads are not connected with the companies or brands described here.", "このページでは、外部の動画広告が画面に重なって表示される場合があります。広告は、ページで紹介している企業やブランドとは関係ありません。")}</p></div></footer>
<script>
try{{localStorage.setItem('skyfellow-lang','{L(l, "en", "jp")}');}}catch(e){{}} // keeps the same language on the rest of the site
document.querySelector('.ham').addEventListener('click',function(){{this.setAttribute('aria-expanded',document.getElementById('mob-nav').classList.toggle('open'));}});
(function(){{var c=document.querySelector('.sub [aria-current]');if(c)c.parentNode.scrollLeft=c.offsetLeft-60;}})(); // on a phone, bring the current page's tab into view
</script>
<!-- HilltopAds video slider, loaded only on the live domain -->
<script>
if(location.hostname==='skyfellow-initiative.com'){{
{VIDEO_AD}
}}
</script>
</body>
</html>
'''

def head(h1, big): return f'<div class="head"><div class="container"><h1>{h1}</h1><p class="big">{big}</p></div></div>'
def sec(h2, body, tint='', i=''): return f'<section class="sec{" tint" if tint else ""}"{f' id="{i}"' if i else ""}><div class="container">{f"<h2>{h2}</h2>" if h2 else ""}{body}</div></section>'
def txt(b): return f'<div class="txt">{b}</div>'
def table(heads, rows):
    h = ''.join(f'<th scope="col">{x}</th>' for x in heads)
    return f'<table><thead><tr>{h}</tr></thead><tbody>' + ''.join('<tr>' + f'<th scope="row">{r[0]}</th>' + ''.join(f'<td data-h="{esc(heads[i])}">{c}</td>' for i, c in enumerate(r[1:], 1)) + '</tr>' for r in rows) + '</tbody></table>'

ROUTER = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Water &amp; Natural Resources / 水・天然資源 | Skyfellow Initiative</title>
<meta name="robots" content="noindex, follow" />
<link rel="canonical" href="{SITE}water/en/" />
<script>
(function(){{var l=null;try{{l=localStorage.getItem('skyfellow-lang');}}catch(e){{}}
if(!l)l=/^ja/i.test(navigator.language||'')?'jp':'en';location.replace(l==='jp'?'ja/index.html':'en/index.html');}})();
</script>
</head>
<body style="font-family:system-ui,sans-serif;padding:48px 24px;line-height:2"><p><a href="en/index.html">Water &amp; Natural Resources (English)</a></p><p lang="ja"><a href="ja/index.html">水・天然資源（日本語）</a></p></body>
</html>
'''

def main():
    import content
    n = 0
    for l in ('en', 'ja'):
        for name, p in content.pages(l).items():
            (ROOT / 'water' / l / name).write_text(page(l, name, *p), 'utf-8'); n += 1
    (ROOT / 'water' / 'index.html').write_text(ROUTER, 'utf-8')
    print(f'{n + 1} pages written')

if __name__ == '__main__':
    sys.modules['build'] = sys.modules['__main__']
    main()
