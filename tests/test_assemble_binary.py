"""Проверка машинного кода по спецификации варианта 20."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_HEX = [
    "BB FA DD 00 00 00",
    "27 83 DE 01 00 00",
    "46 24 3D 00 00 00",
    "29 44 2F 00 00 00",
]
EXPECTED_CODE = bytes.fromhex(" ".join(EXPECTED_HEX))
EXPECTED_SIZE = 24


class AssembleBinaryTests(unittest.TestCase):
    """Проверяет содержимое файла и вывод второго этапа."""

    def test_cli_specification(self) -> None:
        """Сверяет байты и вывод ассемблера в двух режимах."""
        size_line = f"Размер двоичного файла: {EXPECTED_SIZE} байт"
        hex_lines = [
            ", ".join(f"0x{byte}" for byte in row.split())
            for row in EXPECTED_HEX
        ]

        for test_mode in (False, True):
            with self.subTest(test_mode=test_mode):
                with tempfile.TemporaryDirectory() as directory:
                    output = Path(directory) / "build" / "specification.bin"
                    command = [
                        sys.executable, "-X", "utf8",
                        "-m", "src.assemble_binary",
                        "--source", "examples/specification.json",
                        "--output", str(output),
                    ]
                    expected_lines = [size_line]
                    if test_mode:
                        command.append("--test")
                        expected_lines.extend(hex_lines)

                    result = subprocess.run(
                        command, cwd=ROOT, capture_output=True,
                        encoding="utf-8", check=True,
                    )
                    self.assertEqual(output.read_bytes(), EXPECTED_CODE)
                    self.assertEqual(
                        result.stdout.splitlines(), expected_lines
                    )