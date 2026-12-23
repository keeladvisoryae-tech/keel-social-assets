# Thu 24 Dec 2026 extra Reel, v3 (simplified after Mohammed couldn't read the chart version).
# One object, one question, sound off: a big stack of cash vs a "SALARY DAY" block that slides in from frame 1.
# December bills take bundles off one at a time (one big word each). The block lands beside the stack and the
# stack is visibly too short: the gap glows red, "Short". Then: "Salaries are due. The cash isn't there." /
# "Check January's cash in December." / WhatsApp CTA. No numbers, no axes, no voiceover, no Keel Line.
# Usage: script OUTDIR [stills t1,t2,...]
import sys, os, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
B = '/mnt/project-files/Keel_Brand_Suite/'; F = B + '07_Source/Fonts/'
G = (12, 68, 54); IV = (247, 244, 236); BR = (173, 125, 76); INK = (20, 37, 29); GR = (115, 122, 118); RED = (178, 64, 48); GOLD = (236, 206, 160)
W, H, FPS, T = 1080, 1920, 30, 11.0
_fc = {}
def f(k, s):
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(F + {'serif': 'NotoSerifDisplay-Regular.ttf', 'serifi': 'NotoSerifDisplay-Italic.ttf', 'sans': 'NotoSans-Regular.ttf', 'bold': 'NotoSans-Bold.ttf'}[k], s)
    return _fc[(k, s)]
def clamp(x): return max(0.0, min(1.0, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
L = Image.open(B + '02_Logos/Keel_Primary_Logo.png').convert('RGBA').crop((73, 19, 1734, 863))
LOGO = L.resize((200, int(L.height * 200 / L.width)), Image.LANCZOS)

FLOOR = 1300; BH = 80; SX0, SX1 = 120, 500          # cash stack geometry
N0 = 9; NEED = 6                                    # bundles at start; bundles salary day needs
BLW = 310; BLH = NEED * BH                           # salary block = height of cash needed
BX_START, BX_LAND = 760, 522                         # block left edge, start -> landed
T_MOVE0, T_IMPACT = 0.2, 6.6
REMOVALS = [(1.1, 1, 'Rent'), (2.3, 1, 'Supplier bills'), (3.6, 2, 'December salaries'), (4.9, 1, 'Slow holiday week')]
FLY = 0.9

def bundle(w=SX1 - SX0, h=BH):
    b = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle([0, 2, w - 1, h - 3], 8, fill=(190, 211, 186, 255), outline=(120, 150, 118, 255), width=2)
    for yy in range(12, h - 8, 9): d.line([(10, yy), (w - 10, yy)], fill=(163, 189, 160, 255), width=2)
    d.rectangle([w // 2 - 50, 2, w // 2 + 50, h - 3], fill=BR + (255,))
    d.text((w // 2, h // 2), 'AED', font=f('bold', 28), fill=IV, anchor='mm')
    return b
BUNDLE = bundle()

def block(state):
    c = Image.new('RGBA', (BLW, BLH), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, BLW - 1, BLH + 20], 26, fill=G + (255,))
    d.text((BLW // 2, 78), 'SALARY', font=f('bold', 64), fill=IV, anchor='mm')
    d.text((BLW // 2, 150), 'DAY', font=f('bold', 64), fill=IV, anchor='mm')
    d.line([(60, 206), (BLW - 60, 206)], fill=BR, width=5)
    d.text((BLW // 2, 262), '28 Jan', font=f('serif', 56), fill=GOLD, anchor='mm')
    return c
BLOCK = block(0)

def stack_count(t):
    n = N0
    for tr, k, _ in REMOVALS:
        if t >= tr: n -= k
    return n

def text_alpha(t, a, b, fade=0.3):
    return clamp((t - a) / fade) * (1 - clamp((t - b) / fade)) if b else clamp((t - a) / fade)

def ctext(d, xy, s, font, fill, alpha, anchor='mm'):
    if alpha <= 0: return
    col = tuple(int(IV[i] + (fill[i] - IV[i]) * alpha) for i in range(3))
    d.text(xy, s, font=font, fill=col, anchor=anchor)

def base():
    im = Image.new('RGBA', (W, H), IV + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, FLOOR, W, FLOOR + 4], fill=(214, 208, 194))
    im.alpha_composite(LOGO, (W - 250, 120))
    return im
BASE = base()

def frame(t):
    im = BASE.copy(); d = ImageDraw.Draw(im)
    # headline: the question, then the answer after impact
    qa = 1 - clamp((t - T_IMPACT - 0.2) / 0.3)
    ctext(d, (W / 2, 360), 'Will the cash last', f('serif', 84), INK, qa)
    ctext(d, (W / 2, 460), 'until salary day?', f('serif', 84), INK, qa)
    aa = clamp((t - T_IMPACT - 0.45) / 0.35)
    ctext(d, (W / 2, 360), 'Salaries are due.', f('serif', 84), INK, aa)
    ctext(d, (W / 2, 460), "The cash isn't there.", f('serifi', 84), RED, aa)

    # cash stack
    shake = 0
    if t >= T_IMPACT: shake = int(10 * math.exp(-(t - T_IMPACT) * 9) * math.sin((t - T_IMPACT) * 70))
    n = stack_count(t)
    for i in range(n):
        im.alpha_composite(BUNDLE, (SX0 + shake, FLOOR - (i + 1) * BH))
    # flying bundles + big word
    top_before = N0
    for tr, k, word in REMOVALS:
        u = (t - tr) / FLY
        if 0 <= u <= 1:
            for j in range(k):
                level = top_before - 1 - j
                bx = SX0 - 40 - 520 * eo(u) - 60 * j; by = FLOOR - (level + 1) * BH - 240 * eo(u) + 60 * j * u
                rot = 18 * u + 6 * j
                b = BUNDLE.rotate(rot, expand=True, resample=Image.BICUBIC)
                a = np.array(b); a[..., 3] = (a[..., 3] * (1 - clamp((u - 0.5) / 0.5))).astype(np.uint8)
                im.alpha_composite(Image.fromarray(a), (int(bx), int(by)))
        wa = clamp((t - tr) / 0.2) * (1 - clamp((t - tr - 1.0) / 0.25))
        if wa > 0:
            ctext(d, (W / 2, 1440), '- ' + word, f('bold', 72), RED, wa)
        top_before -= k if t >= tr else 0

    # salary block slides in from frame 1
    m = (t - T_MOVE0) / (T_IMPACT - T_MOVE0)
    bx = BX_START + (BX_LAND - BX_START) * (clamp(m) ** 1.6)
    if t >= T_IMPACT: bx = BX_LAND + shake * 0.6
    im.alpha_composite(BLOCK, (int(bx), FLOOR - BLH))

    # gap after impact
    if t >= T_IMPACT:
        g = eo((t - T_IMPACT) / 0.35); top_stack = FLOOR - n * BH; top_need = FLOOR - BLH
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        pulse = 0.75 + 0.25 * math.sin((t - T_IMPACT) * 6)
        od.rectangle([SX0, top_need, SX1, top_stack], fill=RED + (int(70 * g * pulse),))
        x = SX0
        while x < SX1:
            od.line([(x, top_need), (min(x + 18, SX1), top_need)], fill=RED + (int(255 * g),), width=5); x += 30
        for yy in (top_need, top_stack):
            pass
        od.line([(SX0, top_need), (SX0, top_stack)], fill=RED + (int(200 * g),), width=4)
        od.line([(SX1, top_need), (SX1, top_stack)], fill=RED + (int(200 * g),), width=4)
        im.alpha_composite(ov); d = ImageDraw.Draw(im)
        ctext(d, ((SX0 + SX1) / 2, (top_need + top_stack) / 2), 'SHORT', f('bold', 72), RED, g)
        # impact ring
        ru = (t - T_IMPACT) / 0.6
        if ru < 1:
            ring = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring)
            r = 40 + 260 * eo(ru); cx, cy = BX_LAND - 15, FLOOR - BLH / 2
            rd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BR + (int(200 * (1 - ru)),), width=8)
            im.alpha_composite(ring); d = ImageDraw.Draw(im)

    # second line and CTA
    ctext(d, (W / 2, 1420), "Check January's cash", f('bold', 62), G, clamp((t - 8.1) / 0.35))
    ctext(d, (W / 2, 1495), 'in December.', f('bold', 62), G, clamp((t - 8.1) / 0.35))
    ca = clamp((t - 8.9) / 0.35)
    if ca > 0:
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        lift = int(20 * (1 - eo((t - 8.9) / 0.35)))
        od.rounded_rectangle([110, 1560 + lift, W - 110, 1650 + lift], 45, fill=G + (int(255 * ca),))
        im.alpha_composite(ov); d = ImageDraw.Draw(im)
        d.text((W / 2, 1605 + lift), 'Free Finance Health Check: WhatsApp link in bio', font=f('bold', 34), fill=IV if ca > 0.5 else G, anchor='mm')
        if t > 9.4:   # glint sweeping across the pill keeps the end moving
            q = ((t - 9.4) % 1.2) / 1.2; gx = 110 + (W - 220) * q
            gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
            gd.polygon([(gx - 30, 1650), (gx, 1560), (gx + 26, 1560), (gx - 4, 1650)], fill=(255, 255, 255, 70))
            im.alpha_composite(gl)

    # slow continuous push, one shot
    z = 1.0 + 0.045 * eio(t / T)
    if z > 1.001:
        im = im.resize((int(W * z), int(H * z)), Image.BILINEAR)
        ox, oy = (im.width - W) // 2, int((im.height - H) * 0.55)
        im = im.crop((ox, oy, ox + W, oy + H))
    return im.convert('RGB')

def audio(path):
    SR = 44100; n = int(SR * T); out = np.zeros(n); rng = np.random.default_rng(3)
    for tr, k, _ in REMOVALS:   # paper whoosh per removal
        s = int(tr * SR); L = int(0.35 * SR); idx = np.arange(min(L, n - s)) / SR
        out[s:s + len(idx)] += 0.12 * np.sin(np.pi * idx / 0.35) * rng.standard_normal(len(idx)) * k ** 0.5
    for i in range(int(T_IMPACT / 0.5)):   # soft ticks as the block approaches
        s = int((0.5 + i * 0.5) * SR); L = int(0.04 * SR); idx = np.arange(min(L, n - s)) / SR
        out[s:s + len(idx)] += 0.07 * np.exp(-idx * 90) * np.sin(2 * np.pi * 1700 * idx)
    s = int(T_IMPACT * SR); idx = np.arange(min(int(1.8 * SR), n - s)) / SR
    out[s:s + len(idx)] += 0.6 * np.exp(-idx * 10) * np.sin(2 * np.pi * 62 * idx) + 0.12 * np.exp(-idx * 3) * np.sin(2 * np.pi * 330 * idx)
    st = np.clip(np.stack([out, out], 1), -1, 1)
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()

if __name__ == '__main__':
    D = sys.argv[1]; os.makedirs(D, exist_ok=True)
    if len(sys.argv) > 2:
        for x in sys.argv[2].split(','): frame(float(x)).save(f'{D}/still_{x}.png')
        sys.exit()
    tmp = os.path.join(D, '_build'); os.makedirs(tmp, exist_ok=True)
    audio(f'{tmp}/sfx.wav')
    subprocess.run([sys.executable, os.path.join(HERE, 'make_focus_music.py'), f'{tmp}/music.wav', str(T)], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{tmp}/music.wav', '-i', f'{tmp}/sfx.wav', '-filter_complex',
                    '[0:a]aresample=48000,volume=0.5[m];[1:a]aresample=48000[s];[m][s]amix=inputs=2:duration=longest:normalize=0[a]',
                    '-map', '[a]', '-c:a', 'pcm_s16le', f'{tmp}/mix.wav'], check=True)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', f'{tmp}/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{D}/reel.mp4'], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)):
        fr = frame(i / FPS); p.stdin.write(fr.tobytes())
        if i == int(7.6 * FPS): fr.save(f'{D}/cover.png')
    p.stdin.close(); p.wait()
