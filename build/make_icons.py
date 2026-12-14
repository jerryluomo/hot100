"""生成应用图标（纯 Python，不依赖 Pillow）：蓝色渐变底 + 白色 ">_" 提示符。"""
import math
import os
import struct
import zlib

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "icons")

C1 = (30, 64, 175)    # 左上
C2 = (59, 130, 246)   # 右下
SEGMENTS = [  # (x1, y1, x2, y2)，坐标是 0~1 的比例
    (0.29, 0.33, 0.47, 0.50),
    (0.47, 0.50, 0.29, 0.67),
    (0.55, 0.67, 0.74, 0.67),
]
RADIUS = 0.052


def seg_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def render(size):
    rows = []
    for j in range(size):
        row = bytearray([0])
        y = (j + 0.5) / size
        for i in range(size):
            x = (i + 0.5) / size
            t = (x + y) / 2
            bg = [C1[k] + (C2[k] - C1[k]) * t for k in range(3)]
            d = min(seg_dist(x, y, *s) for s in SEGMENTS) - RADIUS
            a = max(0.0, min(1.0, 0.5 - d * size))
            row += bytes(int(round(bg[k] * (1 - a) + 255 * a)) for k in range(3))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, size in (("apple-touch-icon.png", 180), ("icon-192.png", 192), ("icon-512.png", 512)):
        with open(os.path.join(OUT, name), "wb") as f:
            f.write(render(size))
        print("生成", name)
