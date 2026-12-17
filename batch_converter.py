import zlib
from time import perf_counter

from file_utils import check_name, create, get_files
from image_reader import load
from image_writer import save


def convert(path, folder, name, fmt, gray):
    before = path.stat().st_size
    w, h, rgb = load(path)
    target, file = create(folder, name, fmt)
    try:
        with file:
            save(file, fmt, w, h, rgb, gray)
            after = file.tell()
    except Exception:
        target.unlink(missing_ok=True)
        raise
    change = (after - before) / before * 100
    return f"{target} ({before:,} -> {after:,} bytes, {change:+.1f}%)"


def run(source, folder, fmt, name, gray):
    start = perf_counter()
    paths = get_files(source)
    total = len(paths)
    if not total:
        print("No files found.")
        return 0
    if name is not None:
        name = check_name(name)
    folder.mkdir(parents=True, exist_ok=True)
    errors = 0
    for n, path in enumerate(paths, 1):
        print(f"[{n}/{total}] {path.name} -> ", end="", flush=True)
        base = name or path.stem
        if name and source.is_dir():
            base = f"{name}_{n}"
        begin = perf_counter()
        try:
            result = convert(path, folder, base, fmt, gray)
        except (OSError, ValueError, zlib.error) as error:
            result = f"Error: {error}"
            errors += 1
        print(f"{result} in {perf_counter() - begin:.3f}s")

    elapsed = perf_counter() - start
    print(f"{total - errors} converted, {errors} failed in {elapsed:.3f}s")
    return int(errors > 0)
