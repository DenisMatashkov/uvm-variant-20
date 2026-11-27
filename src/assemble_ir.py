"""Перевод JSON-программы в промежуточное представление УВМ."""

import argparse
import json
from pathlib import Path
from typing import NamedTuple


class Operand(NamedTuple):
    """Имя операнда в JSON и ширина его поля в битах."""

    name: str
    width: int


class InstructionSpec(NamedTuple):
    """Код операции A и описание операндов B и C."""

    opcode: int
    b: Operand
    c: Operand


REGISTER_BITS = 7
MIN_OPERAND = 0

INSTRUCTIONS = {
    "load": InstructionSpec(
        187, Operand("value", 9), Operand("target", REGISTER_BITS)
    ),
    "read": InstructionSpec(
        39, Operand("target", REGISTER_BITS), Operand("address", 27)
    ),
    "write": InstructionSpec(
        70,
        Operand("address_register", REGISTER_BITS),
        Operand("source", REGISTER_BITS),
    ),
    "div": InstructionSpec(
        41,
        Operand("dividend", REGISTER_BITS),
        Operand("divisor", REGISTER_BITS),
    ),
}


def read_operand(command: dict, operand: Operand) -> int:
    """Возвращает целое значение, которое помещается в поле."""
    value = command[operand.name]
    maximum = (1 << operand.width) - 1
    if (
        not isinstance(value, int)
        or isinstance(value, bool)
        or not MIN_OPERAND <= value <= maximum
    ):
        raise ValueError(
            f'Поле "{operand.name}" должно быть целым числом '
            f"от {MIN_OPERAND} до {maximum}."
        )
    return value


def translate_instruction(command: object) -> dict[str, int]:
    """Переводит одну JSON-команду в поля A, B и C."""
    if not isinstance(command, dict):
        raise ValueError("Ожидается JSON-объект.")

    operation = command.get("op")
    if not isinstance(operation, str) or operation not in INSTRUCTIONS:
        options = ", ".join(INSTRUCTIONS)
        raise ValueError(f'Допустимые команды для поля "op" — {options}.')

    spec = INSTRUCTIONS[operation]
    expected_keys = {"op", spec.b.name, spec.c.name}
    if command.keys() != expected_keys:
        raise ValueError(
            f'Команда "{operation}" требует поля op, {spec.b.name}, '
            f"{spec.c.name}."
        )

    return {
        "A": spec.opcode,
        "B": read_operand(command, spec.b),
        "C": read_operand(command, spec.c),
    }


def translate_program(program: object) -> list[dict[str, int]]:
    """Переводит массив команд в исходном порядке."""
    if not isinstance(program, list):
        raise ValueError("Программа должна быть JSON-массивом команд.")

    instructions = []
    for number, command in enumerate(program, start=1):
        try:
            instructions.append(translate_instruction(command))
        except ValueError as error:
            raise ValueError(f"Команда {number}. {error}") from error
    return instructions


def create_parser(
    description: str, test_help: str
) -> argparse.ArgumentParser:
    """Создаёт общие параметры запуска ассемблера."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "--source", type=Path, required=True, help="Путь к JSON-программе."
    )
    parser.add_argument(
        "--output", type=Path, required=True, help="Путь к двоичному файлу."
    )
    parser.add_argument("--test", action="store_true", help=test_help)
    return parser


def read_program(source: Path) -> list[dict[str, int]]:
    """Читает JSON-файл и переводит команды в поля A, B и C."""
    program = json.loads(source.read_text(encoding="utf-8-sig"))
    return translate_program(program)


def main() -> None:
    """Выводит поля команд в тестовом режиме первого этапа."""
    parser = create_parser(
        "Этап 1. Перевод JSON-программы в поля команд УВМ.",
        "Показать поля A, B и C.",
    )
    args = parser.parse_args()

    try:
        instructions = read_program(args.source)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    if args.test:
        for fields in instructions:
            print(f"A={fields['A']}, B={fields['B']}, C={fields['C']}")


if __name__ == "__main__":
    main()