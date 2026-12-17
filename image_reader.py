import struct
import zlib

PNG = b"\x89PNG\r\n\x1a\n"
MAX_SIZE = 96 * 1024 * 1024


def check_size(w, h):
    if w <= 0 or h <= 0 or w * h > 16_000_000:
        raise ValueError("Invalid dimensions or image exceeds 16 million pixels")


def to_rgb(gray):
    rgb = bytearray(len(gray) * 3)
    rgb[0::3] = rgb[1::3] = rgb[2::3] = gray
    return rgb


def read_bmp(data):
    if len(data) < 54:
        raise ValueError("Incomplete BMP header")
    start, size, w, h, planes, bits, compression = struct.unpack_from(
        "<IIiiHHI", data, 10
    )
    if size < 40 or start < 14 + size or planes != 1:
        raise ValueError("Invalid or unsupported BMP header")
    if bits != 24 or compression:
        raise ValueError("Expected an uncompressed 24-bit BMP")
    check_size(w, abs(h))
    row = (w * 3 + 3) // 4 * 4
    if start + row * abs(h) > len(data):
        raise ValueError("Incomplete BMP pixels")

    rgb = bytearray()
    for y in range(abs(h)):
        pos = start + (h - y - 1 if h > 0 else y) * row
        line = bytearray(data[pos:pos + w * 3])
        line[::3], line[2::3] = line[2::3], line[::3]
        rgb.extend(line)
    return w, abs(h), rgb


def skip_comment(data, pos):
    while pos < len(data) and data[pos] not in b"\r\n":
        pos += 1
    return pos


def read_pnm(data):
    space = b" \t\r\n\v\f"
    pos = 2
    nums = []
    for _ in range(3):
        if pos >= len(data) or data[pos] not in space + b"#":
            raise ValueError("Missing PPM/PGM separator")
        while pos < len(data):
            if data[pos] in space:
                pos += 1
            elif data[pos] == 35:
                pos = skip_comment(data, pos)
            else:
                break
        start = pos
        while pos < len(data) and 48 <= data[pos] <= 57:
            pos += 1
        if not 1 <= pos - start <= 10:
            raise ValueError("Invalid PPM/PGM header")
        nums.append(int(data[start:pos]))

    w, h, high = nums
    check_size(w, h)
    if high != 255:
        raise ValueError("Expected a PPM/PGM maximum value of 255")
    if data[pos:pos + 1] == b"#":
        pos = skip_comment(data, pos)
    if pos >= len(data) or data[pos] not in space:
        raise ValueError("Missing pixel separator")
    gray = data.startswith(b"P5")
    count = w * h * (1 if gray else 3)
    if data[pos:pos + 2] == b"\r\n" and len(data) == pos + 2 + count:
        pos += 1
    pixels = data[pos + 1:]
    if len(pixels) != count:
        raise ValueError("Incorrect PPM/PGM pixel count")
    return w, h, to_rgb(pixels) if gray else pixels


def paeth(a, b, c):
    p = a + b - c
    x, y, z = abs(p - a), abs(p - b), abs(p - c)
    if x <= y and x <= z:
        return a
    return b if y <= z else c


def unfilter(raw, row, channels):
    pixels = bytearray()
    prev = bytearray(row)
    for pos in range(0, len(raw), row + 1):
        mode = raw[pos]
        if mode > 4:
            raise ValueError("Invalid PNG row filter")
        line = bytearray(raw[pos + 1:pos + row + 1])
        if mode:
            for i in range(row):
                left = line[i - channels] if i >= channels else 0
                up = prev[i]
                if mode == 1:
                    value = left
                elif mode == 2:
                    value = up
                elif mode == 3:
                    value = (left + up) // 2
                else:
                    corner = prev[i - channels] if i >= channels else 0
                    value = paeth(left, up, corner)
                line[i] = (line[i] + value) % 256
        pixels.extend(line)
        prev = line
    return to_rgb(pixels) if channels == 1 else pixels


def read_png(data):
    pos = 8
    packed = bytearray()
    palette = False
    started = False
    last = None
    while pos + 12 <= len(data):
        size, tag = struct.unpack_from(">I4s", data, pos)
        end = pos + 8 + size
        if end + 4 > len(data):
            raise ValueError("Incomplete PNG chunk")
        crc = struct.unpack_from(">I", data, end)[0]
        if zlib.crc32(data[pos + 4:end]) != crc:
            raise ValueError("PNG checksum mismatch")
        if not tag.isalpha():
            raise ValueError("Invalid PNG chunk name")
        if pos == 8:
            if tag != b"IHDR" or size != 13:
                raise ValueError("Invalid PNG header")
            w, h, bits, color, method, filters, interlace = struct.unpack_from(
                ">IIBBBBB", data, pos + 8
            )
            check_size(w, h)
            if bits != 8 or color not in (0, 2) or method or filters or interlace:
                raise ValueError("Expected 8-bit non-interlaced RGB or grayscale PNG")
            channels = 1 if color == 0 else 3
        elif tag == b"PLTE":
            if palette or started or color == 0 or not 3 <= size <= 768 or size % 3:
                raise ValueError("Invalid PNG palette")
            palette = True
        elif tag == b"IDAT":
            if started and last != b"IDAT":
                raise ValueError("Interrupted PNG image data")
            started = True
            packed.extend(data[pos + 8:end])
        elif tag == b"IEND":
            if size or end + 4 != len(data):
                raise ValueError("Invalid PNG ending")
            break
        elif tag in (b"tRNS", b"acTL") or tag[0] < 97:
            raise ValueError(f"Unsupported PNG chunk {tag!r}")
        last = tag
        pos = end + 4
    else:
        raise ValueError("Missing PNG ending")

    total = (w * channels + 1) * h
    stream = zlib.decompressobj()
    raw = stream.decompress(packed, total + 1)
    if len(raw) != total or not stream.eof or stream.unused_data:
        raise ValueError("Invalid PNG pixel data")
    return w, h, unfilter(raw, w * channels, channels)


def load(path):
    with path.open("rb") as file:
        head = file.read(8)
        if head == PNG:
            reader = read_png
        elif head.startswith(b"BM"):
            reader = read_bmp
        elif head.startswith((b"P5", b"P6")):
            reader = read_pnm
        else:
            raise ValueError("Unknown file signature")
        file.seek(0)
        data = file.read(MAX_SIZE + 1)
    if len(data) > MAX_SIZE:
        raise ValueError("Input exceeds 96 MiB")
    return reader(data)
