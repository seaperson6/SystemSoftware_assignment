# 파일 읽기 및 전체 흐름 관리

"""Command-line entry point for the RV32IM assembler."""

import argparse
import sys
from pathlib import Path

from output import write_output
from parser import parse_source
from pass1 import pass1
from pass2 import pass2


def main(argv=None):
    parser = argparse.ArgumentParser(description="RV32IM 어셈블리 소스를 raw binary로 변환합니다.")
    parser.add_argument("source", type=Path, help="입력 .s 파일")
    parser.add_argument("-o", "--output", type=Path, help="출력 .bin 경로")
    parser.add_argument("-l", "--listing", action="store_true", help=".lst 파일도 생성")
    args = parser.parse_args(argv)
    binary = args.output or args.source.with_suffix(".bin")
    listing_path = binary.with_suffix(".lst") if args.listing else None
    try:
        paths = [args.source, binary]
        if listing_path is not None:
            paths.append(listing_path)
        if len({path.resolve() for path in paths}) != len(paths):
            raise ValueError("입력, 바이너리, 리스팅 경로는 서로 달라야 합니다")
        lines = parse_source(args.source.read_text(encoding="utf-8-sig").splitlines())
        layout = pass1(lines)
        image, listing = pass2(layout, args.listing)
        write_output(binary, listing_path, image, listing, layout)
    except (OSError, ValueError) as error:
        print(f"{args.source}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
