"""Тесты ассемблера для первого этапа варианта 20."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.assemble_ir import translate_program


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_FIELDS = [
    "A=187, B=506, C=110",
    "A=39, B=3, C=957",
    "A=70, B=36, C=122",
    "A=41, B=68, C=94",
]


class AssembleIrTests(unittest.TestCase):
    """Проверяет вывод CLI и ограничения операндов."""

    def test_cli_specification(self) -> None:
        """Сверяет вывод CLI со всеми примерами из методички."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "specification.bin"
            command = [
                sys.executable,
                "src/assemble_ir.py",
                "--source", "examples/specification.json",
                "--output", str(output),
            ]
            for flags, expected in [(["--test"], EXPECTED_FIELDS), ([], [])]:
                with self.subTest(flags=flags):
                    result = subprocess.run(
                        command + flags,
                        cwd=ROOT,
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    self.assertEqual(result.stdout.splitlines(), expected)
                    self.assertFalse(output.exists())

    def test_operand_boundaries(self) -> None:
        """Проверяет максимальные значения полей."""
        program = [
            {"op": "load", "value": 511, "target": 127},
            {"op": "read", "target": 127, "address": 134_217_727},
        ]
        expected = [
            {"A": 187, "B": 511, "C": 127},
            {"A": 39, "B": 127, "C": 134_217_727},
        ]
        self.assertEqual(translate_program(program), expected)

    def test_invalid_instructions(self) -> None:
        """Проверяет сообщения об ошибочных командах."""
        cases = [
            {"op": "unknown"},
            {"op": "load", "value": 512, "target": 0},
            {"op": "read", "target": True, "address": 0},
            {"op": "read", "target": 0, "address": 134_217_728},
            {"op": "write", "address_register": -1, "source": 0},
            {"op": "div", "dividend": 0},
        ]
        for command in cases:
            with self.subTest(command=command):
                with self.assertRaisesRegex(ValueError, r"Команда 1\."):
                    translate_program([command])