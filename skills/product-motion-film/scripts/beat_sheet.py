"""Convert a UTF-8 beat plan into contiguous video and audio edit ranges."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path


def quantize(x):
    return int(x + Fraction(1, 2))


def schedule(rows, fps, bpm, rate):
    if min(fps, bpm, rate) <= 0:
        raise ValueError("fps, bpm and sample rate must be positive")
    unit = Fraction(60) / bpm
    beat = Fraction(0)
    for n, row in enumerate(rows, 1):
        if None in row or None in row.values():
            raise ValueError(f"CSV width mismatch on shot {n}")
        duration = Fraction(row["beats"])
        hit = Fraction(row["hit"]) if row.get("hit", "").strip() else Fraction(0)
        if duration <= 0 or not 0 <= hit < duration:
            raise ValueError(f"Shot {n}: require beats > 0 and 0 <= hit < beats")
        start, marker, end = [t * unit for t in (beat, beat + hit, beat + duration)]
        first, contact, stop = [quantize(t * fps) for t in (start, marker, end)]
        if first >= stop or contact >= stop:
            raise ValueError(f"Shot {n} or hit too close to next boundary for this frame rate")
        yield [n, str(beat), f"{float(start):.6f}", first, stop, stop-first, contact,
               quantize(marker * rate), f"{float(1000 * (contact / fps - marker)):+.3f}",
               *row.values()]
        beat += duration


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--fps", type=Fraction, default=Fraction(60))
    p.add_argument("--bpm", type=Fraction, default=Fraction(900, 7))
    p.add_argument("--rate", type=int, default=48000)
    a = p.parse_args()
    with a.plan.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        keys = reader.fieldnames or []
        if "beats" not in keys or len(set(keys)) != len(keys):
            p.error("Expected unique column names including beats")
        result = list(schedule(reader, a.fps, a.bpm, a.rate))
    if not result:
        p.error("Plan has no shots")
    with a.out.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["shot", "start_beat", "start_s", "first_f", "end_excl_f", "frames",
                         "hit_f", "hit_sample", "frame_minus_hit_ms", *keys])
        writer.writerows(result)
    total = result[-1][4]
    print(f"{len(result)} shots | {total} frames | {float(total/a.fps):.6f} seconds")


if __name__ == "__main__":
    main()
