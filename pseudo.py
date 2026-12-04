#가상 명령 변환

"""Expand pseudoinstructions after resolving their operands."""

from constants import IMM12_MAX, IMM12_MIN, MASK_20, MASK_32

BRANCH_ALIASES = {"bgt": "blt", "ble": "bge", "bgtu": "bltu", "bleu": "bgeu"}
ZERO_BRANCHES = {"beqz": "beq", "bnez": "bne", "bltz": "blt"}
CSR_ALIASES = {"csrw": "csrrw", "csrs": "csrrs", "csrsi": "csrrsi", "csrci": "csrrci"}

# Operand references are positions in the source instruction.
SIMPLE = {
    "mv": (2, "addi", (0, 1, "0")),
    "nop": (0, "addi", ("zero", "zero", "0")),
    "not": (2, "xori", (0, 1, "-1")),
    "neg": (2, "sub", (0, "zero", 1)),
    "j": (1, "jal", ("zero", 0)),
    "call": (1, "jal", ("ra", 0)),
    "ret": (0, "jalr", ("zero", "0(ra)")),
    "csrr": (2, "csrrs", (0, 1, "zero")),
    "bgtz": (2, "blt", ("zero", 0, 1)),
}
SIMPLE.update({name: (3, op, (1, 0, 2)) for name, op in BRANCH_ALIASES.items()})
SIMPLE.update({name: (2, op, (0, "zero", 1)) for name, op in ZERO_BRANCHES.items()})
SIMPLE.update({name: (2, op, ("zero", 0, 1)) for name, op in CSR_ALIASES.items()})


def require_count(name, operands, count):
    if len(operands) != count:
        raise ValueError(f"{name}: 피연산자 {count}개 필요 (입력 {len(operands)}개)")


def li_short(value):
    return IMM12_MIN <= value <= IMM12_MAX


def expand(name, operands, pc, resolve):
    if name in {"li", "la"}:
        require_count(name, operands, 2)
        rd, token = operands
        value = resolve(token)
        if not -(1 << 31) <= value <= MASK_32:
            raise ValueError(f"{name}: 32비트 값 범위 초과: {value}")
        if name == "li" and li_short(value):
            return [("addi", (rd, "zero", str(value)))]
        delta = value - pc if name == "la" else value
        hi = (delta + 0x800) >> 12
        lo = delta - (hi << 12)
        upper = "auipc" if name == "la" else "lui"
        return [(upper, (rd, str(hi & MASK_20))), ("addi", (rd, rd, str(lo)))]
    if name == "jr":
        require_count(name, operands, 1)
        return [("jalr", ("zero", f"0({operands[0]})"))]
    if name == "jal" and len(operands) == 1:
        return [("jal", ("a0", operands[0]))]
    if name in SIMPLE:
        count, opcode, args = SIMPLE[name]
        require_count(name, operands, count)
        return [(opcode, tuple(operands[arg] if isinstance(arg, int) else arg for arg in args))]
    return [(name, operands)]
