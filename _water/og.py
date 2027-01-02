#!/usr/bin/env python3
"""Makes the 1200x630 share images with Google Chrome. Run: python3 _water/og.py (all) or python3 _water/og.py amazon (one page)"""
import subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
IMG = Path(__file__).resolve().parents[1] / 'water' / 'images'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
T = {'overview': ('Every bottle of water begins underground', '一本の水は、<br>地面の下から始まる。'),
     'answ': ('Amazon Natural Spring Waters: spring water from Brazil', 'Amazon Natural<br>Spring Waters<br>ブラジルの天然水'),
     'market': ('Bottled water in Japan and the world, compared', '日本と世界の水市場を、<br>同じものさしで見る。'),
     'resources': ('Water belongs to the place it comes from', '水は、湧き出る土地と<br>ともにある。'),
     'amazon': ('The forest that makes its own rain', 'アマゾンの森が、<br>雨を生む。'),
     'funding': ('Why Is the World Investing in Water?', '世界の水に、<br>なぜ資金が集まるのか。'),
     'futures': ('Water futures already exist. What do they mean for our future?', '水には、すでに<br>先物市場がある。')}
def shot(a):
    k, l, t = a; art = {'funding': 'pipes.svg', 'amazon': 'amazon-water-plain.svg'}.get(k, 'strata.svg')
    font = 'Georgia' if l == 'en' else "'Hiragino Mincho ProN'"
    page = f'''<meta charset=utf-8><style>*{{margin:0}}body{{width:1200px;height:630px;overflow:hidden;background:{"#DCEDED" if k == "amazon" else "linear-gradient(#F6FBFB,#DCEDED)"};position:relative}}
img{{position:absolute;left:0;bottom:{-130 if k == "amazon" else -60}px;width:1200px}}h1{{position:absolute;left:64px;top:52px;width:900px;font:400 {64 if l == "en" else 58}px/{1.14 if l == "en" else 1.36} {font};color:#062F3A;text-wrap:balance}}
p{{position:absolute;left:64px;bottom:34px;font:600 25px system-ui,'Hiragino Sans';color:#fff}}</style><img src="{(IMG / art).as_uri()}"><h1>{t}</h1><p>Skyfellow Initiative &nbsp;|&nbsp; {"Water &amp; Natural Resources" if l == "en" else "水・天然資源"}</p>'''
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'p.html').write_text(page, 'utf-8')
        subprocess.run([CHROME, '--headless', '--disable-gpu', f'--user-data-dir={d}/u', '--allow-file-access-from-files', '--hide-scrollbars', '--window-size=1200,630', f'--screenshot={d}/o.png', f'file://{d}/p.html'], check=True, capture_output=True, timeout=50)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', f'{d}/o.png', '--out', str(IMG / f'og-{k}-{l}.jpg')], check=True, capture_output=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(shot, [(k, l, v[i]) for k, v in T.items() if k in sys.argv[1:] or not sys.argv[1:] for i, l in enumerate(('en', 'ja'))]))
print('done')
