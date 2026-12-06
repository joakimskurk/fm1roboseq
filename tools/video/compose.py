#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Joakim (joakimskurk)
"""The video's frames and sound (make video): the host's film of tools/video/take.txt, laid out at
1280 x 720 in the page's colours (the board's teal, mint lines, the robots' red and orange). The FM-1's screen (each
frame twice its size, pixel for pixel), its knobs turning, its buttons and keys pressed as the take did them and
their LEDs as the firmware lit them, the caption beside it; from the take's "@card" the end card (the logo, what it
is, its page) over the tail. The sound is the take's own, faded in and out and brought to about -15 LUFS by a gain
alone (its sample peak kept under -1 dBFS: nothing limited or clipped). The layout and the loudness are Star
Distroyer's tools/video/compose.py (joakimskurk/fm1stardistroyer), in RoboSeq's colours, on the host's film.

  python3 tools/video/compose.py TAKE.txt FILM VERSION OUT.mp4 [POSTER.jpg]

FILM is the host's film (build/X/roboseq FILM TAKE.txt 30): FILM-NNNNN.ppm (240 x 240), FILM-log.txt (a line a
frame: ms, the keys held, the key LEDs, the button LEDs, the seven knobs' positions) and FILM.wav (s16 stereo
44.1 kHz from ms 0). POSTER: the frame at the take's "@poster", also as a picture (the video's poster on the page).
Encodes with ffmpeg when there is one, else build/video/encode (encode.swift, a Mac). COMPOSE_STILLS=DIR: a still
1.5 s into each caption and into the end card, DIR/still-MS.png, to look at a cut without playing it."""
import math
import os
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
W, H, FPS, FS = 1280, 720, 30, 44100
BG, PANEL, LINE = (11, 35, 36), (15, 52, 51), (47, 106, 99)
MINT, TEXT, DIM = (143, 255, 209), (214, 240, 232), (112, 156, 148)
SCOUT, ECHO, YELLOW = (255, 102, 102), (255, 153, 0), (255, 204, 0)
WHITE = [0, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 19, 21, 23, 24, 26]   # the white keys among the 27, F3..G5
BLACK = [1, 3, 5, 8, 10, 13, 15, 17, 20, 22, 25]
ROW1, ROW2 = ["FX", "SCL", "ENV", "LFO", "EDIT", "GLO"], ["HOME", "SAVE", "ARP", "SEQ", "PLAY", "REC"]
LED = {"OCTDN": 0, "OCTUP": 1, "FX": 2, "SCL": 3, "ENV": 4, "LFO": 5, "EDIT": 6, "GLO": 7, "HOME": 8, "SAVE": 9,
       "ARP": 10, "SEQ": 11, "PLAY": 12, "REC": 13}
BTN = {v: k for k, v in LED.items()}             # (the host script's btn numbers are the LEDs' bits)
ENC = {0: "SELECT", 1: "ALGO", 6: "PRESETS", 2: "K1", 3: "K2", 4: "K3", 5: "K4"}
SX, SY = 400, 24                                 # the screen, 480 x 480


def font(size, bold=False):
    for path, idx in (("/System/Library/Fonts/Menlo.ttc", 1 if bold else 0),
                      ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono" + ("-Bold" if bold else "") + ".ttf", 0)):
        try:
            return ImageFont.truetype(path, size, index=idx)
        except OSError:
            pass
    return ImageFont.load_default(size)


def wrap(d, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + ([cur] if cur else [])


def read_take(path):
    """the take's captions [(from, to, title, text)], its card and poster ms, its end, its buttons [(from, to, name)]"""
    caps, card, poster, end, taps = [], None, None, None, []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"# @(\d+) (.+?) \| (.+)$", ln)
        if m:
            caps.append([int(m[1]), None, m[2], m[3]])
            continue
        m = re.match(r"# @(card|poster) (\d+)$", ln)
        if m:
            card, poster = (int(m[2]), poster) if m[1] == "card" else (card, int(m[2]))
            continue
        m = re.match(r"(\d+) (btn|end)\b\s*(\d*)", ln)
        if m and m[2] == "end":
            end = int(m[1])
        elif m:
            taps.append((int(m[1]), int(m[1]) + 160, BTN[int(m[3])]))
    if not caps or card is None or end is None:
        sys.exit(f"compose: {path} has no captions, no '# @card MS' or no end line")
    caps.sort()
    for a, b in zip(caps, caps[1:] + [[card]]):
        a[1] = b[0]
    return caps, card, poster, end, taps


def board():
    """the background: the page's teal, a board's faint squares"""
    bg = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(bg)
    for y in range(H):                           # (a little light from above)
        f = max(0.0, 1 - y / 460) * 0.5
        d.line([(0, y), (W, y)], fill=tuple(round(BG[i] + (PANEL[i] - BG[i] + 6) * f) for i in range(3)))
    for x in range(0, W, 48):
        d.line([(x, 0), (x, H)], fill=(15, 44, 45))
    for y in range(0, H, 48):
        d.line([(0, y), (W, y)], fill=(15, 44, 45))
    return bg


def logo(width):
    im = Image.open(ROOT / "assets/roboseq-logo.png").convert("RGBA")
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def end_card(version):
    """the last seconds: the logo, what it is, where it is"""
    bg = board()
    d = ImageDraw.Draw(bg)
    lg = logo(640)
    bg.paste(lg, ((W - lg.width) // 2, 200), lg)
    f, fb, fs, fu = font(22), font(22, True), font(16), font(22, True)
    y = 200 + lg.height + 40
    a, b = "A sequencer that plays like a board game, for the ", "M-VAVE FM-1"
    x = (W - d.textlength(a, font=f) - d.textlength(b, font=fb)) / 2
    d.text((x, y), a, font=f, fill=DIM)
    d.text((x + d.textlength(a, font=f), y), b, font=fb, fill=TEXT)
    u = "joakimskurk.github.io/fm1roboseq"
    d.text(((W - d.textlength(u, font=fu)) / 2, y + 62), u, font=fu, fill=MINT)
    v = f"free firmware · version {version}"
    d.text(((W - d.textlength(v, font=fs)) / 2, y + 106), v, font=fs, fill=DIM)
    return bg


def background(version):
    bg = board()
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rectangle([SX - 6, SY - 6, SX + 486, SY + 486], fill=MINT + (40,))
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    bg.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(bg)
    d.rectangle([SX - 4, SY - 4, SX + 483, SY + 483], fill=(0, 0, 0), outline=LINE, width=2)
    for cx, cy, sx, sy, col in ((SX - 12, SY - 12, 1, 1, SCOUT), (SX + 491, SY - 12, -1, 1, ECHO),
                                (SX - 12, SY + 491, 1, -1, SCOUT), (SX + 491, SY + 491, -1, -1, ECHO)):
        d.line([(cx, cy), (cx + 22 * sx, cy)], fill=col, width=3)   # (the splash's corners: Scout-7, Echo-3)
        d.line([(cx, cy), (cx, cy + 22 * sy)], fill=col, width=3)
    lg = logo(330)
    bg.paste(lg, (32, 40), lg)
    f, fb = font(15), font(15, True)
    d.text((32, 40 + lg.height + 14), "A sequencer that plays like a", font=f, fill=DIM)
    d.text((32, 40 + lg.height + 34), "board game, for the ", font=f, fill=DIM)
    d.text((32 + d.textlength("board game, for the ", font=f), 40 + lg.height + 34), "M-VAVE FM-1", font=fb, fill=TEXT)
    fs = font(12)
    for i, ln in enumerate(["The firmware's own screen and sound:", "its code, built for a computer and",
                            f"played by a script ({version})."]):
        d.text((32, 446 + 17 * i), ln, font=fs, fill=DIM)
    return bg


def dial(d, cx, cy, label, angle, hot, f):
    col = MINT if hot else LINE
    d.ellipse([cx - 25, cy - 25, cx + 25, cy + 25], fill=PANEL, outline=col, width=2)
    a = math.radians(angle - 90)
    d.line([(cx + 7 * math.cos(a), cy + 7 * math.sin(a)), (cx + 21 * math.cos(a), cy + 21 * math.sin(a))],
           fill=MINT if hot else TEXT, width=3)
    tw = d.textlength(label, font=f)
    d.text((cx - tw / 2, cy - 46), label, font=f, fill=MINT if hot else DIM)


def button(d, g, box, label, down, lit, f):
    x0, y0, x1, y1 = box
    dy = 2 if down else 0
    d.rounded_rectangle([x0, y0 + dy, x1, y1 + dy], radius=6, width=2, outline=MINT if down else LINE,
                        fill=MINT if down else PANEL)
    if lit:
        g.rounded_rectangle([x0 - 3, y0 - 3 + dy, x1 + 3, y1 + 3 + dy], radius=8, fill=MINT + (120,))
        d.rounded_rectangle([x0 + 6, y0 + 5 + dy, x0 + 16, y0 + 9 + dy], radius=2, fill=(200, 255, 235))
    tw = d.textlength(label, font=f)
    d.text(((x0 + x1 - tw) / 2, y0 + 13 + dy), label, font=f, fill=BG if down else TEXT)


def k_weight(x):
    """ITU-R BS.1770's K-weighting at 44.1 kHz: a high shelf +4 dB, a high pass at 38 Hz"""
    A = 10 ** (3.99984385397 / 40)
    w = 2 * math.pi * 1681.9744509555319 / FS
    c, al = math.cos(w), math.sin(w) / (2 * 0.7071752369554193)
    a0 = (A + 1) - (A - 1) * c + 2 * math.sqrt(A) * al
    s = (A * ((A + 1) + (A - 1) * c + 2 * math.sqrt(A) * al) / a0, -2 * A * ((A - 1) + (A + 1) * c) / a0,
         A * ((A + 1) + (A - 1) * c - 2 * math.sqrt(A) * al) / a0, 2 * ((A - 1) - (A + 1) * c) / a0,
         ((A + 1) - (A - 1) * c - 2 * math.sqrt(A) * al) / a0)
    w = 2 * math.pi * 38.13547087613982 / FS
    c, al = math.cos(w), math.sin(w) / (2 * 0.5003270373253953)
    a0 = 1 + al
    hp = ((1 + c) / 2 / a0, -(1 + c) / a0, (1 + c) / 2 / a0, -2 * c / a0, (1 - al) / a0)
    out = []
    for ch in x.T:
        for b0, b1, b2, a1, a2 in (s, hp):
            y = np.empty_like(ch)
            z1 = z2 = 0.0
            for i, v in enumerate(ch.tolist()):
                o = b0 * v + z1
                z1 = b1 * v - a1 * o + z2
                z2 = b2 * v - a2 * o
                y[i] = o
            ch = y
        out.append(ch)
    return np.stack(out, axis=1)


def lufs(x):
    """integrated loudness, gated (BS.1770-4: 400 ms blocks, 75 % overlap, -70 LUFS and -10 LU gates)"""
    k = k_weight(x)
    n, hop = int(0.4 * FS), int(0.1 * FS)
    blocks = np.array([(k[i:i + n] ** 2).mean(axis=0).sum() for i in range(0, len(k) - n, hop)])
    lk = -0.691 + 10 * np.log10(blocks + 1e-12)
    g = blocks[lk > -70]
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g = blocks[(lk > -70) & (lk > rel)]
    return -0.691 + 10 * np.log10(g.mean())


def the_sound(wav, t0, dur, caps):
    """the film's sound from its ms t0, dur s long, faded in and out, its gain to about -15 LUFS (its sample peak
    under -1 dBFS: a gain alone, nothing limited); each caption's part measured (its level, its quietest second)"""
    with wave.open(str(wav)) as wv:
        if (wv.getnchannels(), wv.getsampwidth(), wv.getframerate()) != (2, 2, FS):
            sys.exit(f"compose: {wav} is not s16 stereo {FS} Hz")
        x = np.frombuffer(wv.readframes(wv.getnframes()), dtype="<i2").reshape(-1, 2).astype(np.float64) / 32768
    i0, n = round(t0 * FS / 1000), round(dur * FS)
    x = x[i0:i0 + n]
    x = np.concatenate([x, np.zeros((n - len(x), 2))])
    loud = lufs(x) if len(x) > FS else -15.0
    peak = 20 * math.log10(np.abs(x).max() + 1e-12)
    gain = min(-15.0 - loud, -1.0 - peak)
    x *= 10 ** (gain / 20)
    fi, fo = min(round(0.3 * FS), len(x) // 2), min(round(0.9 * FS), len(x) // 2)
    x[:fi] *= np.linspace(0, 1, fi)[:, None]
    x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    print(f"compose: the sound {loud:.1f} LUFS, peak {peak:.1f} dBFS, gain {gain:+.1f} dB -> {loud + gain:.1f} LUFS, "
          f"peak {peak + gain:.1f} dBFS")
    for c in caps:
        s0, s1 = max(0, round((c[0] - t0) * FS / 1000)), min(len(x), round((c[1] - t0) * FS / 1000))
        if s1 - s0 < FS:
            continue
        y = x[s0:s1]
        sec = [20 * math.log10(math.sqrt((x[i:i + FS] ** 2).mean()) + 1e-12) for i in range(s0, s1 - FS + 1, FS // 2)]
        print(f"compose:   {c[2]:<10} {20 * math.log10(math.sqrt((y ** 2).mean()) + 1e-12):6.1f} dB RMS, "
              f"its quietest second {min(sec):6.1f}")
    return x


def write_wav(path, x):
    with wave.open(str(path), "wb") as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(FS)
        wv.writeframes((np.clip(x, -1, 32767 / 32768) * 32768).round().astype("<i2").tobytes())


def main(take_path, film, version, out, poster=None):
    caps, card, poster_ms, end, taps = read_take(take_path)
    stills = os.environ.get("COMPOSE_STILLS")     # (a folder: a still 1.5 s into each caption and the card, to look at)
    rows = []
    for ln in Path(film + "-log.txt").read_text().splitlines():
        p = [int(v) for v in ln.split()]
        rows.append(p)
    frames = [(k, r) for k, r in enumerate(rows) if r[0] <= end and Path(f"{film}-{k:05d}.ppm").exists()]
    if len(frames) < FPS:
        sys.exit(f"compose: {film}: {len(frames)} frames")
    t0, dur = frames[0][1][0], len(frames) / FPS

    tmp = Path(out).with_suffix(".tmp.wav")
    write_wav(tmp, the_sound(film + ".wav", t0, dur, caps))

    if shutil.which("ffmpeg"):
        enc = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
               str(FPS), "-i", "-", "-i", str(tmp), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
               "-crf", "24", "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
               "-movflags", "+faststart", str(out)]
    else:
        tool = ROOT / "build/video/encode"
        if not tool.exists():
            subprocess.run(["swiftc", "-O", str(ROOT / "tools/video/encode.swift"), "-o", str(tool)], check=True)
        enc = [str(tool), str(W), str(H), str(FPS), str(len(frames)), str(tmp), str(out)]
    ff = subprocess.Popen(enc, stdin=subprocess.PIPE)

    bg, cardim = background(version), end_card(version)
    f11, f12, f13 = font(11, True), font(12, True), font(13, True)
    ftitle, fline = font(30, True), font(17)
    KW, KX, KY, KH, BW, BH = 56, (W - 16 * 56) // 2, 532, 160, 34, 98
    xs = {k: KX + i * KW for i, k in enumerate(WHITE)}
    xs.update({k: KX + (WHITE.index(k - 1) + 1) * KW - BW // 2 - 2 for k in BLACK})
    boxes = {n: (906 + i * 57, 350, 906 + i * 57 + 50, 390) for i, n in enumerate(ROW1)}
    boxes.update({n: (906 + i * 57, 400, 906 + i * 57 + 50, 440) for i, n in enumerate(ROW2)})
    boxes.update({"OCTDN": (32, 380, 122, 420), "OCTUP": (132, 380, 222, 420)})
    names = {"OCTDN": "OCT−", "OCTUP": "OCT+"}
    dials = {2: (940, 260), 3: (1023, 260), 4: (1106, 260), 5: (1189, 260), 0: (72, 290), 1: (167, 290), 6: (262, 290)}
    moved = {e: -10_000 for e in ENC}             # (each knob's last turn: it shows mint a moment after)
    last = rows[0][4:11]
    for n, (k, r) in enumerate(frames):
        t, held, kled, bled, pos = r[0], r[1], r[2], r[3], r[4:11]
        nxt = frames[n + 1][1][0] if n + 1 < len(frames) else t + 1000 // FPS + 1   # (the frame shows t..nxt)
        for e in ENC:
            if pos[e] != last[e]:
                moved[e] = t
        last = pos
        fr = bg.copy()
        fr.paste(Image.open(f"{film}-{k:05d}.ppm").convert("RGB").resize((480, 480), Image.NEAREST), (SX, SY))
        lay, gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl, dg = ImageDraw.Draw(lay), ImageDraw.Draw(gl)
        down = {nm for a, b, nm in taps if a <= t < b}
        cap = next((c for c in caps if c[0] <= t < c[1]), None)
        if cap:
            a = min(1.0, (t - cap[0]) / 250)
            mix = lambda c: tuple(round(BG[i] + (c[i] - BG[i]) * a) for i in range(3))  # noqa: E731
            dl.text((906, 40), cap[2], font=ftitle, fill=mix(MINT))
            dl.line([(906, 84), (946, 84)], fill=mix(YELLOW), width=3)
            for i, ln in enumerate(wrap(dl, cap[3], fline, 340)):
                dl.text((906, 98 + 24 * i), ln, font=fline, fill=mix(TEXT))
        for e, (cx, cy) in dials.items():        # (a detent 15 degrees)
            dial(dl, cx, cy, ENC[e], (pos[e] * 15) % 360, t - moved[e] < 350, f12)
        for name, box in boxes.items():
            button(dl, dg, box, names.get(name, name), name in down, bled >> LED[name] & 1,
                   f11 if len(name) > 3 else f13)
        for kk in WHITE + BLACK:                 # (the black over the white)
            black, x0 = kk in BLACK, xs[kk]
            w, h = (BW, BH) if black else (KW - 4, KH)
            on = held >> kk & 1
            dy = 3 if on else 0
            dl.rounded_rectangle([x0 + 2, KY + dy, x0 + w, KY + h + dy], radius=6, width=2,
                                 fill=MINT + (255,) if on else (6, 18, 19, 255) if black else (20, 58, 56, 255),
                                 outline=MINT + (255,) if on else (60, 120, 112, 255))
            if kled >> kk & 1:
                cx, cy = x0 + 2 + w // 2, KY + dy + (h - 20 if black else h - 34)
                dg.ellipse([cx - 22, cy - 14, cx + 22, cy + 14], fill=MINT + (180,))
                dl.rounded_rectangle([cx - 12, cy - 4, cx + 12, cy + 4], radius=4, fill=(220, 255, 240, 255))
        gl = gl.filter(ImageFilter.GaussianBlur(7))
        fr.paste(gl, (0, 0), gl)
        fr.paste(lay, (0, 0), lay)
        if t >= card:                            # (the end card over the tail)
            fr = Image.blend(fr, cardim, min(1.0, (t - card) / 700))
        if poster and poster_ms is not None and t <= poster_ms < nxt:
            fr.save(poster, quality=88, optimize=True)
        if stills and any(t <= c[0] + 1500 < nxt for c in caps + [[card]]):
            fr.save(f"{stills}/still-{t:05d}.png")
        fade = min(1.0, n / 9, (len(frames) - 1 - n) / 24)
        if fade < 1.0:
            fr = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), fr, max(0.0, fade))
        ff.stdin.write(fr.tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("compose: the encoder failed")
    tmp.unlink()
    print(f"compose: {out}: {len(frames)} frames from {t0} ms, {dur:.1f} s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) not in (4, 5):
        sys.exit(__doc__)
    main(*a)
