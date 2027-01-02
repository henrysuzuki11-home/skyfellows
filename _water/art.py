"""Draws the text-free concept drawings in water/images/: life-*.svg, pipes.svg and pool.svg. Run: python3 _water/art.py
Captions live in the HTML, so the same files serve both languages. None of them shows a real place, club or ANSW facility."""
import math, sys
sys.dont_write_bytecode = True
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / 'water' / 'images'
DEEP, AQ, SPR, LEAF, SAGE, SAND, CLAY, SKY, WATER, PALE, DEW = '#062F3A', '#0B5563', '#0B6B5B', '#3E8C78', '#9CBFA9', '#C9CDB0', '#A8A98C', '#DCEDED', '#2C8FA6', '#8FD3DC', '#E7F2F1'
def save(name, W, H, s): (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n' + '\n'.join(s) + '\n</svg>\n', 'utf-8')
def R(x, y, w, h, c, r=0): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"' + (f' rx="{r}"' if r else '') + '/>'
def P(d, c): return f'<path d="{d}" fill="{c}"/>'
def S(d, c, w, x=''): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
def tree(x, y, k=1, c=SPR): return R(x-2*k, y-10*k, 4*k, 12*k, CLAY) + P(f'M{x},{y-62*k} l{17*k},{26*k} h-{8*k} l{13*k},{26*k} h-{44*k} l{13*k},-{26*k} h-{8*k}Z', c)

# ---- four tiles; side by side the river runs through all of them
def tile(body, hill):
    river = P('M0,232 C70,222 130,246 200,238 S330,222 400,232 V268 C330,258 270,276 200,272 S70,258 0,268Z', WATER) + S('M30,250 h60 M150,257 h74 M280,247 h66', PALE, 2, 'opacity=".8"')
    return [R(0, 0, 400, 300, SKY), hill, *body, R(0, 226, 400, 74, SAGE), river]
save('life-nature.svg', 400, 300, tile([P('M0,226 L96,86 L150,150 L214,58 L330,226Z', LEAF), P('M214,58 l-27,39 l16,-5 l11,13 l13,-12 l15,5Z', '#fff'), S('M214,106 C206,140 226,160 214,226', PALE, 9),
    *[tree(x, 232-(i % 2)*7, .9+(i % 3)*.12, SPR if i % 2 else AQ) for i, x in enumerate((26, 62, 100, 290, 326, 362, 390))]], P('M0,190 Q200,130 400,190 V300 H0Z', SAGE)))
rows = ''.join(S(f'M{200+(i-5)*9},176 L{200+(i-5)*46},228', SAND, 4) for i in range(11))
save('life-food.svg', 400, 300, tile([P('M0,228 V180 Q200,164 400,180 V228Z', LEAF), rows, R(284, 128, 62, 50, '#fff'), P('M276,130 L315,98 L354,130Z', CLAY), R(306, 148, 18, 30, AQ), R(248, 112, 26, 66, SAND), P('M248,112 a13,13 0 0 1 26,0Z', AQ),
    S('M60,178 V150 M60,150 q-34,-4 -42,20 M60,150 q34,-4 42,20 M60,150 q-16,2 -18,24 M60,150 q16,2 18,24', WATER, 3)], P('M0,186 Q160,140 400,176 V300 H0Z', SAGE)))
save('life-industry.svg', 400, 300, tile([P('M60,228 V146 l44,-28 v28 l44,-28 v28 l44,-28 V228Z', AQ), *[R(74+i*28, 166, 16, 20, PALE) for i in range(4)], R(212, 88, 22, 140, CLAY), R(212, 100, 22, 10, '#fff'),
    *[R(262+i*44, 158, 36, 70, '#fff', 6) + R(262+i*44, 190, 36, 38, WATER, 4) for i in range(3)], S('M192,210 h70', WATER, 7)], P('M0,196 Q220,150 400,190 V300 H0Z', SAGE)))
def house(x, y, w, h, c, roof): return R(x, y, w, h, c) + P(f'M{x-7},{y} L{x+w/2},{y-w*.45} L{x+w+7},{y}Z', roof)
save('life-home.svg', 400, 300, tile([R(30, 104, 58, 124, AQ), *[R(40+(i % 2)*22, 116+(i//2)*24, 15, 13, PALE) for i in range(8)], R(96, 138, 46, 90, LEAF), *[R(104+(i % 2)*17, 150+(i//2)*22, 12, 12, '#fff') for i in range(6)],
    house(170, 166, 72, 62, '#fff', CLAY), R(198, 192, 18, 36, SPR), house(262, 176, 60, 52, SAND, AQ), R(282, 196, 16, 16, '#fff'), S('M352,228 L358,150 M380,228 L374,150 M354,196 h24', DEEP, 4), R(342, 108, 48, 44, WATER, 10), P('M340,112 L366,92 L392,112Z', DEEP)], P('M0,200 Q200,170 400,200 V300 H0Z', SAGE)))

# ---- a town above ground, the pipes that serve it below
s = [R(0, 0, 1600, 560, SKY), P('M0,210 Q380,120 820,196 T1600,168 V300 H0Z', SAGE)]
hs = [(70, 92, 120), (172, 70, 84), (300, 80, 148), (392, 104, 96), (560, 76, 170), (648, 96, 112), (770, 70, 138), (900, 110, 90), (1030, 80, 160), (1122, 78, 108)]
for i, (x, w, h) in enumerate(hs):
    c = (AQ, '#fff', LEAF, SAND)[i % 4]; win = PALE if c in (AQ, LEAF) else SAGE
    s.append(R(x, 262-h, w, h, c)); n = max(2, (w-16)//24)
    s += [R(x+12+a*24, 262-h+14+b*26, 12, 13, win) for a in range(n) for b in range((h-22)//26)]
s += [S('M1262,262 L1272,150 M1318,262 L1308,150 M1266,214 h48', DEEP, 6), R(1242, 84, 96, 70, WATER, 18), P('M1238,92 L1290,56 L1342,92Z', DEEP)]
s += [R(0, 262, 1600, 300, CLAY), P('M0,330 Q400,304 800,336 T1600,322 V560 H0Z', '#6E8A86'), P('M0,470 Q420,452 820,478 T1600,462 V560 H0Z', AQ)]
runs = [('M1290,262 V372 H120', 30, 18), ('M1490,372 H1290', 30, 18), ('M1500,262 V372', 30, 18), *[(f'M{x+w/2},262 V372', 14, 7) for x, w, h in hs]]
s += [S(d, DEW, a) for d, a, b in runs] + [S(d, WATER, b) for d, a, b in runs]   # all casings first, so the joints stay clean
s += [R(1440, 196, 120, 66, '#fff', 8), R(1450, 226, 100, 30, WATER, 4), S('M1500,372 V520', PALE, 12), *[f'<circle cx="{x}" cy="372" r="9" fill="{DEEP}"/>' for x in (482, 870, 1200)]]
save('pipes.svg', 1600, 560, s)

# ---- a 50 m x 25 m x 2 m pool, half full (depth drawn x5)
ux, uy, vx, vy = 9.2, 2.9, -9.2, 2.9                       # one metre along the length / width, in px
o = (270, 40); pt = lambda a, b, z: f'{o[0]+a*ux+b*vx:.0f},{o[1]+a*uy+b*vy+z*52:.0f}'
poly = lambda p, c: P('M' + ' L'.join(p) + 'Z', c)
A, B = 50, 25
s = [poly([pt(-2, -2, 0), pt(A+2, -2, 0), pt(A+2, B+2, 0), pt(-2, B+2, 0)], SAGE), poly([pt(-2, B+2, 0), pt(A+2, B+2, 0), pt(A+2, B+2, 2.1), pt(-2, B+2, 2.1)], LEAF), poly([pt(A+2, -2, 0), pt(A+2, B+2, 0), pt(A+2, B+2, 2.1), pt(A+2, -2, 2.1)], SPR),
     poly([pt(0, 0, 0), pt(A, 0, 0), pt(A, B, 0), pt(0, B, 0)], '#fff')]
s.insert(0, f'<defs><clipPath id="p"><path d="M{" L".join([pt(0, 0, 0), pt(A, 0, 0), pt(A, B, 0), pt(0, B, 0)])}Z"/></clipPath></defs>')
inner = [poly([pt(0, 0, 0), pt(A, 0, 0), pt(A, 0, 1), pt(0, 0, 1)], DEW), poly([pt(0, 0, 0), pt(0, B, 0), pt(0, B, 1), pt(0, 0, 1)], '#CFE3E5'), poly([pt(0, 0, 1), pt(A, 0, 1), pt(A, B, 1), pt(0, B, 1)], WATER)]
inner += [S('M' + ' L'.join([pt(2, i*B/8, 1), pt(A-2, i*B/8, 1)]), PALE, 2, 'stroke-dasharray="16 9"') for i in range(1, 8)]
s.append('<g clip-path="url(#p)">' + ''.join(inner) + '</g>')
save('pool.svg', 760, 380, s)

# ---- the Amazon water cycle, west on the left: Andes, forest, river, Atlantic. Numbers match the list in the article.
def cloud(x, y, k=1, c='#fff'): return ''.join(f'<ellipse cx="{x+a*k:.0f}" cy="{y+b*k:.0f}" rx="{p*k:.0f}" ry="{q*k:.0f}" fill="{c}"/>' for a, b, p, q in ((-46, 10, 40, 24), (0, -6, 50, 36), (48, 8, 42, 26), (0, 18, 84, 18)))
def badge(x, y, n): return f'<circle cx="{x}" cy="{y}" r="25" fill="{DEEP}" stroke="#fff" stroke-width="4"/><text x="{x}" y="{y+10}" text-anchor="middle" font-family="system-ui,sans-serif" font-size="29" font-weight="700" fill="#fff">{n}</text>'
def arrow(d, tip, c=AQ): x, y, a = tip; return S(d, c, 7) + f'<path d="M0,0 L-24,-14 L-24,14Z" fill="{c}" transform="translate({x},{y}) rotate({a})"/>'
def broad(x, y, k, c): return R(x-3*k, y-44*k, 6*k, 48*k, '#8A8468') + ''.join(f'<ellipse cx="{x+a*k:.0f}" cy="{y+b*k:.0f}" rx="{p*k:.0f}" ry="{q*k:.0f}" fill="{c}"/>' for a, b, p, q in ((-15, -48, 19, 15), (15, -50, 20, 16), (0, -63, 22, 17)))
s = [R(0, 0, 1200, 520, SKY), P('M0,330 V150 L60,96 L104,150 L168,64 L236,186 L276,160 L372,330Z', '#6E8A86'), P('M168,64 l-24,33 l16,-5 l10,13 l12,-13 l13,4Z M60,96 l-20,18 l14,0 l8,10 l10,-9 l9,2Z', '#fff'),
     P('M0,318 Q200,286 420,322 T960,346 L1010,372 V520 H0Z', CLAY), P('M0,318 Q200,286 420,322 T960,346 L1010,372 L1000,392 Q700,352 420,346 T0,344Z', SPR),
     P('M0,420 Q300,400 620,424 T1010,430 V470 Q700,466 420,462 T0,458Z', WATER), S('M60,438 h90 M240,434 h120 M470,442 h110 M700,448 h130', PALE, 3, 'opacity=".8"'),
     P('M960,352 Q1040,376 1200,368 V520 H960Z', WATER), P('M960,430 H1200 V520 H960Z', AQ), S('M1040,392 h60 M1120,408 h54 M1010,412 h46', PALE, 3)]
land = lambda x: 300+(x-250)*.066                     # the slope the trees and the river stand on
s += [broad(x, land(x)+2, .95+(i*7 % 5)*.09, (AQ, SPR)[i % 2]) for i, x in enumerate(range(318, 950, 27))]
s += [broad(x, land(x)+12, .8+(i*5 % 4)*.1, (LEAF, SPR, '#2F7A5F')[i % 3]) for i, x in enumerate(range(332, 940, 31))]
s += [P('M262,312 C400,322 520,336 640,344 S880,350 985,368 L1000,388 C880,374 760,370 640,362 S400,336 262,318Z', WATER), S('M420,331 q60,8 120,14 M640,353 h110 M800,360 l90,8', PALE, 3, 'opacity=".8"')]
s += [cloud(770, 112), cloud(420, 104, 1.1), *[S(f'M{x},{156+(x*7 % 20)} l-7,26 m-5,18 l-6,22', WATER, 4) for x in range(712, 840, 21)], *[S(f'M{x},{154+(x*7 % 20)} l-7,26 m-5,18 l-6,22', WATER, 4) for x in range(352, 490, 23)]]
s += [arrow('M1170,120 H930', (910, 120, 180)), arrow('M650,110 H548', (528, 110, 180)), *[S(f'M{x},244 q-12,-16 0,-32 t0,-32', '#fff', 6) + P(f'M{x-11},182 h22 l-11,-18Z', '#fff') for x in (560, 604, 648)], arrow('M322,110 C262,116 252,170 262,226', (264, 244, 86)), arrow('M850,402 H925', (945, 402, 0), DEEP), arrow('M800,446 H925', (945, 446, 0), PALE)]
save('amazon-water-plain.svg', 1200, 520, s)
s += [badge(1040, 74, 1), badge(770, 62, 2), badge(604, 284, 3), badge(312, 62, 4), badge(1010, 322, 5)]
save('amazon-water.svg', 1200, 520, s)

print('9 drawings written')
