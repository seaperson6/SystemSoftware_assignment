#주소 배정
#줄을 읽어 라벨 -> 주소 기록

"""Lay out sections and resolve symbol values before encoding."""

from dataclasses import dataclass

from constants import DEFAULT_SECTION, DYNAMIC_SYMBOLS, REAL_INSTRUCTIONS, SECTIONS, TEXT_START
from directives import STORAGE, storage_size
from parser import NAME
from pseudo import SIMPLE, li_short, require_count
from symbols import add_symbol, create_symbol_table, finalize_symbols, resolve_value

SECTION_ORDER = (".text", ".data", ".bss")
GLOBALS = {".globl", ".global"}
PSEUDOS = set(SIMPLE) | {"li", "la", "jr"}


@dataclass(frozen=True)
class Entry:
    line: dict
    section: str
    address: int
    size: int


@dataclass
class Layout:
    entries: list
    symbols: dict
    kinds: dict
    globals: set
    sizes: dict


def line_error(line, error):
    return ValueError(f"{line['line_num']}행: {error}")


def collect(lines):
    names = create_symbol_table()
    constants = create_symbol_table()
    kinds = {name: "=" for name in names}
    globals_ = {}
    grouped = {section: [] for section in SECTION_ORDER}
    section = DEFAULT_SECTION
    lengths = {}
    for line in lines:
        name, args = line["mnemonic"], line["operands"]
        try:
            if line["label"] is not None:
                add_symbol(names, line["label"], 0)
                kinds[line["label"]] = section[1].upper()
            if name in SECTIONS:
                require_count(name, args, 0)
            if name == ".equ":
                require_count(name, args, 2)
                value = resolve_value(constants, args[1])
                add_symbol(names, args[0], value)
                constants[args[0]] = value
                kinds[args[0]] = "="
            elif name in GLOBALS:
                require_count(name, args, 1)
                if not NAME.fullmatch(args[0]):
                    raise ValueError(f"잘못된 심볼 이름: {args[0]}")
                globals_[args[0]] = line
            elif name in STORAGE:
                if section == ".bss" and name not in {".space", ".align"}:
                    raise ValueError(f".bss에서 사용할 수 없는 지시어: {name}")
            elif name in REAL_INSTRUCTIONS or name in PSEUDOS:
                if section != ".text":
                    raise ValueError(f"{section}에서 명령어를 사용할 수 없습니다: {name}")
                if name == "li":
                    require_count(name, args, 2)
                    lengths[line["line_num"]] = 8
            elif name is not None and name not in SECTIONS:
                raise ValueError(f"지원하지 않는 명령 또는 지시어: {name}")
            grouped[section].append(line)
            if name in SECTIONS:
                section = name
        except ValueError as error:
            raise line_error(line, error) from error
    for name, line in globals_.items():
        if name not in names and name not in DYNAMIC_SYMBOLS:
            raise line_error(line, f"미정의 심볼: {name}")
    return grouped, constants, kinds, set(globals_), lengths


def create_location_counters() :
    location_counters = {
    ".text" : 0, 
    ".data" : 0, 
    ".bss" : 0
    }
    
    return location_counters


def place(grouped, constants, lengths):
    symbols = constants.copy()
    entries = []
    sizes = create_location_counters()
    for section in SECTION_ORDER:
        finalize_symbols(symbols, *sizes.values())
        start = {".text": TEXT_START, ".data": symbols["_data_start"],
                 ".bss": symbols["_bss_start"]}[section]
        pc = start
        for line in grouped[section]:
            name, args = line["mnemonic"], line["operands"]
            try:
                if line["label"] is not None:
                    symbols[line["label"]] = pc
                if name in STORAGE:
                    size = storage_size(name, args, pc, lambda token: resolve_value(constants, token))
                elif name == "li":
                    size = lengths[line["line_num"]]
                elif name == "la":
                    size = 8
                elif name in REAL_INSTRUCTIONS or name in PSEUDOS:
                    size = 4
                else:
                    size = 0
                if pc + size > 0xFFFFFFFF:
                    raise ValueError("32비트 주소 공간을 초과했습니다")
            except ValueError as error:
                raise line_error(line, error) from error
            entries.append(Entry(line, section, pc, size))
            pc += size
        sizes[section] = pc - start
    finalize_symbols(symbols, *sizes.values())
    if symbols["_bss_end"] > 0xFFFFFFFF:
        raise ValueError("섹션 배치가 32비트 주소 공간을 초과했습니다")
    return entries, symbols, sizes


def pass1(lines):
    grouped, constants, kinds, globals_, lengths = collect(lines)
    kinds.update(_data_start="D", _bss_start="B", _bss_end="B", TEXT_START="T")
    seen = set()
    # A forward reference in li can change both the size and the referenced address.
    while True:
        state = tuple(lengths.values())
        if state in seen:
            raise ValueError("li 크기와 전방 참조 주소가 안정되지 않습니다")
        seen.add(state)
        entries, symbols, sizes = place(grouped, constants, lengths)
        revised = lengths.copy()
        for entry in entries:
            line = entry.line
            if line["mnemonic"] == "li":
                try:
                    value = resolve_value(symbols, line["operands"][1])
                except ValueError as error:
                    raise line_error(line, error) from error
                revised[line["line_num"]] = 4 if li_short(value) else 8
        if revised == lengths:
            return Layout(entries, symbols, kinds, globals_, sizes)
        lengths = revised
