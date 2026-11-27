"""Сборка и выполнение примеров для УВМ."""

import argparse
import subprocess
import sys
from pathlib import Path


BUILD_DIR = Path("build")


def run_source(source: Path, start: int, end: int) -> None:
    """Собирает одну программу и сохраняет дамп её памяти."""
    binary = BUILD_DIR / f"{source.stem}.bin"
    dump = BUILD_DIR / f"{source.stem}_dump.json"
    assemble = [
        sys.executable, "-m", "src.assemble_binary",
        "--source", str(source), "--output", str(binary),
    ]
    interpret = [
        sys.executable, "-m", "src.interpreter",
        "--input", str(binary), "--dump", str(dump),
        "--start", str(start), "--end", str(end),
    ]
    subprocess.run(assemble, check=True)
    subprocess.run(interpret, check=True)


def main() -> None:
    """Разбирает параметры и запускает программы по порядку."""
    parser = argparse.ArgumentParser(description="Запуск примеров для УВМ.")
    parser.add_argument(
        "--source", type=Path, action="append", required=True,
        help="Путь к JSON-программе. Можно указать несколько раз.",
    )
    parser.add_argument(
        "--start", type=int, required=True, help="Первый адрес дампа."
    )
    parser.add_argument(
        "--end", type=int, required=True, help="Последний адрес дампа."
    )
    args = parser.parse_args()

    try:
        for source in args.source:
            run_source(source, args.start, args.end)
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from error


if __name__ == "__main__":
    main()