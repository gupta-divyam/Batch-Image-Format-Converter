import struct
import zlib

from image_reader import PNG, to_rgb


def grayscale(rgb):
    gray = bytearray()
    for i in range(0, len(rgb), 3):
        r, g, b = rgb[i:i + 3]
        gray.append((299 * r + 587 * g + 114 * b + 500) // 1000)
    return gray


def write_bmp(file, w, h, rgb):
    pad = bytes((-w * 3) % 4)
    size = (w * 3 + len(pad)) * h
    file.write(struct.pack("<2sI4xI", b"BM", 54 + size, 54))
    file.write(struct.pack("<IiiHHII16x", 40, w, h, 1, 24, 0, size))
    for y in reversed(range(h)):
        start = y * w * 3
        line = bytearray(rgb[start:start + w * 3])
        line[::3], line[2::3] = line[2::3], line[::3]
        file.write(line)
        file.write(pad)


def chunk(file, tag, data):
    file.write(struct.pack(">I", len(data)))
    file.write(tag)
    file.write(data)
    file.write(struct.pack(">I", zlib.crc32(data, zlib.crc32(tag))))


def write_png(file, w, h, pixels, gray):
    file.write(PNG)
    header = struct.pack(">IIBBBBB", w, h, 8, 0 if gray else 2, 0, 0, 0)
    chunk(file, b"IHDR", header)
    row = w if gray else w * 3
    raw = bytearray()
    for i in range(0, len(pixels), row):
        raw.append(0)
        raw.extend(pixels[i:i + row])
    chunk(file, b"IDAT", zlib.compress(raw))
    chunk(file, b"IEND", b"")


def save(file, fmt, w, h, rgb, gray):
    gray = gray or fmt == "pgm"
    pixels = grayscale(rgb) if gray else rgb
    if fmt == "png":
        write_png(file, w, h, pixels, gray)
        return
    if gray and fmt != "pgm":
        pixels = to_rgb(pixels)
    if fmt == "bmp":
        write_bmp(file, w, h, pixels)
    else:
        tag = "P5" if fmt == "pgm" else "P6"
        file.write(f"{tag}\n{w} {h}\n255\n".encode())
        file.write(pixels)
