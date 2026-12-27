"""Draws the images used in the profile README. Run: python build.py <Archivo variable font .woff2> <outdir> icons.json
Text is converted to outlines, so the images look the same on every device."""
import math, sys, random, io
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
FONT, OUT = sys.argv[1], sys.argv[2]
BLACK, DEEP, GREEN, MID, SAGE, CREAM, GOLD = '#070B09', '#0D1713', '#1B3329', '#2F5F4B', '#A8C2B4', '#FAF6EC', '#E8C97A'
_c = {}
def face(w, wd):
    if (w, wd) not in _c:
        f = instancer.instantiateVariableFont(TTFont(FONT), {'wght': w, 'wdth': wd}); f.flavor = None
        b = io.BytesIO(); f.save(b); _c[w, wd] = (f, f.getGlyphSet(), hb.Font(hb.Face(b.getvalue())))
    return _c[w, wd]
def text(s, x, y, size, fill, w=400, wd=100, anchor='start', track=0):
    f, gs, hf = face(w, wd); buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(hf, buf)
    k = size / f['head'].unitsPerEm; order = f.getGlyphOrder()
    width = sum(p.x_advance * k + track for p in buf.glyph_positions) - track
    if anchor == 'end': x -= width
    d = []
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(gs, ntos=lambda v: ('%.1f' % v).rstrip('0').rstrip('.'))
        gs[order[i.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + p.x_offset * k, y))); d.append(pen.getCommands()); x += p.x_advance * k + track
    return f'<path fill="{fill}" d="{"".join(d)}"/>', width
def svg(w, h, label, body, defs='', style=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><title>{label}</title>'
            f'<defs>{defs}</defs><style>{style}</style>{body}</svg>')
def save(n, s): open(f'{OUT}/{n}.svg', 'w', encoding='utf-8').write(s); print(n, len(s) // 1024, 'KB')

# ---------- header: a charged particle circling a tokamak, after the Lorentz force project ----------
def header():
    W, H, cx, cy, S, R, r, tilt, roll = 900, 320, 705, 160, 122, 1, .42, math.radians(50), math.radians(-16)
    def P(u, v, rr=r):
        x, y, z = (R + rr * math.cos(v)) * math.cos(u), (R + rr * math.cos(v)) * math.sin(u), rr * math.sin(v)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        x, y = x * math.cos(roll) - y * math.sin(roll), x * math.sin(roll) + y * math.cos(roll)
        return cx + S * x, cy + S * y, z
    path = lambda pts: 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b, _ in pts)
    b = [f'<rect width="{W}" height="{H}" rx="14" fill="url(#bg)"/>', f'<rect width="{W}" height="{H}" rx="14" fill="url(#glow)"/>']
    for i in range(34):
        u = 2 * math.pi * i / 34; pts = [P(u, 2 * math.pi * j / 36) for j in range(37)]; z = sum(p[2] for p in pts) / 37
        b.append(f'<path d="{path(pts)}" fill="none" stroke="#5FA585" stroke-width=".9" opacity="{.16 + .55 * (z + 1) / 2:.2f}"/>')
    for j in range(9):
        b.append(f'<path d="{path([P(2 * math.pi * i / 90, 2 * math.pi * j / 9) for i in range(91)])}" fill="none" stroke="#5FA585" stroke-width=".7" opacity=".22"/>')
    N = 900; hx = [P(2 * math.pi * 2 * i / N, 2 * math.pi * 11 * i / N, .27) for i in range(N + 1)]
    d = path(hx)
    b.append(f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="1" opacity=".30"/>')
    b.append(f'<path class="t" pathLength="1000" d="{d}" fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="70 930"/>')
    b.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#fade)"/>')
    b.append(text('Diego Gallo', 44, 156, 78, CREAM, 720, 106)[0])
    b.append(text('Computer Science student', 47, 206, 28, GOLD, 500)[0])
    b.append(text('Tecnológico de Monterrey', 47, 242, 28, SAGE, 400)[0])
    defs = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2=".6"><stop offset="0" stop-color="{BLACK}"/><stop offset=".5" stop-color="{DEEP}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>'
            f'<radialGradient id="glow" cx=".74" cy=".5" r=".42"><stop offset="0" stop-color="{MID}" stop-opacity=".55"/><stop offset="1" stop-color="{MID}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="fade"><stop offset=".45" stop-color="{BLACK}" stop-opacity=".85"/><stop offset=".62" stop-color="{BLACK}" stop-opacity="0"/></linearGradient>')
    st = '.t{animation:o 16s linear infinite}@keyframes o{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}@media(prefers-reduced-motion:reduce){.t{animation:none}}'
    save('header', svg(W, H, 'Diego Gallo, Computer Science student at Tecnológico de Monterrey', ''.join(b), defs, st))

# ---------- project cards: every dot is one team, participant, project or test ----------
CW, CH, M, BAND = 670, 396, 36, 128
def grid(n, lit, cols, rad):
    rows = math.ceil(n / cols); g = min((CW - 2 * M - 2 * rad) / max(cols - 1, 1), (BAND - 34 - 2 * rad) / max(rows - 1, 1)) if rows > 1 else (CW - 2 * M - 2 * rad) / (cols - 1)
    gx = (CW - 2 * M - 2 * rad) / (cols - 1); gy = (BAND - 36 - 2 * rad) / max(rows - 1, 1) if rows > 1 else 0
    off = d = ''
    for i in range(n):
        x, y = M + rad + (i % cols) * gx, 34 + rad + (i // cols) * gy
        c = f'M{x - rad:.1f} {y:.1f}a{rad} {rad} 0 1 0 {2 * rad} 0a{rad} {rad} 0 1 0 {-2 * rad} 0'
        if i in lit: d += c
        else: off += c
    return f'<path fill="{MID}" d="{off}"/><path fill="{GOLD}" d="{d}"/>'
def hand():
    p = [(0, 0), (34, -10), (62, -30), (82, -52), (100, -70), (34, -66), (42, -98), (46, -118), (49, -136), (10, -72), (10, -108), (10, -130), (10, -148), (-13, -68), (-18, -100), (-21, -120), (-23, -136), (-34, -58), (-45, -80), (-52, -95), (-58, -108)]
    e = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15), (15, 16), (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)]
    out = ''
    for k, (ox, gold) in enumerate([(90, 0), (240, 0), (390, 1), (540, 0)]):
        a = math.radians([-20, -8, 4, 18][k]); s = .68
        q = [(ox + s * (x * math.cos(a) - y * math.sin(a)), 132 + s * (x * math.sin(a) + y * math.cos(a))) for x, y in p]
        out += f'<path fill="none" stroke="{GOLD if gold else MID}" stroke-width="2" opacity="{.7 if gold else 1}" d="' + ''.join(f'M{q[i][0]:.1f} {q[i][1]:.1f}L{q[j][0]:.1f} {q[j][1]:.1f}' for i, j in e) + '"/>'
        out += f'<path fill="{GOLD if gold else "#4C8A6F"}" d="' + ''.join(f'M{x - 3.6:.1f} {y:.1f}a3.6 3.6 0 1 0 7.2 0a3.6 3.6 0 1 0 -7.2 0' for x, y in q) + '"/>'
    return out
def hist():
    h = [1, 2, 4, 7, 11, 15, 18, 19, 17, 14, 10, 7, 5, 3, 2, 1, 1]; bw = (CW - 2 * M) / len(h); top = 19
    return ''.join(f'<rect x="{M + i * bw:.1f}" y="{BAND - v / top * 92:.1f}" width="{bw - 5:.1f}" height="{v / top * 92:.1f}" rx="2" fill="{GOLD if v == top else MID}"/>' for i, v in enumerate(h))
def card(name, art, title, result, lines, tech, label):
    b = [f'<rect x="1" y="1" width="{CW - 2}" height="{CH - 2}" rx="18" fill="url(#g)" stroke="{MID}" stroke-opacity=".55" stroke-width="2"/>', art]
    for s, y, z, c, w, wd in [(title, 194, 40, CREAM, 680, 104), (result, 232, 27, GOLD, 520, 100)] + [(l, 278 + 33 * i, 26, '#D5E0D9', 400, 100) for i, l in enumerate(lines)] + [(tech, 362, 23, '#86AD9A', 450, 100)]:
        p, wid = text(s, M, y, z, c, w, wd); assert wid <= CW - 2 * M, (s, wid); b.append(p)
    save(name, svg(CW, CH + 14, label, ''.join(b), f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GREEN}"/><stop offset=".55" stop-color="{DEEP}"/><stop offset="1" stop-color="{BLACK}"/></linearGradient>'))
def cards():
    card('matchup', grid(30, {0}, 15, 11), 'MatchUp', '1st of 30 teams, Capital One Sprint', ['Pick-up sports app built in 8 hours. I designed', 'the database schema and the live match chat.'], 'Next.js, Supabase, PostgreSQL', 'MatchUp: 1st of 30 teams at the Capital One Sprint')
    random.seed(4)
    card('hackmty2025', grid(1000, {544, 545, 628, 629}, 84, 2.3), 'HackMTY 2025', 'Best Use of Snowflake API, 1,000+ people', ['Demand planning for airline catering. I built the', 'landing page and a voice assistant prototype.'], 'FastAPI, Snowflake, Gemini, ElevenLabs', 'HackMTY 2025: won Best Use of Snowflake API')
    card('sorty', grid(51, {1}, 17, 10), 'Sorty', '2nd of 50+ projects, Best IoT Project', ['A bin that sees trash and opens the right lid.', 'I led the team of 5 and wrote a Flask API for it.'], 'Python, Flask, MySQL, ESP32-CAM', 'Sorty: 2nd of more than 50 projects, Best IoT Project')
    card('hackmty2026', grid(295, set(range(157)), 59, 3.9), 'HackMTY 2026', 'I wrote 157 of its 295 automated tests', ['Cash flow app for small businesses. I also built', 'its React onboarding and set up its CI checks.'], 'React, FastAPI, pytest, GitHub Actions', 'HackMTY 2026: cash flow app, 157 of 295 automated tests')
    card('enlaza', hand(), 'Enlaza', 'Learn Colombian Sign Language by signing', ['Your camera checks each sign as you practice.', 'The video never leaves your device.'], 'React, TypeScript, MediaPipe', 'Enlaza: learn Colombian Sign Language by signing')
    card('csv-analyzer', hist(), 'CSV-Analyzer', 'C++20, used on files of up to 619K rows', ['Detects column types on its own. I wrote the', 'statistics, the histograms and the reports.'], 'C++20, STL, std::variant', 'CSV-Analyzer: a C++20 tool used on files of up to 619K rows')

def badges():
    import json
    for slug, (name, p) in json.load(open(sys.argv[3])).items():
        t, w = text(name, 45, 26.5, 18, CREAM, 560); W = w + 60
        save('tools/' + slug, svg(round(W), 46, name, f'<rect x=".75" y=".75" width="{round(W) - 1.5}" height="38.5" rx="8" fill="{DEEP}" stroke="{MID}" stroke-width="1.5"/><g transform="translate(14 9.5) scale(.875)"><path fill="{GOLD}" d="{p}"/></g>{t}'))
header(); cards()
if len(sys.argv) > 3: badges()
