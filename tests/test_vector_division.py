"""Проверка трёх программ поэлементного деления вектора."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIVISOR = 61
FIRST_ADDRESS = 50
LAST_ADDRESS = 63
VECTORS = {
    "vector_1": [61, 122, 183, 244, 305, 366, 427],
    "vector_2": [488, 427, 366, 305, 244, 122, 0],
    "vector_3": [1, 30, 60, 62, 123, 367, 511],
}


class VectorDivisionTests(unittest.TestCase):
    """Проверяет сборку, выполнение и дампы всех трёх векторов."""

    def test_vector_programs(self) -> None:
        """Сверяет исходные значения и частные в каждом дампе."""
        command = [
            sys.executable, "-m", "src.run_example",
            "--start", str(FIRST_ADDRESS), "--end", str(LAST_ADDRESS),
        ]
        for name in VECTORS:
            source = ROOT / "examples" / f"{name}.json"
            command.extend(["--source", str(source)])

        environment = {**os.environ, "PYTHONPATH": str(ROOT)}
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(
                command, cwd=directory, env=environment,
                check=True, capture_output=True,
            )
            build = Path(directory) / "build"
            for name, values in VECTORS.items():
                with self.subTest(vector=name):
                    path = build / f"{name}_dump.json"
                    dump = json.loads(path.read_text(encoding="utf-8"))
                    quotients = [value / DIVISOR for value in values]
                    expected = {
                        str(address): value
                        for address, value in enumerate(
                            values + quotients, start=FIRST_ADDRESS
                        )
                    }
                    self.assertEqual(dump, expected)