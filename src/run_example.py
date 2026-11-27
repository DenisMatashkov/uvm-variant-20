"""Сборка и выполнение примера для УВМ."""

import argparse
import subprocess
import sys
from pathlib import Path


BUILD_DIR = Path("build")


def main() -> None:
    """Собирает JSON-программу и запускает её с выводом дампа."""
    parser = argparse.ArgumentParser(description="Запуск примера для УВМ.")
    parser.add_argument(
        "--source", type=Path, required=True, help="Путь к JSON-программе."
    )
    parser.add_argument(
        "--start", type=int, required=True, help="Первый адрес дампа."
    )
    parser.add_argument(
        "--end", type=int, required=True, help="Последний адрес дампа."
    )
    args = parser.parse_args()

    binary = BUILD_DIR / f"{args.source.stem}.bin"
    dump = BUILD_DIR / f"{args.source.stem}_dump.json"
    assemble = [
        sys.executable, "-m", "src.assemble_binary",
        "--source", str(args.source), "--output", str(binary),
    ]
    interpret = [
        sys.executable, "-m", "src.interpreter",
        "--input", str(binary), "--dump", str(dump),
        "--start", str(args.start), "--end", str(args.end),
    ]

    try:
        subprocess.run(assemble, check=True)
        subprocess.run(interpret, check=True)
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from error


if __name__ == "__main__":
    main()