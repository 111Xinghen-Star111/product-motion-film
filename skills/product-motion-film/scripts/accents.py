"""Find pulse candidates and nearest onsets in a short, local PCM16 WAV."""
import argparse
import csv
import wave
from pathlib import Path

import numpy as np


def measure(wav):
    with wave.open(str(wav), "rb") as src:
        rate, channels, n = src.getframerate(), src.getnchannels(), src.getnframes()
        if (src.getsampwidth() != 2 or channels != 1 or rate != 24000
                or not 2 * rate <= n <= 300 * rate):
            raise ValueError("Provide 2-300 seconds of mono 24 kHz PCM16 WAV")
        x = np.frombuffer(src.readframes(n), dtype="<i2").astype(np.float32) / 32768
    if len(x) != n:
        raise ValueError("Truncated audio")
    size, step = 1440, 120
    freq = np.fft.rfftfreq(size, 1 / rate)
    bands = [(20, 150), (150, 2000), (2000, 11000), (20, 11000)]
    masks = [(freq >= a) & (freq < b) for a, b in bands]
    frames = np.lib.stride_tricks.sliding_window_view(x, size)[::step]
    curves = []
    prev = None
    for offset in range(0, len(frames), 256):
        spec = np.log1p(np.abs(np.fft.rfft(frames[offset:offset+256] * np.hanning(size))))
        delta = np.maximum(0, np.diff(spec, axis=0, prepend=spec[:1] if prev is None else prev))
        prev = spec[-1:]
        curves.append(np.stack([delta[:, mask].sum(axis=1) for mask in masks], axis=1))
    values = np.vstack(curves)
    times = (np.arange(len(frames)) * step + size / 2) / rate
    return values, times, n / rate


def candidates(envelope):
    x = envelope - np.mean(envelope)
    energy = x @ x
    if energy < 1e-9:
        return []
    n = min(len(x) // 2, 400)
    size = 1 << (2 * len(x) - 1).bit_length()
    ac = np.fft.irfft(np.abs(np.fft.rfft(x, size)) ** 2, size)[:n + 2] / energy
    peaks = [i for i in range(50, n + 1) if ac[i] > .05 and ac[i-1] < ac[i] >= ac[i+1]]
    return sorted(peaks, key=lambda k: -ac[k])[:6]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--sheet", type=Path, help="Optional beat_sheet.py result")
    p.add_argument("--fps", type=float, default=60)
    args = p.parse_args()
    values, t, length = measure(args.wav)
    env = values[:, -1]
    lags = candidates(env)
    print("Pulse candidates (seconds / BPM, not a tempo decision):",
          ", ".join(f"{k*.005:.3f} / {12000/k:.2f}" for k in lags) or "none")
    peaks = np.flatnonzero((env[1:-1] > env[:-2]) & (env[1:-1] >= env[2:]) &
                           (env[1:-1] > max(np.percentile(env, 75), 1e-7))) + 1
    hits = []
    if args.sheet:
        if not 0 < args.fps < 1000:
            p.error("Invalid fps")
        with args.sheet.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                at = int(row["hit_f"]) / args.fps
                if not 0 <= at < length:
                    p.error("Sheet hit outside audio")
                nearby = peaks[np.abs(t[peaks] - at) <= .120]
                k = min(nearby, key=lambda i: abs(t[i] - at)) if len(nearby) else None
                hits.append([row["shot"], f"{at:.6f}", "" if k is None else f"{t[k]:.3f}",
                             "" if k is None else f"{1000*(t[k]-at):+.1f}"])
    args.out.mkdir(parents=True, exist_ok=False)
    with (args.out / "accents.csv").open("x", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seconds", "low_flux", "mid_flux", "high_flux", "total_flux"])
        for k in peaks:
            w.writerow([f"{t[k]:.3f}", *(f"{v:.4f}" for v in values[k])])
    if hits:
        with (args.out / "sync.csv").open("x", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["shot", "picture_s", "nearest_peak_s", "audio_minus_picture_ms"])
            w.writerows(hits)


if __name__ == "__main__":
    main()
