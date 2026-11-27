"""Интерпретатор команд УВМ варианта 20."""

import argparse
import json
from math import isfinite
from pathlib import Path

from src.assemble_binary import COMMAND_SIZE, OPCODE_BITS, SPECS_BY_OPCODE
from src.assemble_ir import INSTRUCTIONS, MIN_OPERAND, REGISTER_BITS


OPCODE_MASK = (1 << OPCODE_BITS) - 1
REGISTER_COUNT = 1 << REGISTER_BITS
MAX_ADDRESS = (1 << INSTRUCTIONS["read"].c.width) - 1
INITIAL_VALUE = 0


def decode_instruction(command: bytes) -> dict[str, int]:
    """Извлекает поля A, B и C из одной машинной команды."""
    word = int.from_bytes(command, byteorder="little")
    opcode = word & OPCODE_MASK
    spec = SPECS_BY_OPCODE.get(opcode)
    if spec is None:
        raise ValueError(f"Неизвестный код команды: {opcode}.")

    b_mask = (1 << spec.b.width) - 1
    c_mask = (1 << spec.c.width) - 1
    c_shift = OPCODE_BITS + spec.b.width
    return {
        "A": opcode,
        "B": (word >> OPCODE_BITS) & b_mask,
        "C": (word >> c_shift) & c_mask,
    }


class VirtualMachine:
    """Хранит команды, регистры и память данных УВМ."""

    def __init__(self, program: bytes) -> None:
        """Сохраняет программу и инициализирует состояние машины."""
        self.program = program
        self.registers: list[int | float] = [INITIAL_VALUE] * REGISTER_COUNT
        self.data: dict[int, int | float] = {}

    def run(self) -> None:
        """Последовательно читает, декодирует и выполняет команды."""
        if len(self.program) % COMMAND_SIZE:
            raise ValueError("Неполная команда в конце двоичного файла.")

        for offset in range(0, len(self.program), COMMAND_SIZE):
            command = self.program[offset:offset + COMMAND_SIZE]
            self.execute(decode_instruction(command))

    def execute(self, fields: dict[str, int]) -> None:
        """Выполняет одну команду по её числовым полям."""
        opcode = fields["A"]
        b = fields["B"]
        c = fields["C"]

        if opcode == INSTRUCTIONS["load"].opcode:
            self.registers[c] = b
        elif opcode == INSTRUCTIONS["read"].opcode:
            self.registers[b] = self.data.get(c, INITIAL_VALUE)
        elif opcode == INSTRUCTIONS["write"].opcode:
            self.write_memory(self.registers[b], self.registers[c])
        elif opcode == INSTRUCTIONS["div"].opcode:
            self.divide(b, c)
        else:
            raise ValueError(f"Неизвестный код команды: {opcode}.")

    def divide(self, dividend: int, divisor: int) -> None:
        """Делит значения регистров и сохраняет результат в первом."""
        denominator = self.registers[divisor]
        if not denominator:
            raise ValueError("Деление на ноль.")

        quotient = self.registers[dividend] / denominator
        if not isfinite(quotient):
            raise ValueError("Результат деления вне допустимого диапазона.")

        self.registers[dividend] = quotient

    def write_memory(self, address: int | float, value: int | float) -> None:
        """Записывает значение в ячейку по целочисленному адресу."""
        if (
            not MIN_OPERAND <= address <= MAX_ADDRESS
            or int(address) != address
        ):
            raise ValueError(f"Недопустимый адрес памяти: {address}.")
        self.data[int(address)] = value

    def write_dump(self, path: Path, start: int, end: int) -> None:
        """Записывает указанный диапазон памяти в JSON."""
        if not MIN_OPERAND <= start <= end <= MAX_ADDRESS:
            raise ValueError(
                f"Нужен диапазон от {MIN_OPERAND} до {MAX_ADDRESS}, "
                "где начало не больше конца."
            )

        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as dump:
            dump.write("{\n")
            separator = ""
            for address in range(start, end + 1):
                value = self.data.get(address, INITIAL_VALUE)
                dump.write(f'{separator}  "{address}": {json.dumps(value)}')
                separator = ",\n"
            dump.write("\n}\n")


def main() -> None:
    """Запускает интерпретатор и сохраняет дамп памяти."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ варианта 20."
    )
    parser.add_argument(
        "--input", type=Path, required=True, help="Двоичный файл программы."
    )
    parser.add_argument(
        "--dump", type=Path, required=True, help="Путь к дампу JSON."
    )
    parser.add_argument(
        "--start", type=int, required=True, help="Первый адрес дампа."
    )
    parser.add_argument(
        "--end", type=int, required=True, help="Последний адрес дампа."
    )
    args = parser.parse_args()

    try:
        machine = VirtualMachine(args.input.read_bytes())
        machine.run()
        machine.write_dump(args.dump, args.start, args.end)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Дамп памяти сохранён в {args.dump}")


if __name__ == "__main__":
    main()