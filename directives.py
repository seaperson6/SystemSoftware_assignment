#지시어 처리

"""Layout and emission for storage directives."""

import ast

from encoder import checked
from pseudo import require_count
from symbols import align_up

WIDTHS = {".byte": 1, ".half": 2, ".word": 4}
STRINGS = {".ascii", ".asciz"}
STORAGE = set(WIDTHS) | STRINGS | {".align", ".space"}


def string_data(name, args):
    if not args:
        raise ValueError(f"{name}: 문자열 필요")
    result = bytearray()
    for arg in args:
        try:
            value = ast.literal_eval(arg)
        except (ValueError, SyntaxError) as error:
            raise ValueError(f"잘못된 문자열: {arg}") from error
        if not arg.startswith('"') or not isinstance(value, str):
            raise ValueError(f"잘못된 문자열: {arg}")
        result.extend(value.encode("utf-8"))
        if name == ".asciz":
            result.append(0)
    return bytes(result)


def storage_size(name, args, pc, resolve):
    if name in WIDTHS:
        if not args:
            raise ValueError(f"{name}: 값 필요")
        if name == ".half" and pc % 2:
            raise ValueError(".half 주소가 2바이트 경계에 정렬되지 않았습니다")
        return WIDTHS[name] * len(args)
    if name in STRINGS:
        return len(string_data(name, args))
    require_count(name, args, 1)
    value = resolve(args[0])
    if name == ".align":
        checked(value, 0, 31, "정렬 지수")
        return align_up(pc, 1 << value) - pc
    return checked(value, 0, 0xFFFFFFFF, ".space 크기")


def emit_storage(name, args, size, resolve):
    if name in WIDTHS:
        width = WIDTHS[name]
        limit = 1 << (8 * width)
        return b"".join(
            (checked(resolve(arg), -(limit // 2), limit - 1) % limit).to_bytes(width, "little")
            for arg in args
        )
    if name in STRINGS:
        return string_data(name, args)
    return bytes(size)
