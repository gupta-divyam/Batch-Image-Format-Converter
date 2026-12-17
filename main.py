import argparse
from pathlib import Path

from batch_converter import run
from file_utils import FORMATS


def main():
    parser = argparse.ArgumentParser(description="Convert an image or folder of images.")
    parser.add_argument("source", type=Path, help="Input file or folder")
    parser.add_argument("-f", "--format", choices=FORMATS, default="png",
                        help="Output format (default: png)")
    parser.add_argument("-o", "--output", type=Path, default=Path("converted"),
                        help="Output folder (default: converted)")
    parser.add_argument("-n", "--name", help="Output name or batch prefix")
    parser.add_argument("-g", "--gray", action="store_true", help="Convert to grayscale")
    args = parser.parse_args()
    try:
        return run(args.source, args.output, args.format, args.name, args.gray)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
