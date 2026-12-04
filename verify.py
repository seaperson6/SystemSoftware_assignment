
"""Run reproducible assembler checks with Python's standard library."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from constants import REAL_INSTRUCTIONS
from parser import parse_source
from pass1 import pass1
from pass2 import pass2

ROOT = Path(__file__).resolve().parent


def assemble(source):
    layout = pass1(parse_source(source.splitlines()))
    image, _ = pass2(layout)
    return image, layout.symbols


class AssemblerTests(unittest.TestCase):
    def test_real_instruction_encodings(self):
        groups = [
            ("add sub sll slt sltu xor srl sra or and",
             "x5, x6, x7", "007302b3 407302b3 007312b3 007322b3 007332b3 007342b3 007352b3 407352b3 007362b3 007372b3"),
            ("mul mulh mulhsu mulhu div divu rem remu",
             "x5, x6, x7", "027302b3 027312b3 027322b3 027332b3 027342b3 027352b3 027362b3 027372b3"),
            ("addi slti sltiu xori ori andi",
             "x5, x6, -1", "fff30293 fff32293 fff33293 fff34293 fff36293 fff37293"),
            ("slli srli srai", "x5, x6, 31", "01f31293 01f35293 41f35293"),
            ("lb lh lw lbu lhu", "x5, -4(x6)", "ffc30283 ffc31283 ffc32283 ffc34283 ffc35283"),
            ("jalr", "x5, -4(x6)", "ffc302e7"),
            ("sb sh sw", "x7, -4(x6)", "fe730e23 fe731e23 fe732e23"),
            ("beq bne blt bge bltu bgeu", "x6, x7, -4", "fe730ee3 fe731ee3 fe734ee3 fe735ee3 fe736ee3 fe737ee3"),
            ("lui auipc", "x5, 0xabcde", "abcde2b7 abcde297"),
            ("jal", "x5, -4", "ffdff2ef"),
            ("csrrw csrrs csrrc", "x5, mstatus, x6", "300312f3 300322f3 300332f3"),
            ("csrrwi csrrsi csrrci", "x5, 0x300, 6", "300352f3 300362f3 300372f3"),
            ("ecall ebreak fence mret wfi", "", "00000073 00100073 0ff0000f 30200073 10500073"),
        ]
        visited = set()
        for names, operands, expected in groups:
            for name, word in zip(names.split(), expected.split(), strict=True):
                with self.subTest(instruction=name):
                    image, _ = assemble(f"{name} {operands}")
                    self.assertEqual(int.from_bytes(image[:4], "little"), int(word, 16))
                    visited.add(name)
        self.assertEqual(visited, REAL_INSTRUCTIONS)

    def test_layout_and_expansion(self):
        source = """.globl _start
.equ OFFSET, 4
_start: li a0, -2048
li a1, 0x12345fff
la a2, value
jal done
call done
done: lw t0, OFFSET(sp)
.data
.byte 0x80, -1
.half 0x1234
value: .word _start, _bss_end
.asciz "a,#:b"
.bss
.space 3
.align 4
buffer: .space 7
.text
ret
"""
        image, symbols = assemble(source)
        words = [int.from_bytes(image[i:i + 4], "little") for i in range(0, 36, 4)]
        self.assertEqual(words, [
            0x80000513, 0x123465B7, 0xFFF58593, 0x00000617, 0x02860613,
            0x0080056F, 0x004000EF, 0x00412283, 0x00008067,
        ])
        self.assertEqual(symbols["_data_start"], 0x10030)
        self.assertEqual(symbols["value"], 0x10034)
        self.assertEqual(symbols["_bss_start"], 0x10050)
        self.assertEqual(symbols["_bss_end"], 0x10067)
        self.assertEqual(image[48:], bytes.fromhex("80 ff 34 12 00 00 01 00 67 00 01 00") + b"a,#:b\0")

    def test_invalid_input(self):
        invalid = (
            "j nowhere", "dup: nop\ndup: nop", "addi t0, t0, 2048",
            "lw t0, -2049(sp)", "beq x0, x0, 4096", "jal x0, 3", "jal x0, 1048576",
            "add f1, x0, x0", "lw x32, 0(sp)", "add t0, t1",
            ".section .text", ".bss\n.word 0", "srai t0, t1, 32",
            "csrrwi x0, 0x1000, 0", "csrrwi x0, mstatus, 32", ".byte 256",
            ".data\n.byte 0\n.half 0",
        )
        for source in invalid:
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, r"\d+행:"):
                assemble(source)

    def test_cli_and_examples(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder)
            for example in sorted((ROOT / "examples").glob("asm_example*.s")):
                with self.subTest(example=example.name):
                    binary = destination / example.with_suffix(".bin").name
                    image, symbols = assemble(example.read_text(encoding="utf-8-sig"))
                    subprocess.run(
                        [sys.executable, "-B", str(ROOT / "main.py"), str(example),
                         "-o", str(binary), "--listing"], check=True,
                    )
                    self.assertEqual(binary.read_bytes(), image)
                    self.assertEqual(symbols["_start"], 0x10000)
                    self.assertIn("_start                   00010000 T G",
                                  binary.with_suffix(".lst").read_text(encoding="utf-8"))
            broken = destination / "broken.s"
            broken.write_text("j nowhere", encoding="utf-8")
            process = subprocess.run([sys.executable, "-B", str(ROOT / "main.py"), str(broken)],
                                     capture_output=True)
            self.assertEqual(process.returncode, 1)
            self.assertFalse(broken.with_suffix(".bin").exists())


if __name__ == "__main__":
    unittest.main()
