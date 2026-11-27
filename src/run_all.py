"""Последовательный запуск всех пяти этапов работы."""

import subprocess
import sys
from pathlib import Path


BUILD_DIR = Path("build")


def run_module(module: str, *arguments: str) -> None:
    """Запускает модуль тем же интерпретатором Python."""
    subprocess.run(
        [sys.executable, "-m", module, *arguments],
        check=True,
    )


def run_examples(
    title: str, sources: tuple[str, ...], start: int, end: int
) -> None:
    """Собирает и выполняет примеры, затем печатает их дампы."""
    print(f"\n{title}", flush=True)
    arguments = ["--start", str(start), "--end", str(end)]
    for source in sources:
        arguments.extend(["--source", f"examples/{source}.json"])

    run_module("src.run_example", *arguments)

    for source in sources:
        dump = BUILD_DIR / f"{source}_dump.json"
        print(f"\n{dump}", flush=True)
        print(dump.read_text(encoding="utf-8"), end="", flush=True)


def main() -> None:
    """Показывает результаты всех этапов по порядку."""
    specification = [
        "--source", "examples/specification.json",
        "--output", "build/specification.bin",
        "--test",
    ]

    print("Этап 1. Промежуточное представление", flush=True)
    run_module("src.assemble_ir", *specification)

    print("\nЭтап 2. Формирование машинного кода", flush=True)
    run_module("src.assemble_binary", *specification)

    run_examples("Этап 3. Интерпретатор и память", ("copy_array",), 20, 32)
    run_examples("Этап 4. Деление", ("division",), 40, 40)
    run_examples(
        "Этап 5. Деление вектора на 61",
        ("vector_1", "vector_2", "vector_3"),
        50,
        63,
    )


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from error