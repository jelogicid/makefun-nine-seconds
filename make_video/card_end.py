#!/usr/bin/env python3
"""Build the make.fun referral end card segment and join it to the clip.

The card is make.fun's own file from the press pack
(https://make.fun/press/referral-card/9x16/makefun-card-9x16-transparent.webm),
laid over a magenta bed exactly as the press guide says: no crop, no scale,
no recolour. The only thing added is the referral code typed into the field,
in JetBrains Mono Bold, ink #191419, with the caret covered in white first.

Positions come from manifest.json's referral_card["9:16"].code block:
  caret x=210 y=1232 w=5 h=78; cover x=208 y=1230 w=9 h=82 (white)
  code box x=210 y=1232 w=510 h=78; centre_y = 1271; size 62 px
"""
import json
import os
import subprocess
import sys

W, H, FPS = 1080, 1920, 30
MAGENTA = "0xc41c83"
CODE = sys.argv[1] if len(sys.argv) > 1 else "zq51226r"
FONT = "/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-Bold.ttf"
REST = 1.433          # seconds into the card when the field comes to rest
CARD_LEN = 2.5
HOLD = 2.5            # freeze the card's last frame this long after it ends
SEG_LEN = CARD_LEN + HOLD

HERE = os.path.dirname(os.path.abspath(__file__))
CARD = os.environ.get(
    "MAKEFUN_CARD",
    "/home/mjasb/Downloads/nine-seconds-work/assets/makefun-card-9x16-transparent.webm")
CONTENT = os.path.join(HERE, "content.mp4")
SEG = os.path.join(HERE, "card.mp4")
FINAL = os.path.join(HERE, "final.mp4")


def build_card():
    if not os.path.exists(CARD):
        raise SystemExit(f"card missing: {CARD}")
    draw = (
        f"drawbox=x=208:y=1230:w=9:h=82:color=white:t=fill:enable='gte(t,{REST})',"
        f"drawtext=fontfile={FONT}:text={CODE}:fontsize=62:fontcolor=0x191419:"
        f"x=210:y=1271-text_h/2:enable='gte(t,{REST})'"
    )
    fc = (
        f"[1:v]format=yuva420p,fps={FPS},setpts=PTS-STARTPTS,"
        f"tpad=stop_mode=clone:stop_duration={HOLD}[card];"
        f"[0:v][card]overlay=eof_action=pass,{draw}[v]"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", f"color=c={MAGENTA}:s={W}x{H}:r={FPS}:d={SEG_LEN}",
        "-c:v", "libvpx-vp9", "-i", CARD,
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono",
        "-filter_complex", fc,
        "-map", "[v]", "-map", "2:a", "-t", str(SEG_LEN),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "1",
        "-movflags", "+faststart", SEG,
    ]
    subprocess.run(cmd, check=True)
    print("card segment ->", SEG, file=sys.stderr)


def join():
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", CONTENT, "-i", SEG,
        "-filter_complex",
        f"[0:v]fps={FPS},setsar=1[v0];[1:v]fps={FPS},setsar=1[v1];"
        f"[0:a]aresample=48000,aformat=channel_layouts=mono[a0];"
        f"[1:a]aresample=48000,aformat=channel_layouts=mono[a1];"
        f"[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a0b];"
        f"[a0b]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", FINAL,
    ]
    subprocess.run(cmd, check=True)
    print("final ->", FINAL, file=sys.stderr)


if __name__ == "__main__":
    build_card()
    join()
