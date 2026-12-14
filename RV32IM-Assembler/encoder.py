#인코딩

"""Encode one real RV32 instruction."""

from constants import (
    B_TYPE, BRANCH_MAX, BRANCH_MIN, CSR_IMMEDIATE, CSR_MAX, CSR_MIN, CSR_REGISTERS,
    CSR_TYPE, FIXED_INSTRUCTIONS, IMM12_MAX, IMM12_MIN, I_TYPE, J_TYPE,
    JUMP_MAX, JUMP_MIN, LOAD_INSTRUCTIONS, MASK_12, MASK_20, R_TYPE, SHAMT_MAX,
    SHAMT_MIN, SHIFT_FUNCT7, S_TYPE, U_TYPE,
)
from parser import parse_memory_operand, parse_number, parse_register
from pseudo import require_count


def checked(value, minimum, maximum, field="즉시값"):
    if not minimum <= value <= maximum:
        raise ValueError(f"{field} 범위 초과: {value} ({minimum}..{maximum})")
    return value


def relative(token, pc, resolve, minimum, maximum):
    try:
        offset = parse_number(token)
    except (SyntaxError, ValueError):
        offset = resolve(token) - pc
    checked(offset, minimum, maximum, "PC 상대 오프셋")
    if offset % 2:
        raise ValueError(f"PC 상대 오프셋이 홀수입니다: {offset}")
    return offset


def i_word(opcode, funct3, rd, rs1, imm):
    return ((imm & MASK_12) << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode


def encode(name, args, pc, resolve):
    reg = parse_register
    if name in R_TYPE:
        require_count(name, args, 3)
        op, f3, f7 = R_TYPE[name]
        rd, rs1, rs2 = map(reg, args)
        return (f7 << 25) | (rs2 << 20) | i_word(op, f3, rd, rs1, 0)
    if name in I_TYPE:
        op, f3 = I_TYPE[name]
        if name in LOAD_INSTRUCTIONS or name == "jalr":
            require_count(name, args, 2)
            rd = reg(args[0])
            imm, rs1 = parse_memory_operand(args[1], resolve)
        else:
            require_count(name, args, 3)
            rd, rs1 = map(reg, args[:2])
            imm = resolve(args[2])
        if name in SHIFT_FUNCT7:
            imm = (SHIFT_FUNCT7[name] << 5) | checked(imm, SHAMT_MIN, SHAMT_MAX, "시프트")
        else:
            checked(imm, IMM12_MIN, IMM12_MAX)
        return i_word(op, f3, rd, rs1, imm)
    if name in S_TYPE:
        require_count(name, args, 2)
        op, f3 = S_TYPE[name]
        imm, rs1 = parse_memory_operand(args[1], resolve)
        imm = checked(imm, IMM12_MIN, IMM12_MAX) & MASK_12
        return ((imm >> 5) << 25) | (reg(args[0]) << 20) | i_word(op, f3, imm & 31, rs1, 0)
    if name in B_TYPE:
        require_count(name, args, 3)
        op, f3 = B_TYPE[name]
        rs1, rs2 = map(reg, args[:2])
        imm = relative(args[2], pc, resolve, BRANCH_MIN, BRANCH_MAX)
        upper = ((imm >> 12) & 1) << 31 | ((imm >> 5) & 63) << 25
        lower = ((imm >> 1) & 15) << 8 | ((imm >> 11) & 1) << 7
        return upper | lower | (rs2 << 20) | i_word(op, f3, 0, rs1, 0)
    if name in U_TYPE:
        require_count(name, args, 2)
        imm = checked(resolve(args[1]), -(1 << 19), MASK_20)
        return ((imm & MASK_20) << 12) | (reg(args[0]) << 7) | U_TYPE[name]
    if name in J_TYPE:
        require_count(name, args, 2)
        imm = relative(args[1], pc, resolve, JUMP_MIN, JUMP_MAX)
        return (((imm >> 20) & 1) << 31 | ((imm >> 1) & 1023) << 21
                | ((imm >> 11) & 1) << 20 | (imm & 0xFF000)
                | (reg(args[0]) << 7) | J_TYPE[name])
    if name in CSR_TYPE:
        require_count(name, args, 3)
        op, f3 = CSR_TYPE[name]
        csr = CSR_REGISTERS[args[1]] if args[1] in CSR_REGISTERS else resolve(args[1])
        checked(csr, CSR_MIN, CSR_MAX, "CSR 주소")
        source = checked(resolve(args[2]), 0, 31, "CSR 즉시값") if name in CSR_IMMEDIATE else reg(args[2])
        return i_word(op, f3, reg(args[0]), source, csr)
    if name in FIXED_INSTRUCTIONS:
        require_count(name, args, 0)
        return FIXED_INSTRUCTIONS[name]
    raise ValueError(f"지원하지 않는 명령: {name}")
