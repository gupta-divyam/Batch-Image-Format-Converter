from pathlib import Path

FORMATS = ("bmp", "ppm", "pgm", "png")


def get_files(source):
    if source.is_file():
        return [source]
    if not source.is_dir():
        raise ValueError(f"File or folder not found: {source}")
    return sorted(path for path in source.iterdir() if path.is_file())


def check_name(name):
    if not name or Path(name).name != name or name in (".", ".."):
        raise ValueError("Use a filename without a folder for --name")
    if Path(name).suffix.lower()[1:] in FORMATS:
        return Path(name).stem
    return name


def create(folder, name, fmt):
    path = folder / f"{name}.{fmt}"
    n = 1
    while True:
        try:
            return path, path.open("xb")
        except FileExistsError:
            path = folder / f"{name}_{n}.{fmt}"
            n += 1
