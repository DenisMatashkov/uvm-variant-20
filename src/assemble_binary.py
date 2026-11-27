"""Формирование машинного кода для УВМ варианта 20."""

from src.assemble_ir import INSTRUCTIONS, create_parser, read_program


COMMAND_SIZE = 6
OPCODE_BITS = 8
SPECS_BY_OPCODE = {spec.opcode: spec for spec in INSTRUCTIONS.values()}


def encode_instruction(fields: dict[str, int]) -> bytes:
    """Упаковывает поля одной команды в шесть байтов."""
    spec = SPECS_BY_OPCODE[fields["A"]]
    c_shift = OPCODE_BITS + spec.b.width
    command = (
        fields["A"]
        | (fields["B"] << OPCODE_BITS)
        | (fields["C"] << c_shift)
    )
    return command.to_bytes(COMMAND_SIZE, byteorder="little")


def main() -> None:
    """Записывает машинный код и показывает размер двоичного файла."""
    parser = create_parser(
        "Этап 2. Формирование машинного кода УВМ.",
        "Показать байты каждой команды.",
    )
    args = parser.parse_args()

    try:
        instructions = read_program(args.source)
        commands = [encode_instruction(fields) for fields in instructions]
        args.output.parent.mkdir(parents=True, exist_ok=True)
        size = args.output.write_bytes(b"".join(commands))
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Размер двоичного файла: {size} байт")
    if args.test:
        for command in commands:
            print(", ".join(f"0x{byte:02X}" for byte in command))


if __name__ == "__main__":
    main()