
"""Symbol lookup, constant expressions and section boundaries."""

import ast
import operator
import re

from constants import DYNAMIC_SYMBOLS, PREDEFINED_SYMBOLS, SECTION_ALIGNMENT, TEXT_START
from parser import NAME, QUOTED, parse_number


class UndefinedSymbol(ValueError):
    pass


def integer_divide(left, right):
    if right == 0:
        raise ValueError("0으로 나눌 수 없습니다")
    quotient = abs(left) // abs(right)
    return -quotient if (left < 0) != (right < 0) else quotient


BINARY_OPERATORS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: integer_divide,
    ast.LShift: operator.lshift, ast.RShift: operator.rshift,
    ast.BitAnd: operator.and_, ast.BitOr: operator.or_, ast.BitXor: operator.xor,
}
UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg, ast.Invert: operator.invert}
EXPRESSION_TOKEN = re.compile(
    rf"{QUOTED.pattern}|0[xX][0-9a-fA-F]+|0[bB][01]+|[0-9]+|{NAME.pattern}",
    re.VERBOSE,
)


def create_symbol_table():
    return PREDEFINED_SYMBOLS.copy()


def add_symbol(symbols, name, value):
    if NAME.fullmatch(name) is None:
        raise ValueError(f"잘못된 심볼 이름: {name}")
    if name in DYNAMIC_SYMBOLS or name in symbols:
        raise ValueError(f"중복 또는 예약된 심볼: {name}")
    symbols[name] = value


def get_symbol(symbols, name):
    if name not in symbols:
        raise UndefinedSymbol(f"미정의 심볼: {name}")
    return symbols[name]


def resolve_value(symbols, token):
    token = token.strip()
    if NAME.fullmatch(token):
        return get_symbol(symbols, token)
    try:
        return parse_number(token)
    except (SyntaxError, ValueError):
        pass

    names = {}

    def replace(match):
        part = match[0]
        if NAME.fullmatch(part):
            key = f"symbol_{len(names)}"
            names[key] = part
            return key
        return part

    def evaluate(node):
        if isinstance(node, ast.Name) and node.id in names:
            return get_symbol(symbols, names[node.id])
        if isinstance(node, ast.Constant):
            if type(node.value) is int:
                return node.value
            if isinstance(node.value, str) and len(node.value) == 1:
                return ord(node.value)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
            return UNARY_OPERATORS[type(node.op)](evaluate(node.operand))
        if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPERATORS:
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, (ast.LShift, ast.RShift)) and not 0 <= right <= 63:
                raise ValueError(f"수식의 시프트 범위 초과: {right}")
            return BINARY_OPERATORS[type(node.op)](left, right)
        raise ValueError(f"지원하지 않는 수식: {token}")

    try:
        return evaluate(ast.parse(EXPRESSION_TOKEN.sub(replace, token), mode="eval").body)
    except (SyntaxError, RecursionError) as error:
        raise ValueError(f"잘못된 수식: {token}") from error


def align_up(address, alignment):
    return address + (-address % alignment)


def finalize_symbols(symbols, text_size, data_size, bss_size):
    data_start = align_up(TEXT_START + text_size, SECTION_ALIGNMENT)
    bss_start = align_up(data_start + data_size, SECTION_ALIGNMENT)
    symbols.update(_data_start=data_start, _bss_start=bss_start, _bss_end=bss_start + bss_size)
