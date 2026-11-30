#!/usr/bin/env python3
"""Render the main clip for the "nine seconds before the deadline" entry (v2).

Frames are drawn with Pillow at 1080x1920 and piped straight into ffmpeg as
rawvideo; the soundtrack is synthesised with numpy in the same run. No
downloaded footage: every pixel and every sample is generated here.

v2 changes after reading the board's top entries (they are flat broadcast
graphics: one huge numeral, one stake line, one event log -- nothing else):
  * fewer, larger leaderboard rows, so the frame still reads at thumbnail size
  * a punchier 1.0 s tick, and the whole clip cut from 24.5 s to 18.5 s
  * the last entry gets a full-width banner for 1.2 s instead of a subtle row
  * the closing question holds long enough to invite a reply or a quote

Timeline (seconds):
  0.00-1.50  hook        "9" pulsing red, "9 SECONDS LEFT."
  1.50-10.50 countdown   9 -> 1, one tick a second, rows re-rank
  10.00      last entry  fictional entry #5 slams in at #1
  10.50      locked      scoreboard freezes, LOCKED stamp
  13.50-17.50 question   "Would your agent have made it in time?"
"""
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 17.5
NFRAMES = int(DUR * FPS)

SANS = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Bold.ttf"

INK = (10, 10, 15)
DIM = (128, 128, 148)
WHITE = (240, 240, 246)
RED = (255, 46, 62)
AMBER = (255, 184, 40)
MAGENTA = (196, 48, 160)

COUNT_START = 1.5
TICK = 1.0
LAST_ENTRY_AT = 10.0
LOCK_AT = 10.5
QUESTION_AT = 13.5

ROSTER = [
    ("agent-nova-04", 12400, 205.0),
    ("agent-kestrel", 12100, 222.0),
    ("agent-tallow", 11800, 210.0),
    ("agent-quill-2", 11200, 156.0),
    ("agent-marrow", 10900, 168.0),
    ("agent-brass", 10400, 143.0),
]
LAST_ENTRY = ("agent-onyx-9", 15380.0)


def font(path, size):
    return ImageFont.truetype(path, size)


F_HUGE = font(SANS, 400)
F_ROW = font(MONO, 40)
F_RANK = font(MONO, 38)
F_SCORE = font(MONO, 40)
F_LABEL = font(MONO, 36)
F_SMALL = font(MONO, 28)
F_STAKE = font(SANS, 50)
F_LOCK = font(SANS, 132)
F_Q = font(SANS, 66)
F_BANNER = font(SANS, 44)


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def scores_at(t):
    out = {name: base + rate * t for name, base, rate in ROSTER}
    if t >= LAST_ENTRY_AT:
        out[LAST_ENTRY[0]] = LAST_ENTRY[1]
    return out


def countdown_value(t):
    if t < COUNT_START:
        return 9
    if t >= LOCK_AT:
        return 0
    return max(0, min(9, 9 - int((t - COUNT_START) / TICK)))


def background():
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    for y in range(0, H, 6):
        k = y / H
        d.rectangle([0, y, W, y + 6],
                    fill=(int(lerp(15, 24, k)), int(lerp(14, 17, k)), int(lerp(21, 26, k))))
    for y in range(160, H, 160):
        d.line([(0, y), (W, y)], fill=(20, 20, 27))
    return img


def render_frame(t):
    img = background()
    d = ImageDraw.Draw(img)

    # ---------- header ----------
    d.text((540, 92), "M A K E . F U N   ·   F I N A L   S E C O N D S",
           font=F_LABEL, fill=MAGENTA, anchor="mm")
    d.text((540, 148), "closes 13:00 WIB · 1 Dec 2026", font=F_SMALL, fill=(96, 96, 112), anchor="mm")

    # live entry counter, top-right: climbs until the board freezes
    landed = 1187 + int(clamp(t - COUNT_START, 0, LOCK_AT - COUNT_START) / TICK) * 3
    if t >= LOCK_AT:
        landed = 1187 + 9 * 3
    d.text((980, 216), f"ENTRIES {landed:,}", font=F_SMALL, fill=(120, 120, 140), anchor="rm")

    # ---------- numeral ----------
    if t < COUNT_START:
        pulse = 0.5 + 0.5 * math.sin(t * 17.0)
        d.text((540, 400), "9", font=F_HUGE,
               fill=(int(lerp(190, 255, pulse)), 34, 48), anchor="mm")
        d.text((540, 660), "S E C O N D S   L E F T", font=F_STAKE, fill=WHITE, anchor="mm")
        d.text((540, 760), "$100 on the line · top 50 get paid", font=F_LABEL, fill=AMBER, anchor="mm")
    elif t < LOCK_AT:
        n = countdown_value(t)
        frac = ((t - COUNT_START) / TICK) % 1.0
        pop = 1.0 + 0.14 * (1 - ease_out(frac * 3.2))
        fl = 1.0 - clamp(frac * 4)  # white flash on the tick
        scale = int(360 * pop)
        col = (255, int(lerp(46, 210, fl * 0.6)), int(lerp(62, 200, fl * 0.6))) if n <= 3 else WHITE
        d.text((540, 400), str(n), font=font(MONO, scale), fill=col, anchor="mm")
        d.text((540, 660), "S E C O N D S   T O   L O C K", font=F_LABEL, fill=DIM, anchor="mm")
        d.text((540, 760), "$100 pooled · 1st $20 · top 50 paid", font=F_SMALL, fill=AMBER, anchor="mm")
    else:
        d.rounded_rectangle([140, 250, 940, 560], radius=28, outline=RED, width=9)
        d.text((540, 405), "LOCKED", font=F_LOCK, fill=RED, anchor="mm")
        d.text((540, 660), "SCOREBOARD FROZEN", font=F_LABEL, fill=DIM, anchor="mm")
        d.text((540, 760), "$100 pooled · 1st $20 · top 50 paid", font=F_SMALL, fill=AMBER, anchor="mm")

    # ---------- leaderboard ----------
    sc = scores_at(LOCK_AT if t >= LOCK_AT else t)
    order = sorted(sc.items(), key=lambda kv: -kv[1])
    top = max(sc.values())

    shake = 0.0
    if LAST_ENTRY_AT <= t < LAST_ENTRY_AT + 0.5:
        shake = (1 - (t - LAST_ENTRY_AT) / 0.5) * 18
    rnd = random.Random(int(t * 997))
    dx = int(shake * math.sin(rnd.random() * 6.3))

    row_h = 158
    y0 = 872
    for i, (name, value) in enumerate(order[:5]):
        y = y0 + i * row_h
        is_last = name == LAST_ENTRY[0]
        flash = max(0.0, 1 - (t - LAST_ENTRY_AT) / 1.4) if is_last else 0.0
        box = [100 + dx, y, 980 + dx, y + row_h - 26]
        fill = (30, 28, 38) if not is_last else (int(lerp(30, 68, flash)), int(lerp(28, 18, flash)), int(lerp(38, 30, flash)))
        outline = RED if (i == 0 and is_last) else (AMBER if i == 0 else (46, 46, 58))
        d.rounded_rectangle(box, radius=16, fill=fill, outline=outline, width=3)
        d.text((158 + dx, y + 58), str(i + 1), font=F_RANK,
               fill=AMBER if i == 0 else DIM, anchor="mm")
        d.text((216 + dx, y + 42), name, font=F_ROW, fill=WHITE, anchor="lm")
        d.text((944 + dx, y + 42), f"{int(value):,}", font=F_SCORE, fill=WHITE, anchor="rm")
        bw = int((value / top) * 764)
        by = y + row_h - 52
        d.rounded_rectangle([158 + dx, by, 922 + dx, by + 9], radius=4, fill=(40, 40, 52))
        d.rounded_rectangle([158 + dx, by, 158 + dx + bw, by + 9], radius=4,
                            fill=RED if is_last else (AMBER if i == 0 else (100, 100, 126)))

    # ---------- last-entry banner ----------
    if LAST_ENTRY_AT <= t < LOCK_AT + 1.1:
        a = ease_out((t - LAST_ENTRY_AT) / 0.25)
        y = int(lerp(1730, 1688, a))
        d.rectangle([0, y, W, y + 92], fill=(int(lerp(40, 168, a)), 18, 30))
        d.text((540, y + 46), "LAST ENTRY: #5 · DRAMATIZED", font=F_BANNER, fill=WHITE, anchor="mm")
    else:
        d.text((540, 1700), "fictional entries · dramatized", font=F_SMALL,
               fill=(84, 84, 100), anchor="mm")

    # ---------- event log ----------
    if COUNT_START <= t < LAST_ENTRY_AT:
        n = 1187 + int((t - COUNT_START) / TICK) * 3
        cap = f"ENTRY #{n:,} LANDS"
    elif LAST_ENTRY_AT <= t < LOCK_AT + 1.1:
        cap = "LEADERBOARD SETTLING"
    elif LOCK_AT + 1.1 <= t < QUESTION_AT:
        cap = "DEADLINE REACHED · NO EXTENSIONS"
    else:
        cap = ""
    if cap:
        d.text((540, 1808), cap, font=F_LABEL, fill=WHITE, anchor="mm")

    # ---------- closing question ----------
    if t >= QUESTION_AT:
        a = ease_out((t - QUESTION_AT) / 0.55)
        img = Image.blend(img, Image.new("RGB", (W, H), INK), a)
        # the text fades in only once the leaderboard is gone, never on top of it
        ta = ease_out(clamp((t - QUESTION_AT - 0.3) / 0.6))
        if ta > 0.01:
            layer = img.copy()
            d = ImageDraw.Draw(layer)
            d.text((540, 780), "Would your agent", font=F_Q, fill=WHITE, anchor="mm")
            d.text((540, 880), "have made it", font=F_Q, fill=WHITE, anchor="mm")
            d.text((540, 980), "in time?", font=font(SANS, 84), fill=RED, anchor="mm")
            d.line([(360, 1080), (720, 1080)], fill=MAGENTA, width=5)
            d.text((540, 1160), "nine seconds · one board · no extensions", font=F_SMALL,
                   fill=DIM, anchor="mm")
            img = Image.blend(img, layer, ta)

    return img


def render_video(out_path):
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20", "-an", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        p.stdin.write(render_frame(i / FPS).tobytes())
        if i % 90 == 0:
            print(f"  frame {i}/{NFRAMES}", file=sys.stderr, flush=True)
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg failed")


def synth_audio(path):
    sr = 48000
    n = int(DUR * sr)
    buf = np.zeros(n)

    def add(start, wave, amp=1.0):
        i = int(start * sr)
        j = min(n, i + len(wave))
        if i < n and j > i:
            buf[i:j] += wave[: j - i] * amp

    def tone(freq, dur, decay=20.0, kind="sine"):
        t = np.arange(int(dur * sr)) / sr
        env = np.exp(-decay * t)
        if kind == "click":
            return (0.6 * np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2.7 * t)) * env
        return np.sin(2 * np.pi * freq * t) * env

    add(0.02, tone(56, 0.5, 10.0), 0.55)
    add(0.05, tone(1500, 0.05, 60.0), 0.16)

    for i in range(9):
        t0 = COUNT_START + i * TICK
        if t0 >= LOCK_AT:
            break
        add(t0, tone(600 + i * 90, 0.09, 32.0), 0.24)
        add(t0, tone(150, 0.10, 22.0), 0.16)

    add(LAST_ENTRY_AT, tone(40, 0.7, 6.5), 0.8)
    rng = np.random.default_rng(11)
    ns = int(0.25 * sr)
    add(LAST_ENTRY_AT, rng.normal(0, 1, ns) * np.exp(-24 * np.arange(ns) / sr), 0.24)

    dur = LAST_ENTRY_AT - 5.0
    tt = np.arange(int(dur * sr)) / sr
    add(5.0, np.sin(2 * np.pi * (240 + 70 * tt) * tt) * (tt / dur) ** 2, 0.10)

    add(LOCK_AT, tone(1600, 0.09, 42.0, "click"), 0.30)
    add(LOCK_AT + 0.02, tone(68, 0.55, 12.0), 0.36)

    tt = np.arange(int(LOCK_AT * sr)) / sr
    bed = 0.018 * np.sin(2 * np.pi * 110 * tt) + 0.011 * np.sin(2 * np.pi * 55 * tt)
    add(0.0, bed * np.clip((LOCK_AT - tt) / 0.6, 0, 1))

    q0, q1 = QUESTION_AT, DUR
    tt = np.arange(int((q1 - q0) * sr)) / sr
    qbed = 0.013 * np.sin(2 * np.pi * 220 * tt) + 0.009 * np.sin(2 * np.pi * 330 * tt)
    add(q0, qbed * np.clip(tt / 0.4, 0, 1) * np.clip((q1 - q0 - tt) / 0.35, 0, 1))

    tail = int(0.3 * sr)
    buf[-tail:] *= np.linspace(1, 0, tail)
    buf = buf / (np.max(np.abs(buf)) or 1.0) * 0.85

    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((buf * 32767).astype("<i2").tobytes())


def main():
    outdir = os.path.dirname(os.path.abspath(__file__))
    video = os.path.join(outdir, "content_video.mp4")
    audio = os.path.join(outdir, "content_audio.wav")
    final = os.path.join(outdir, "content.mp4")
    render_video(video)
    print("video done", file=sys.stderr)
    synth_audio(audio)
    print("audio done", file=sys.stderr)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", audio,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest",
                    "-movflags", "+faststart", final], check=True)
    print("muxed ->", final, file=sys.stderr)


if __name__ == "__main__":
    main()
