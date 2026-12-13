#!/usr/bin/env python3
"""Generates the two animated SVG graphics of the README (standard library only).
Run:  python3 make_assets.py   ->  banner.svg, stack-decoder.svg"""
import os, random, struct
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = "Consolas,'SFMono-Regular','Courier New',monospace"
SANS = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
G, LG, AMB, RED, CYAN, VIO, WHITE = '#22c55e', '#86efac', '#fbbf24', '#f43f5e', '#22d3ee', '#a78bfa', '#f0fdf4'

STYLE = '''<style>
@keyframes fall{0%{transform:translateY(-120px);opacity:0}15%{opacity:.9}100%{transform:translateY(520px);opacity:0}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes reveal{0%,20%{opacity:0;transform:translateX(-8px)}45%,100%{opacity:1;transform:translateX(0)}}
@keyframes sweep{0%{transform:translateX(-260px)}100%{transform:translateX(1500px)}}
.rain{animation:fall 7s linear infinite}
.cur{animation:blink 1s steps(1) infinite}
.pulse{animation:pulse 1.8s ease-in-out infinite}
.rv1{animation:reveal 6s ease-out infinite}.rv2{animation:reveal 6s ease-out -1s infinite}.rv3{animation:reveal 6s ease-out -2s infinite}
.sweep{animation:sweep 8s linear infinite}
</style>'''

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def text(x, y, s, size=14, fill='#d1fae5', weight='normal', anchor='start', family=MONO, spacing=0, cls=''):
    sp = ' letter-spacing="%s"' % spacing if spacing else ''
    c = ' class="%s"' % cls if cls else ''
    return '<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s"%s%s>%s</text>' % (x, y, family, size, weight, fill, anchor, sp, c, esc(s))
def pill(x, y, w, h, label, fill, tc='#04130a', size=12):
    return '<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s"/>' % (x, y, w, h, h // 2, fill) + text(x + w / 2, y + h / 2 + size * 0.35, label, size, tc, 'bold', 'middle')
def defs():
    return ('<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#03110a"/><stop offset="1" stop-color="#0b1a12"/></linearGradient>'
            '<linearGradient id="sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22c55e" stop-opacity="0"/><stop offset="0.5" stop-color="#22c55e" stop-opacity="0.14"/><stop offset="1" stop-color="#22c55e" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22c55e" stop-opacity="0"/><stop offset="1" stop-color="#22c55e" stop-opacity="0.9"/></linearGradient></defs>')
def svg(w, h, body):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img">\n%s\n%s\n<rect width="%d" height="%d" rx="18" fill="url(#bg)"/>\n%s\n</svg>\n' % (w, h, w, h, STYLE, defs(), w, h, body)

def banner():
    W, H = 1200, 440
    r = random.Random(11)
    b = []
    # falling hex columns on the right half
    for i in range(22):
        x = 640 + i * 26
        col = ''.join(r.choice('0123456789abcdef') + ('\n' if False else '') for _ in range(9))
        for j, ch in enumerate(col):
            b.append('<text x="%d" y="%d" font-family="%s" font-size="17" fill="%s" opacity="0.55" class="rain" style="animation-delay:%.1fs;animation-duration:%.1fs">%s</text>' % (x, 40 + j * 24, MONO, G, -r.random() * 7, 5 + r.random() * 4, ch))
    b.append('<rect x="0" y="0" width="1200" height="440" fill="url(#bg)" opacity="0.55"/>')
    b.append('<rect x="0" y="0" width="260" height="%d" fill="url(#sw)" class="sweep"/>' % H)
    b.append(text(58, 100, 'REVERSE', 74, G, '800', 'start', SANS, 6))
    b.append(text(58, 168, 'FIVE CRACKMES', 46, WHITE, '800', 'start', SANS, 3))
    b.append(text(60, 214, 'strings, Ghidra, a one-byte patch, a stack-built password', 20, '#bbf7d0', 'normal', 'start', SANS))
    b.append(text(60, 242, 'and an encryptor reproduced in Python.', 20, '#bbf7d0', 'normal', 'start', SANS))
    x = 60
    for lab, col, w in (('LEVEL 0', G, 100), ('LEVEL 1', CYAN, 100), ('LEVEL 2', AMB, 100), ('LEVEL 3', VIO, 100), ('LEVEL 4', RED, 100)):
        b.append(pill(x, 280, w, 30, lab, col, '#04130a', 12)); x += w + 10
    b.append(pill(60, 324, 220, 30, 'STATIC ANALYSIS ONLY', LG, '#04130a', 12))
    b.append('<circle cx="304" cy="339" r="6" fill="%s" class="pulse"/>' % G)
    b.append(text(318, 344, 'patched copy disassembled, never run', 13, '#bbf7d0', 'bold'))
    b.append(text(60, 400, '$ ', 16, G, 'bold'))
    b.append(text(78, 400, 'objdump -d -M intel Level-2.exe', 16, '#d1fae5'))
    b.append('<rect x="428" y="386" width="10" height="18" fill="%s" class="cur"/>' % G)
    b.append(text(60, 428, 'exploitcartel', 14, '#4b7a5e', 'bold'))
    return svg(W, H, '\n'.join(b))

def le_text(d):
    return struct.pack('<I', d)

def decoder():
    W, H = 1000, 850
    b = [text(40, 50, 'LITTLE-ENDIAN DECODER', 24, WHITE, '800', 'start', SANS, 3),
         text(40, 78, 'a constant written to the stack is read back to front: the lowest byte comes first in memory', 15, '#86a894', 'normal', 'start', SANS)]
    groups = [('LEVEL 2: the key is built from five constants', AMB, [0x315f334c, 0x30325f73, 0x68545f74, 0x314c5f33, 0x743133]),
              ('LEVEL 3: the stored password is two dwords and a word', VIO, [0x634d4854, 0x4c2d6674, 0x34]),
              ('LEVEL 4: the plaintext is six dwords and a word', RED, [0x6e616c41, 0x72755420, 0x20676e69, 0x20736157, 0x65472061, 0x7375696e, 0x65])]
    y = 112
    cls = 0
    for title, col, vals in groups:
        b.append('<rect x="30" y="%d" width="940" height="%d" rx="14" fill="#0a1f14" stroke="%s" stroke-opacity="0.55"/>' % (y - 24, 44 + len(vals) * 34, col))
        b.append(text(52, y, title, 14, col, 'bold'))
        yy = y + 32
        for v in vals:
            n = 2 if v <= 0xffff else 4
            raw = struct.pack('<H', v) if n == 2 else struct.pack('<I', v)
            shown = ''.join(chr(c) if 32 <= c < 127 else '.' for c in raw)
            c = 'rv%d' % (1 + cls % 3); cls += 1
            b.append(text(56, yy, '0x%0*x' % (n * 2, v), 17, '#d1fae5', 'bold'))
            b.append(text(220, yy, '->', 17, '#4b7a5e', 'bold'))
            b.append('<g class="%s">' % c)
            bx = 262
            for k, byte in enumerate(raw):
                b.append('<rect x="%d" y="%d" width="86" height="26" rx="6" fill="#04130a" stroke="%s"/>' % (bx + k * 94, yy - 19, col))
                b.append(text(bx + k * 94 + 43, yy - 1, '%02x' % byte, 15, '#bbf7d0', 'normal', 'middle'))
            b.append('</g>')
            b.append('<g class="%s">' % c)
            b.append(text(680, yy, '=>', 17, '#4b7a5e', 'bold'))
            for k, chv in enumerate(shown):
                b.append('<rect x="%d" y="%d" width="34" height="26" rx="6" fill="%s" fill-opacity="0.9"/>' % (730 + k * 40, yy - 19, col))
                b.append(text(730 + k * 40 + 17, yy - 1, chv, 17, '#04130a', 'bold', 'middle'))
            b.append('</g>')
            yy += 34
        y = yy + 36
    b.append(text(40, H - 28, 'bytes are shown in memory order; the text on the right is what the program sees', 13, '#86a894', 'normal', 'start', SANS))
    return svg(W, H, '\n'.join(b))

if __name__ == '__main__':
    for n, f in (('banner.svg', banner), ('stack-decoder.svg', decoder)):
        open(os.path.join(HERE, n), 'w', encoding='utf-8').write(f()); print('wrote', n)
