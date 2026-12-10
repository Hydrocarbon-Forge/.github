# Builds profile/forge-banner.svg: python3 make-banner.py
import math, random
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

FONT = '/usr/local/share/fonts/s/SpecialGothicCondensedOne_Regular.ttf'
C, GW, GH = 4, 300, 75
random.seed(11)
out = []

# ---------- pixel canvas ----------
def layer():
    return {}
def rect(l, x, y, w, h, c):
    for j in range(y, y + h):
        for i in range(x, x + w):
            if 0 <= i < GW and 0 <= j < GH: l[i, j] = c
def poly(l, pts, c):
    for j in range(GH):
        for i in range(GW):
            x, y, inside = i + .5, j + .5, False
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay): inside = not inside
            if inside: l[i, j] = c
def emit(l, attrs='', inner=''):
    paths = {}
    for j in range(GH):
        i = 0
        while i < GW:
            c = l.get((i, j))
            if not c: i += 1; continue
            k = i
            while l.get((k, j)) == c: k += 1
            paths.setdefault(c, []).append(f'M{i*C} {j*C}h{(k-i)*C}v{C}h-{(k-i)*C}z')
            i = k
    out.append(f'<g {attrs}>{inner}' + ''.join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in paths.items()) + '</g>')

# ---------- sky: ordered-dither bands, hottest behind the anvil ----------
bayer = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
sky = ['#0a0c15','#0e1120','#14152a','#201833','#331c37','#4d2136','#702a2e','#983a25','#c25620','#e37a24']
l = layer()
for j in range(GH):
    for i in range(GW):
        h = (j / 63) ** 2.1 * 6.2
        glow = math.exp(-(((i - 244) / 62) ** 2 + ((j - 62) / 30) ** 2)) * 4.2
        v = min(h + glow, len(sky) - 1.001)
        l[i, j] = sky[int(v) + (v % 1 > (bayer[j % 4][i % 4] + .5) / 16)]
emit(l)

# stars
for n in range(55):
    x, y = random.randrange(GW), random.randrange(34)
    tw = f'<animate attributeName="opacity" values="1;.2;1" dur="{random.uniform(2.5,5):.1f}s" repeatCount="indefinite"/>' if n % 4 == 0 else ''
    out.append(f'<rect x="{x*C}" y="{y*C}" width="{C if n%5==0 else C/2}" height="{C if n%5==0 else C/2}" fill="#cfd6ff" opacity="{random.uniform(.25,.8):.2f}">{tw}</rect>')

# ---------- distant refinery ----------
far, lit = '#1a1020', '#ffc45c'
l = layer()
x = 0
while x < GW:
    w = random.randint(6, 16); h = random.randint(2, 6)
    rect(l, x, 64 - h, w, h, far); x += w
for tx, w, top in [(8,11,55),(21,11,56),(102,14,55),(168,12,54),(284,13,53)]:  # storage tanks
    rect(l, tx + 1, top - 1, w - 2, 1, far); rect(l, tx, top, w, 64 - top, far)
for tx, top in [(40,55),(46,57),(128,54),(272,45)]:  # columns
    rect(l, tx, top, 3, 64 - top, far); rect(l, tx - 1, top + 3, 5, 1, far); rect(l, tx - 1, top + 9, 5, 1, far)
    l[tx + 1, top + 5] = lit
rect(l, 40, 60, 9, 1, far)
rect(l, 161, 46, 2, 18, far)  # flare stack
for _ in range(22):
    p = (random.randrange(GW), random.randrange(60, 63))
    if p in l: l[p] = '#b9702f'
emit(l)

# flare, two frames
for k, shape in enumerate([['.o..','.oo.','oyyo','.yy.'], ['..o.','.oo.','.yyo','.yy.']]):
    l = layer()
    for j, row in enumerate(shape):
        for i, ch in enumerate(row):
            if ch != '.': l[160 + i, 42 + j] = {'o': '#f26a1b', 'y': '#ffd66b'}[ch]
    vals = '1;0' if k == 0 else '0;1'
    emit(l, inner=f'<animate attributeName="opacity" calcMode="discrete" values="{vals}" dur=".5s" repeatCount="indefinite"/>')

# pumpjack, nodding on its pivot
l = layer()
poly(l, [(180,64),(185,49),(187,49),(192,64),(189,64),(186,54),(183,64)], far)
rect(l, 194, 57, 9, 7, far)
emit(l)
l = layer()
poly(l, [(173,48),(199,48),(199,50),(173,50)], far)       # beam
poly(l, [(170,46),(175,46),(175,55),(173,55),(170,51)], far)  # horse head
rect(l, 196, 47, 4, 6, far); rect(l, 172, 55, 1, 9, far)
emit(l, inner=f'<animateTransform attributeName="transform" type="rotate" values="-7 {186*C} {49*C};7 {186*C} {49*C};-7 {186*C} {49*C}" dur="4s" repeatCount="indefinite"/>')

# ---------- ground and molten channel ----------
l = layer()
rect(l, 0, 64, GW, 11, '#0d0a10'); rect(l, 0, 64, GW, 1, '#2b1a22')
for j in range(65, 75):
    for i in range(GW):
        if random.random() < .05: l[i, j] = '#17111a'
rect(l, 196, 64, 92, 1, '#a34a1c'); rect(l, 224, 64, 40, 1, '#ff8a24')
for i in range(150, 244):
    if i > 196 or random.random() < (i - 150) / 55:
        l[i, 69] = '#e8601a' if i > 205 else '#8c3517'
        if i > 215: l[i, 70] = '#a8401a'
emit(l)
for n in range(9):
    out.append(f'<rect x="{(170+n*8)*C}" y="{69*C}" width="{3*C}" height="{C}" fill="#ffd66b" opacity="0"><animate attributeName="opacity" values="0;.9;0" dur="1.8s" begin="{(8-n)*.2:.1f}s" repeatCount="indefinite"/></rect>')

# ---------- anvil ----------
l = layer()
iron, edge, hot = '#15121b', '#4a3f52', '#ffb454'
poly(l, [(214,50),(226,49),(266,49),(266,54),(257,55),(253,58),(253,61),(260,64),(227,64),(234,61),(234,58),(230,55),(224,54),(218,53)], iron)
rect(l, 226, 49, 40, 1, edge); rect(l, 214, 50, 12, 1, edge)
rect(l, 235, 49, 22, 1, hot); rect(l, 231, 49, 4, 1, '#a05a35'); rect(l, 257, 49, 4, 1, '#a05a35')
rect(l, 252, 58, 1, 3, '#6a3324'); rect(l, 229, 63, 30, 1, '#5c2c22')
emit(l)

# the hot ingot: the cube from the logo
cx, cy, r = 246, 37.5, 11.5
dx = r * .866
T, UR, LR, B, LL, UL, M = (cx,cy-r),(cx+dx,cy-r/2),(cx+dx,cy+r/2),(cx,cy+r),(cx-dx,cy+r/2),(cx-dx,cy-r/2),(cx,cy)
out.append(f'<radialGradient id="halo"><stop offset="0" stop-color="#ffb84d" stop-opacity=".75"/><stop offset="1" stop-color="#ff7a1c" stop-opacity="0"/></radialGradient><circle cx="{cx*C}" cy="{cy*C}" r="{27*C}" fill="url(#halo)"><animate attributeName="opacity" values=".7;1;.7" dur="2.4s" repeatCount="indefinite"/></circle>')
l = layer()
poly(l, [T,UR,M,UL], '#fff0b3'); poly(l, [UL,M,B,LL], '#ffb12e'); poly(l, [M,UR,LR,B], '#f2641a')
emit(l)

# sparks thrown off the ingot
for n in range(34):
    a = random.uniform(math.pi * 1.02, math.pi * 1.98)
    d = random.uniform(14, 34)
    sx, sy = cx + math.cos(a) * 8, cy + 6 + math.sin(a) * 4
    ex, ey = cx + math.cos(a) * d * 1.35, cy + 4 + math.sin(a) * d * .85
    dur, s = random.uniform(1.1, 2.4), C if n % 3 else C * 1.5
    col = random.choice(['#fff0b3', '#ffd66b', '#ff9a2e'])
    t = random.uniform(.25, .9)
    px, py = sx + (ex - sx) * t, sy + (ey - sy) * t
    out.append(f'<rect x="{round(px)*C}" y="{round(py)*C}" width="{s}" height="{s}" fill="{col}"><animateTransform attributeName="transform" type="translate" values="{(sx-px)*C:.0f} {(sy-py)*C:.0f};{(ex-px)*C:.0f} {(ey-py)*C:.0f}" dur="{dur:.2f}s" begin="-{random.random()*dur:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;1;0" dur="{dur:.2f}s" begin="-{random.random()*dur:.2f}s" repeatCount="indefinite"/></rect>')

# ---------- logo lockup, matching the org mark ----------
def text(s, size, x, y, width, fill):
    f = TTFont(FONT); gs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f['head'].unitsPerEm
    adv = [gs[cmap[ord(c)]].width * k for c in s]
    gap = (width - sum(adv)) / (len(s) - 1)
    for c, a in zip(s, adv):
        pen = SVGPathPen(gs); gs[cmap[ord(c)]].draw(pen)
        if pen.getCommands():
            out.append(f'<path transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})" fill="{fill}" stroke="{fill}" stroke-width="{size*.016/k:.0f}" d="{pen.getCommands()}"/>')
        x += a + gap

def hexpts(cx, cy, r):
    return [(cx + r * math.sin(i*math.pi/3), cy - r * math.cos(i*math.pi/3)) for i in range(6)]
mx, my = 108, 92
fmt = lambda p: ' '.join(f'{x:.1f},{y:.1f}' for x, y in p)
out.append(f'<polygon points="{fmt(hexpts(mx,my,67))}" fill="#fff"/>')
t,ur,lr,b,ll,ul = hexpts(mx,my,35.5); m = (mx,my)
# dark base under the faces, so the white hexagon can't show through their shared edges
out.append(f'<polygon points="{fmt(hexpts(mx,my,35.5))}" fill="#121212"/>')
for pts, c in [([t,ur,m,ul], '#1a1a1a'), ([ul,m,b,ll], '#121212'), ([m,ur,lr,b], '#0a0a0a')]:
    out.append(f'<polygon points="{fmt(pts)}" fill="{c}"/>')

text('HYDROCARBON', 104, 198, 108, 500, '#ffffff')
text('FORGE', 54, 325, 160, 246, '#ffffff')
text('GAMES, MODS AND TINY TOOLS', 24, 283, 200, 330, '#c9b8cf')

(Path(__file__).parent / 'profile' / 'forge-banner.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300">\n' + '\n'.join(out) + '\n</svg>\n')
