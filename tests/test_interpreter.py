"""Проверки интерпретатора на этапе 3."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.interpreter import VirtualMachine


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DUMP = {
    "20": 11,
    "21": 22,
    "22": 33,
    "23": 0,
    "24": 0,
    "25": 0,
    "26": 0,
    "27": 0,
    "28": 0,
    "29": 0,
    "30": 11,
    "31": 22,
    "32": 33,
}


class InterpreterTests(unittest.TestCase):
    """Проверяет копирование массива и обработку неполной команды."""

    def test_copy_array(self) -> None:
        """Собирает пример и сверяет дамп, созданный интерпретатором."""
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "copy_array.bin"
            dump = Path(directory) / "copy_array_dump.json"
            assemble = [
                sys.executable, "-m", "src.assemble_binary",
                "--source", "examples/copy_array.json",
                "--output", str(binary),
            ]
            interpret = [
                sys.executable, "-m", "src.interpreter",
                "--input", str(binary), "--dump", str(dump),
                "--start", "20", "--end", "32",
            ]

            subprocess.run(assemble, cwd=ROOT, check=True, capture_output=True)
            subprocess.run(interpret, cwd=ROOT, check=True, capture_output=True)
            result = json.loads(dump.read_text(encoding="utf-8"))
            self.assertEqual(result, EXPECTED_DUMP)

    def test_incomplete_instruction(self) -> None:
        """Проверяет отклонение файла с обрезанной командой."""
        machine = VirtualMachine(bytes.fromhex("BB FA"))
        with self.assertRaisesRegex(ValueError, "Неполная команда"):
            machine.run()