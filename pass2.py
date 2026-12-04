
"""Encode the resolved layout into a raw image and listing rows."""

from constants import TEXT_START
from directives import STORAGE, emit_storage
from encoder import encode
from pass1 import line_error
from pseudo import expand
from symbols import resolve_value


def pass2(layout, include_listing=False):
    image = bytearray()
    listing = []

    def resolve(token):
        return resolve_value(layout.symbols, token)

    for entry in layout.entries:
        if entry.section == ".bss":
            continue
        line = entry.line
        name, args = line["mnemonic"], line["operands"]
        if not entry.size and name not in STORAGE:
            continue
        try:
            if name in STORAGE:
                data = emit_storage(name, args, entry.size, resolve)
            else:
                if entry.address % 4:
                    raise ValueError("명령어 주소가 4바이트 경계에 정렬되지 않았습니다")
                words = expand(name, args, entry.address, resolve)
                data = b"".join(
                    encode(op, operands, entry.address + 4 * index, resolve)
                    .to_bytes(4, "little")
                    for index, (op, operands) in enumerate(words)
                )
            if len(data) != entry.size:
                raise ValueError("주소 계산과 인코딩 크기가 일치하지 않습니다")
        except ValueError as error:
            raise line_error(line, error) from error
        offset = entry.address - TEXT_START
        if not data:
            continue
        if offset > len(image):
            padding = offset - len(image)
            if include_listing:
                append_rows(listing, TEXT_START + len(image), bytes(padding), "(패딩)")
            image.extend(bytes(padding))
        image.extend(data)
        if include_listing:
            append_rows(listing, entry.address, data, line["source"].strip())

    # The binary ends at data_end, even when an empty .data section follows text.
    end = layout.symbols["_data_start"] - TEXT_START + layout.sizes[".data"]
    if len(image) < end:
        padding = bytes(end - len(image))
        if include_listing:
            append_rows(listing, TEXT_START + len(image), padding, "(패딩)")
        image.extend(padding)
    return image, listing


def append_rows(rows, address, data, source):
    for offset in range(0, len(data), 4):
        value = int.from_bytes(data[offset:offset + 4], "little")
        rows.append(f"{address + offset:08X}  {value:08X}  {source if offset == 0 else ''}".rstrip())
