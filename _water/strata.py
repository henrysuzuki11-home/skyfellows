"""Draws water/images/strata.svg and strata-card.svg: rain, rock layers, an aquifer and a spring. A concept drawing, not a survey."""
import math
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / 'water' / 'images'
def y(x, base, a, p, tilt=0): return base + a*math.sin(x/260+p) + a*.45*math.sin(x/97+p*2.3) + tilt*(x-800)/800
def band(W, H, base, a, p, c, tilt=0):
    pts = ' '.join(f'{x},{y(x, base, a, p, tilt):.1f}' for x in range(0, W+20, 20))
    return f'<path fill="{c}" d="M{pts.replace(" ", " L")} L{W},{H} L0,{H}Z"/>'
def draw(name, W, H, top, sky):
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    if sky: s.append(f'<rect width="{W}" height="{H}" fill="#DCEDED"/>')
    k = (H-top)/430
    for i in range(W//26):                                   # rain
        x = 13+i*26+(i*37 % 17); y0 = (i*53 % max(1, int(top*.7)))
        s.append(f'<path d="M{x},{y0}l-5,{16+i*7 % 14}" stroke="#6FA9B5" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>')
    L = [(0,26,.4,'#0B6B5B',-46),(46,20,.9,'#3E8C78',-40),(92,18,1.5,'#9CBFA9',-30),(140,18,2.0,'#C9CDB0',-22),(196,16,2.7,'#A8A98C',-12),(246,15,3.2,'#6E8A86',-4),(296,11,3.9,'#2C8FA6',4),(362,10,4.6,'#0B5563',6),(404,7,5.1,'#062F3A',0)]
    for b,a,p,c,t in L: s.append(band(W,H,top+b*k,a*k,p,c,t*k))
    for i in range(W//15):                                   # water seeping down through the layers
        x = (i*97 % W); d = 60+(i*61 % 230); r = 1.5+(i % 3)*.7
        s.append(f'<circle cx="{x}" cy="{y(x,top+d*k,8,2,-20):.1f}" r="{r:.1f}" fill="#fff" opacity="{.35+(i%4)*.12:.2f}"/>')
    for j in range(3):                                       # slow movement inside the aquifer
        pts=' L'.join(f'{x},{y(x, top+(318+j*13)*k, 7*k, 4+j*.2, 5):.1f}' for x in range(0,W+20,20))
        s.append(f'<path d="M{pts}" fill="none" stroke="#BFE7EA" stroke-width="1.5" stroke-dasharray="{60+j*30} {34+j*14}" opacity=".65"/>')
    sx = W*.79; sy = y(sx, top, 26*k, .4, -46*k); ay = y(sx, top+300*k, 11*k, 3.9, 4)
    s.append(f'<path d="M{sx-16:.0f},{ay:.0f} C{sx-46:.0f},{(ay*2+sy)/3:.0f} {sx+34:.0f},{(ay+sy*2)/3:.0f} {sx-3:.0f},{sy+2:.0f} L{sx+5:.0f},{sy+2:.0f} C{sx+46:.0f},{(ay+sy*2)/3:.0f} {sx-26:.0f},{(ay*2+sy)/3:.0f} {sx+18:.0f},{ay:.0f}Z" fill="#2C8FA6"/>')
    s.append(f'<ellipse cx="{sx+1:.0f}" cy="{sy+3:.0f}" rx="{34*k:.0f}" ry="{6*k:.0f}" fill="#8FD3DC"/>')
    s.append('</svg>'); (OUT/name).write_text('\n'.join(s), 'utf-8')
draw('strata.svg', 1600, 560, 130, False); draw('strata-card.svg', 800, 500, 130, True)
