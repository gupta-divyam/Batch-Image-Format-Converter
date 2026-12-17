# Batch Image Format Converter

A Python command-line tool that converts one image or a folder of images between a limited set of BMP, PNG, PPM, and PGM formats.

## Features

- Convert individual files or batches of images.
- Output BMP, PNG, PPM, or PGM.
- Optionally convert images to grayscale.
- Set the output directory and output filenames.
- Avoid overwriting existing files by adding numbered suffixes.
- Display conversion progress, file sizes, timing, and errors.

## Getting started

Requires Python 3.8 or later. Uses only the standard library.

```bash
python3 main.py picture.bmp
python3 main.py picture.png --format ppm --output converted
python3 main.py photos --format png --gray
python3 main.py photos --format pgm --name scan
python3 main.py --help
```

PNG is the default output format, and `converted` is the default destination folder.

## Supported formats and limitations

This is a deliberately small image converter, not a replacement for an image-editing library. It reads uncompressed 24-bit BMP, binary PPM/PGM with a maximum value of 255, and 8-bit non-interlaced RGB or grayscale PNG. Transparency, animation, indexed PNG, and other common image formats such as JPEG and WebP are not supported.

Folder mode reads files directly inside the chosen folder, rather than searching subfolders. Each input is limited to 96 MiB and 16 million pixels. Unsupported images are reported without stopping the rest of the batch.

Built for practicing binary file handling and image-format conversion in Python.
