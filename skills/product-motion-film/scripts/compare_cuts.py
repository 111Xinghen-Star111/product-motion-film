"""Build contact sheets from corresponding actions in 2-3 local CFR videos."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np


def frame_at(value, fps):
    token = value.strip()
    if token.endswith("f"):
        n = int(token[:-1])
    else:
        seconds = Fraction(token)
        if seconds < 0:
            raise ValueError("Negative time")
        n = int(seconds * Fraction(str(fps)) + Fraction(1, 2))
    if n < 0:
        raise ValueError("Negative frame")
    return n


def read_column(path, values, radius, width):
    if not path.is_file():
        raise ValueError(f"Local file required: {path}")
    capture = cv2.VideoCapture(str(path.resolve()))
    try:
        fps = capture.get(cv2.CAP_PROP_FPS)
        if not capture.isOpened() or not 0 < fps < 1000:
            raise ValueError(f"Cannot read fps: {path.name}")
        sequence = [frame_at(v, fps) + d for v in values for d in range(-radius, radius + 1)]
        wanted = set(sequence)
        if min(wanted) < 0:
            raise ValueError(f"Window begins before frame zero: {path.name}")
        samples = {}
        for n in range(max(wanted) + 1):
            if not capture.grab():
                raise ValueError(f"{path.name} ended at frame {n}, requested {max(wanted)}")
            if n not in wanted:
                continue
            ok, frame = capture.retrieve()
            if not ok:
                raise ValueError(f"Decode failed: {path.name} frame {n}")
            h, w = frame.shape[:2]
            scale = min(width / w, round(width * 9 / 16) / h)
            thumb = cv2.resize(frame, (max(1, round(w * scale)), max(1, round(h * scale))),
                               interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
            hh, ww = thumb.shape[:2]
            tile = np.full((round(width * 9 / 16), width, 3), 15, np.uint8)
            y, x = (len(tile) - hh) // 2, (width - ww) // 2
            tile[y:y + hh, x:x + ww] = thumb
            samples[n] = tile
        return fps, sequence, samples
    finally:
        capture.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", type=Path, help="CSV: cue,ref,v1[,final] with seconds or 505f")
    parser.add_argument("out", type=Path, help="New output directory")
    parser.add_argument("videos", type=Path, nargs="+")
    parser.add_argument("--radius", type=int, choices=range(0, 6), default=0,
                        help="Adjacent frames per side in EACH source's native rate")
    parser.add_argument("--width", type=int, default=416)
    opt = parser.parse_args()
    if len(opt.videos) not in (2, 3) or not 256 <= opt.width <= 640:
        parser.error("Use 2 or 3 local videos and tile width 256..640")
    with opt.map.open(encoding="utf-8-sig", newline="") as f:
        data = [row for row in csv.reader(f) if row]
    if not data or len(data) < 2 or any(len(row) != 1 + len(opt.videos) for row in data):
        parser.error("CSV requires a header and one time column per video")
    header, *rows = data
    span = 2 * opt.radius + 1
    count = len(rows) * span
    if count > 120:
        parser.error("Use up to 120 output rows per batch")
    if opt.out.exists():
        parser.error("Use a new output directory")
    columns = [read_column(path, [r[j] for r in rows], opt.radius, opt.width)
               for j, path in enumerate(opt.videos, 1)]
    opt.out.mkdir(parents=True, exist_ok=False)
    with (opt.out / "index.csv").open("x", encoding="utf-8-sig", newline="") as f:
        index = csv.writer(f)
        index.writerow(["page", "row", "cue", "relative_frames", "source", "fps", "frame", "seconds"])
        for start in range(0, count, 6):
            page = start // 6 + 1
            blocks = []
            for i in range(start, min(start + 6, count)):
                line = []
                for j, (fps, seq, images) in enumerate(columns, 1):
                    key = seq[i]
                    index.writerow([page, i-start+1, rows[i//span][0], i%span-opt.radius,
                                    header[j], fps, key, f"{key/fps:.6f}"])
                    strip = np.full((28, opt.width, 3), (26, 24, 22), np.uint8)
                    name = header[j] if header[j].isascii() else f"V{j}"
                    label = f"{i+1:02d}   {name[:10]}   {key/fps:.3f}s   F{key}"
                    cv2.putText(strip, label, (8, 19), cv2.FONT_HERSHEY_DUPLEX,
                                min(.48, opt.width / 740), (213, 225, 220), 1, cv2.LINE_AA)
                    line.append(np.vstack([images[key], strip]))
                blocks.append(np.hstack(line))
            ok, jpg = cv2.imencode(".jpg", np.vstack(blocks), [cv2.IMWRITE_JPEG_QUALITY, 94])
            if not ok:
                raise ValueError("JPEG encode failed")
            (opt.out / f"compare-{page:02d}.jpg").write_bytes(jpg.tobytes())
    print(f"{count} rows, {len(columns)} sources. Timestamps in {opt.out / 'index.csv'}")


if __name__ == "__main__":
    main()
