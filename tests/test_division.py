"""Проверки деления в учебной виртуальной машине."""

import json
import tempfile
import unittest
from pathlib import Path

from src.assemble_binary import encode_instruction
from src.assemble_ir import read_program, translate_program
from src.interpreter import VirtualMachine


ROOT = Path(__file__).resolve().parents[1]
RESULT_ADDRESS = 40
EXPECTED_DUMP = {str(RESULT_ADDRESS): 3.5}


class DivisionTests(unittest.TestCase):
    """Проверяет дробный результат и ошибку деления на ноль."""

    def test_division_dump(self) -> None:
        """Выполняет пример деления и сверяет содержимое дампа."""
        source = ROOT / "examples" / "division.json"
        instructions = read_program(source)
        program = b"".join(map(encode_instruction, instructions))
        machine = VirtualMachine(program)
        machine.run()

        with tempfile.TemporaryDirectory() as directory:
            dump = Path(directory) / "division_dump.json"
            machine.write_dump(dump, RESULT_ADDRESS, RESULT_ADDRESS)
            result = json.loads(dump.read_text(encoding="utf-8"))

        self.assertEqual(result, EXPECTED_DUMP)

    def test_division_by_zero(self) -> None:
        """Проверяет ошибку при делении на нулевое значение регистра."""
        source = [
            {"op": "load", "value": 7, "target": 0},
            {"op": "div", "dividend": 0, "divisor": 1},
        ]
        instructions = translate_program(source)
        program = b"".join(map(encode_instruction, instructions))
        machine = VirtualMachine(program)

        with self.assertRaisesRegex(ValueError, "Деление на ноль"):
            machine.run()