
"""Assembly source tokenizer and operand parsers."""

import ast
import re

from constants import REGISTERS

NAME = re.compile(r"[A-Za-z_.][A-Za-z0-9_.]*")
QUOTED = re.compile(r""" "(?:\\.|[^"\\])*" | '(?:\\.|[^'\\])*' """, re.VERBOSE)


def split_unquoted(text, delimiter):
    pieces = []
    start = 0
    index = 0
    while index < len(text):
        char = text[index]
        if char in "\"'":
            match = QUOTED.match(text, index)
            if match is None:
                raise ValueError("문자열 또는 문자 상수가 닫히지 않았습니다")
            index = match.end()
            continue
        if char == delimiter:
            pieces.append(text[start:index].strip())
            start = index + 1
            if delimiter == "#":
                return pieces
        index += 1
    pieces.append(text[start:].strip())
    return pieces


def remove_comment(line):
    return split_unquoted(line, "#")[0]


def parse_line(line):
    line = remove_comment(line)
    label = None
    match = re.match(r"([A-Za-z_.][A-Za-z0-9_.]*)\s*:\s*", line)
    if match:
        label = match[1]
        line = line[match.end():]
    if not line:
        return label, None, []
    parts = line.split(None, 1)
    operands = split_unquoted(parts[1], ",") if len(parts) == 2 else []
    if "" in operands:
        raise ValueError("빈 피연산자")
    return label, parts[0], operands


def parse_number(token):
    token = token.strip()
    if token.startswith("'"):
        value = ast.literal_eval(token)
        if not isinstance(value, str) or len(value) != 1:
            raise ValueError(f"잘못된 문자 상수: {token}")
        return ord(value)
    if re.fullmatch(r"[+-]?[0-9]+", token):
        return int(token, 10)
    if re.fullmatch(r"[+-]?0(?:[xX][0-9a-fA-F]+|[bB][01]+)", token):
        return int(token, 0)
    raise ValueError(f"잘못된 정수: {token}")


def parse_register(token):
    if token in REGISTERS:
        return REGISTERS[token]
    if re.fullmatch(r"x(?:[0-9]|[12][0-9]|3[01])", token):
        return int(token[1:])
    raise ValueError(f"잘못된 레지스터: {token}")


def parse_memory_operand(token, resolve=parse_number):
    match = re.fullmatch(r"(.*?)\(\s*([A-Za-z0-9]+)\s*\)", token)
    if match is None:
        raise ValueError(f"잘못된 메모리 피연산자: {token}")
    offset, register = match.groups()
    return resolve(offset.strip()) if offset.strip() else 0, parse_register(register)


def parse_source(lines):
    result = []
    for number, line in enumerate(lines, 1):
        try:
            label, mnemonic, operands = parse_line(line)
        except ValueError as error:
            raise ValueError(f"{number}행: {error}") from error
        if label is not None or mnemonic is not None:
            result.append(dict(line_num=number, label=label, mnemonic=mnemonic,
                               operands=operands, source=line.rstrip()))
    return result
