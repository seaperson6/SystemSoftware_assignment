# 정수 레지스터 : {레지스터 이름: 레지스터 번호}
REGISTERS = {
    "zero": 0,
    "ra": 1,
    "sp": 2,
    "gp": 3,
    "tp": 4,
    "t0": 5,
    "t1": 6,
    "t2": 7,
    "s0": 8,
    "fp": 8,
    "s1": 9,
    "a0": 10,
    "a1": 11,
    "a2": 12,
    "a3": 13,
    "a4": 14,
    "a5": 15,
    "a6": 16,
    "a7": 17,
    "s2": 18,
    "s3": 19,
    "s4": 20,
    "s5": 21,
    "s6": 22,
    "s7": 23,
    "s8": 24,
    "s9": 25,
    "s10": 26,
    "s11": 27,
    "t3": 28,
    "t4": 29,
    "t5": 30,
    "t6": 31,
}


# R-type 명령어 : (opcode, funct3, funct7)
R_TYPE = {
    "add":    (0b0110011, 0b000, 0b0000000),
    "sub":    (0b0110011, 0b000, 0b0100000),
    "sll":    (0b0110011, 0b001, 0b0000000),
    "slt":    (0b0110011, 0b010, 0b0000000),
    "sltu":   (0b0110011, 0b011, 0b0000000),
    "xor":    (0b0110011, 0b100, 0b0000000),
    "srl":    (0b0110011, 0b101, 0b0000000),
    "sra":    (0b0110011, 0b101, 0b0100000),
    "or":     (0b0110011, 0b110, 0b0000000),
    "and":    (0b0110011, 0b111, 0b0000000),
    "mul":    (0b0110011, 0b000, 0b0000001),
    "mulh":   (0b0110011, 0b001, 0b0000001),
    "mulhsu": (0b0110011, 0b010, 0b0000001),
    "mulhu":  (0b0110011, 0b011, 0b0000001),
    "div":    (0b0110011, 0b100, 0b0000001),
    "divu":   (0b0110011, 0b101, 0b0000001),
    "rem":    (0b0110011, 0b110, 0b0000001),
    "remu":   (0b0110011, 0b111, 0b0000001),
}


# I-type 명령어 : (opcode, funct3)
I_TYPE = {
    "addi":  (0b0010011, 0b000),
    "slti":  (0b0010011, 0b010),
    "sltiu": (0b0010011, 0b011),
    "xori":  (0b0010011, 0b100),
    "ori":   (0b0010011, 0b110),
    "andi":  (0b0010011, 0b111),
    "slli":  (0b0010011, 0b001),
    "srli":  (0b0010011, 0b101),
    "srai":  (0b0010011, 0b101),
    "lb":    (0b0000011, 0b000),
    "lh":    (0b0000011, 0b001),
    "lw":    (0b0000011, 0b010),
    "lbu":   (0b0000011, 0b100),
    "lhu":   (0b0000011, 0b101),
    "jalr":  (0b1100111, 0b000),
}


# 시프트 명령어 : imm[11:5]
SHIFT_FUNCT7 = {
    "slli": 0b0000000,
    "srli": 0b0000000,
    "srai": 0b0100000,
}


# Load 명령어 집합
LOAD_INSTRUCTIONS = {
    "lb", "lh", "lw", "lbu", "lhu"
}


# S-type 명령어 : (opcode, funct3)
S_TYPE = {
    "sb": (0b0100011, 0b000),
    "sh": (0b0100011, 0b001),
    "sw": (0b0100011, 0b010),
}


# B-type 명령어 : (opcode, funct3)
B_TYPE = {
    "beq":  (0b1100011, 0b000),
    "bne":  (0b1100011, 0b001),
    "blt":  (0b1100011, 0b100),
    "bge":  (0b1100011, 0b101),
    "bltu": (0b1100011, 0b110),
    "bgeu": (0b1100011, 0b111),
}


# U-type 명령어 : opcode
U_TYPE = {
    "lui":   0b0110111,
    "auipc": 0b0010111,
}


# J-type 명령어 : opcode
J_TYPE = {
    "jal": 0b1101111,
}


# CSR 명령어 : (opcode, funct3)
# CSR (Control and Status Register) :CPU의 동작을 제어하고 현재 상태를 확인하
CSR_TYPE = {
    "csrrw":  (0b1110011, 0b001),
    "csrrs":  (0b1110011, 0b010),
    "csrrc":  (0b1110011, 0b011),
    "csrrwi": (0b1110011, 0b101),
    "csrrsi": (0b1110011, 0b110),
    "csrrci": (0b1110011, 0b111),
}


# 5비트 즉시값을 사용하는 CSR 명령어 집합
CSR_IMMEDIATE = {
    "csrrwi", "csrrsi", "csrrci"
}


# CSR 레지스터 : {레지스터 이름: CSR 주소}
CSR_REGISTERS = {
    "mstatus":  0x300,
    "mie":      0x304,
    "mtvec":    0x305,
    "mscratch": 0x340,
    "mepc":     0x341,
    "mcause":   0x342,
    "mtval":    0x343,
    "mip":      0x344,
    "mhartid":  0xF14,
}


# 시스템 및 특권 명령어 : 32비트 고정 기계어
FIXED_INSTRUCTIONS = {
    "ecall":  0x00000073,
    "ebreak": 0x00100073,
    "fence":  0x0FF0000F,
    "mret":   0x30200073,
    "wfi":    0x10500073,
}


# 전체 실제 명령어 집합 (56개)
REAL_INSTRUCTIONS = (
    set(R_TYPE)
    | set(I_TYPE)
    | set(S_TYPE)
    | set(B_TYPE)
    | set(U_TYPE)
    | set(J_TYPE)
    | set(CSR_TYPE)
    | set(FIXED_INSTRUCTIONS)
)


# 가상 명령어 집합
PSEUDO_INSTRUCTIONS = {
    "li", "la",
    "mv", "nop", "not", "neg",
    "j", "jr", "jal", "call", "ret",
    "beqz", "bnez",
    "bgt", "ble", "bgtu", "bleu",
    "csrr", "csrw", "csrsi", "csrci",
}


# 메모리 영역 집합
SECTIONS = {
    ".text", ".data", ".bss"
}


# 어셈블러 지시어 집합
DIRECTIVES = {
    ".text", ".data", ".bss",
    ".globl", ".global", ".equ",
    ".byte", ".half", ".word",
    ".ascii", ".asciz",
    ".space", ".align",
}


# 메모리 배치 : 시작 주소, 정렬 단위, 명령어 크기
TEXT_START = 0x00010000
STACK_TOP = 0x00040000
SECTION_ALIGNMENT = 16
INSTRUCTION_SIZE = 4
DEFAULT_SECTION = ".text"


# 미리 정의된 심볼 : {심볼 이름: 주소}
PREDEFINED_SYMBOLS = {
    "TEXT_START": TEXT_START,
    "_stack_top": STACK_TOP,
}


# Pass 1에서 주소를 계산할 심볼 집합
DYNAMIC_SYMBOLS = {
    "_data_start",
    "_bss_start",
    "_bss_end",
}


# 12비트 즉시값 범위
IMM12_MIN = -2048
IMM12_MAX = 2047


# 분기 명령어 offset 범위
BRANCH_MIN = -4096
BRANCH_MAX = 4094


# 점프 명령어 offset 범위
JUMP_MIN = -1048576
JUMP_MAX = 1048574


# 시프트 연산 범위
SHAMT_MIN = 0
SHAMT_MAX = 31


# CSR 주소 범위
CSR_MIN = 0
CSR_MAX = 0xFFF


# 비트 마스크 : 지정된 비트 수만큼 추출
MASK_5 = 0x1F
MASK_7 = 0x7F
MASK_12 = 0xFFF
MASK_20 = 0xFFFFF
MASK_32 = 0xFFFFFFFF


# 상수 정의 검증
if __name__ == "__main__":
    print("R-type:", len(R_TYPE))
    print("I-type:", len(I_TYPE))
    print("S-type:", len(S_TYPE))
    print("B-type:", len(B_TYPE))
    print("U-type:", len(U_TYPE))
    print("J-type:", len(J_TYPE))
    print("CSR:", len(CSR_TYPE))
    print("Fixed:", len(FIXED_INSTRUCTIONS))
    print("Total:", len(REAL_INSTRUCTIONS))

    assert len(REAL_INSTRUCTIONS) == 56
    assert REGISTERS["sp"] == 2
    assert REGISTERS["fp"] == REGISTERS["s0"]
    assert R_TYPE["sub"] == (0x33, 0, 0x20)
    assert I_TYPE["lw"] == (0x03, 2)
    assert FIXED_INSTRUCTIONS["mret"] == 0x30200073

    print("Constants check passed!")
