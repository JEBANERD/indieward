"""Generate Lantern Moth's art, music and trailer. Everything is procedural; no third-party assets.

    python make_assets.py                  # art + music + trailer (the trailer needs FFmpeg)
    python make_assets.py --no-trailer

Writes game/assets/art/*.png, game/assets/audio/theme.wav (shipped in the game) and
media/trailer.mp4 + media/cover.png (store page only). Same output every run.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1280, 720
LAMPS = [(220, 520), (420, 300), (640, 560), (860, 280), (1060, 500), (640, 160)]


def font(size: int):
    try:
        return ImageFont.load_default(size=size)  # Pillow 10.1+
    except TypeError:
        return ImageFont.load_default()


def night(seed: int = 7, size=(W, H)) -> Image.Image:
    """The town square at midnight: sky gradient, stars, rooftops, a bell tower and cobbles."""
    w, h = size
    rng = np.random.default_rng(seed)
    yy = np.linspace(0, 1, h)[:, None, None]
    xx = np.linspace(0, 1, w)[None, :, None]
    ones = np.ones((h, w, 1))
    sky = np.concatenate([(0.03 + 0.10 * yy + 0.03 * xx) * ones, (0.04 + 0.08 * yy) * ones,
                          (0.12 + 0.18 * yy) * ones], -1)
    noise = rng.random((h // 16, w // 16))
    noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).resize((w, h), Image.Resampling.BICUBIC))
    img = np.clip(sky * (0.85 + 0.3 * noise[..., None] / 255.0), 0, 1)
    im = Image.fromarray((img * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(220):
        x, y = int(rng.integers(0, w)), int(rng.integers(0, h * 0.55))
        r = float(rng.choice([0.6, 1.0, 1.6]))
        c = int(rng.integers(170, 255))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, int(c * 0.9)))
    d.ellipse((w * 0.82, h * 0.08, w * 0.82 + 70, h * 0.08 + 70), fill=(240, 232, 200))
    x = 0
    while x < w:  # rooftops
        bw = int(rng.integers(90, 190))
        top = int(h * rng.uniform(0.42, 0.6))
        shade = int(rng.integers(18, 34))
        d.rectangle((x, top, x + bw, h), fill=(shade, shade, shade + 14))
        d.polygon([(x - 6, top), (x + bw // 2, top - int(rng.integers(30, 70))), (x + bw + 6, top)],
                  fill=(shade + 6, shade, shade + 10))
        for wx in range(x + 14, x + bw - 20, 34):
            for wy in range(top + 20, int(h * 0.75), 46):
                if rng.random() < 0.35:
                    d.rectangle((wx, wy, wx + 14, wy + 20), fill=(220, 170, 80))
        x += bw
    tx = int(w * 0.5)
    d.rectangle((tx - 40, int(h * 0.18), tx + 40, h), fill=(26, 24, 40))
    d.polygon([(tx - 50, int(h * 0.18)), (tx, int(h * 0.06)), (tx + 50, int(h * 0.18))], fill=(34, 30, 48))
    d.ellipse((tx - 22, int(h * 0.22), tx + 22, int(h * 0.22) + 44), fill=(200, 190, 150), outline=(60, 50, 40), width=3)
    d.rectangle((0, int(h * 0.8), w, h), fill=(30, 28, 36))
    for cy in range(int(h * 0.8), h, 18):  # cobbles
        off = 0 if (cy // 18) % 2 else 14
        for cx in range(-off, w, 28):
            d.rounded_rectangle((cx + 2, cy + 2, cx + 26, cy + 16), radius=5, fill=(44, 40, 52))
    return im.filter(ImageFilter.SMOOTH)


def moth(size: int = 128) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    for sx in (-1, 1):
        d.ellipse((c + sx * size * 0.05 - size * 0.32 * (sx < 0), size * 0.18, c + sx * size * 0.05 + size * 0.32 * (sx > 0),
                   size * 0.58), fill=(236, 226, 200, 235), outline=(120, 100, 70, 255), width=2)
        d.ellipse((c + sx * size * 0.05 - size * 0.24 * (sx < 0), size * 0.5, c + sx * size * 0.05 + size * 0.24 * (sx > 0),
                   size * 0.8), fill=(214, 200, 168, 235), outline=(120, 100, 70, 255), width=2)
        d.ellipse((c + sx * size * 0.2 - 7, size * 0.34, c + sx * size * 0.2 + 7, size * 0.34 + 14), fill=(255, 200, 90, 255))
    d.ellipse((c - size * 0.06, size * 0.2, c + size * 0.06, size * 0.78), fill=(90, 74, 56, 255))
    d.line((c - 3, size * 0.22, c - size * 0.16, size * 0.06), fill=(90, 74, 56, 255), width=2)
    d.line((c + 3, size * 0.22, c + size * 0.16, size * 0.06), fill=(90, 74, 56, 255), width=2)
    return im


def lamp(size: int = 128) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    d.polygon([(c - size * 0.22, size * 0.2), (c + size * 0.22, size * 0.2), (c + size * 0.16, size * 0.78),
               (c - size * 0.16, size * 0.78)], fill=(255, 222, 140, 255), outline=(60, 50, 40, 255))
    d.rectangle((c - size * 0.28, size * 0.12, c + size * 0.28, size * 0.2), fill=(50, 44, 40, 255))
    d.rectangle((c - size * 0.2, size * 0.78, c + size * 0.2, size * 0.86), fill=(50, 44, 40, 255))
    d.ellipse((c - size * 0.08, size * 0.38, c + size * 0.08, size * 0.6), fill=(255, 250, 220, 255))
    return im


def cover() -> Image.Image:
    """630 x 500, itch.io's cover image size."""
    bg = night(seed=11, size=(630, 500))
    d = ImageDraw.Draw(bg)
    m = moth(220)
    bg.paste(m, (205, 90), m)
    d.text((315, 420), "LANTERN MOTH", font=font(56), fill=(244, 236, 216), anchor="mm",
           stroke_width=3, stroke_fill=(10, 10, 22))
    return bg


def music(seconds: float = 32.0, sr: int = 44100) -> np.ndarray:
    """A slow pentatonic arpeggio over a soft pad, stereo float32 in [-1, 1]."""
    t = np.arange(int(seconds * sr)) / sr
    root = 220.0
    penta = [0, 3, 5, 7, 10, 12, 15]
    chords = [[0, 7, 12], [-4, 3, 8], [-2, 5, 10], [-5, 2, 7]]
    out = np.zeros((len(t), 2))
    bar = 4.0
    for i, ch in enumerate(chords * int(np.ceil(seconds / (bar * len(chords))))):
        s, e = int(i * bar * sr), min(len(t), int((i + 1) * bar * sr))
        if s >= len(t):
            break
        seg = t[s:e] - t[s]
        env = np.minimum(1, seg / 0.8) * np.minimum(1, (bar - seg) / 0.8)
        for k, semi in enumerate(ch):
            f = root * 2 ** (semi / 12)
            tone = np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(4 * np.pi * f * seg)
            out[s:e, k % 2] += 0.06 * env * tone
            out[s:e, (k + 1) % 2] += 0.04 * env * tone
    step = 0.25
    rng = np.random.default_rng(3)
    for n in range(int(seconds / step)):
        s = int(n * step * sr)
        seg = t[s:s + int(0.9 * sr)] - t[s]
        f = root * 2 * 2 ** (penta[(n * 3 + int(rng.integers(0, 2))) % len(penta)] / 12)
        note = np.sin(2 * np.pi * f * seg) * np.exp(-seg * 5) * 0.12
        pan = 0.5 + 0.4 * np.sin(n * 0.7)
        out[s:s + len(seg), 0] += note * (1 - pan)
        out[s:s + len(seg), 1] += note * pan
    return np.clip(out / max(1e-9, np.abs(out).max()) * 0.8, -1, 1).astype(np.float32)


def write_wav(path: Path, data: np.ndarray, sr: int = 44100) -> None:
    pcm = (data * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(data.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def trailer(path: Path, seconds: int = 15, fps: int = 30) -> None:
    """A moth flying the lamp route over the square, lamps lighting one by one, then the title card."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("FFmpeg isn't on PATH; install it (indieward doctor says how) or use --no-trailer.")
    bg, m, lp = night(), moth(), lamp()
    m72, lp64 = m.resize((72, 72)), lp.resize((64, 64))
    lp_dim = lp64.point(lambda v: v // 3)
    halo = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse((50, 50, 190, 190), fill=(255, 214, 120, 90))
    halo = halo.filter(ImageFilter.GaussianBlur(28))
    p = subprocess.Popen([ffmpeg, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                          str(path)], stdin=subprocess.PIPE)
    frames = seconds * fps
    route = [(160, 360)] + LAMPS
    for i in range(frames):
        u = i / frames
        f = bg.copy()
        dark = Image.new("RGBA", f.size, (5, 6, 15, int(150 * (1 - u))))
        f.paste(dark, (0, 0), dark)
        leg = u * (len(route) - 1)
        a, b = route[int(leg)], route[min(len(route) - 1, int(leg) + 1)]
        k = leg - int(leg)
        x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + 10 * np.sin(i * 0.4)
        for j, (lx, ly) in enumerate(LAMPS):
            on = j < int(leg)
            if on:
                f.paste(halo, (lx - 120, ly - 120), halo)
            f.paste(lp64 if on else lp_dim, (lx - 32, ly - 32), lp64)
        f.paste(m72, (int(x) - 36, int(y) - 36), m72)
        if u > 0.8:
            ImageDraw.Draw(f).text((W // 2, H // 2), "LANTERN MOTH", font=font(96), fill=(244, 236, 216),
                                   anchor="mm", stroke_width=4, stroke_fill=(10, 10, 22))
        p.stdin.write(f.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg failed while encoding the trailer")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--no-trailer", action="store_true", help="skip the MP4 (no FFmpeg needed)")
    ap.add_argument("--trailer-seconds", type=int, default=15)
    args = ap.parse_args(argv)
    art_dir, audio_dir, media = HERE / "game/assets/art", HERE / "game/assets/audio", HERE / "media"
    for d in (art_dir, audio_dir, media):
        d.mkdir(parents=True, exist_ok=True)
    night().save(art_dir / "night.png")
    moth().save(art_dir / "moth.png")
    lamp().save(art_dir / "lamp.png")
    cover().save(media / "cover.png")
    write_wav(audio_dir / "theme.wav", music())
    if not args.no_trailer:
        trailer(media / "trailer.mp4", seconds=args.trailer_seconds)
    print(f"Assets written to {art_dir.parent} and {media}")


if __name__ == "__main__":
    main()
