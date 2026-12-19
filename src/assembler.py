import argparse
import csv
from pathlib import Path

OP_LOAD_CONST = 57
OP_READ_MEM = 61
OP_WRITE_MEM = 75
OP_BINARY_GE = 36

MIN_ARGS_THREE = 3
MIN_ARGS_FOUR = 4

IDX_OP = 0
IDX_ARG1 = 1
IDX_ARG2 = 2
IDX_ARG3 = 3


def parse_load_const(row: list[str]) -> dict[str, int]:
    if len(row) < MIN_ARGS_THREE:
        raise ValueError(f"Недостаточно аргументов: {row}")
    return {
        "A": OP_LOAD_CONST,
        "B": int(row[IDX_ARG1]),
        "C": int(row[IDX_ARG2]),
    }


def parse_read_mem(row: list[str]) -> dict[str, int]:
    if len(row) < MIN_ARGS_THREE:
        raise ValueError(f"Недостаточно аргументов: {row}")
    return {
        "A": OP_READ_MEM,
        "B": int(row[IDX_ARG1]),
        "C": int(row[IDX_ARG2]),
    }


def parse_write_mem(row: list[str]) -> dict[str, int]:
    if len(row) < MIN_ARGS_FOUR:
        raise ValueError(f"Недостаточно аргументов: {row}")
    return {
        "A": OP_WRITE_MEM,
        "B": int(row[IDX_ARG1]),
        "C": int(row[IDX_ARG2]),
        "D": int(row[IDX_ARG3]),
    }


def parse_binary_ge(row: list[str]) -> dict[str, int]:
    if len(row) < MIN_ARGS_FOUR:
        raise ValueError(f"Недостаточно аргументов: {row}")
    return {
        "A": OP_BINARY_GE,
        "B": int(row[IDX_ARG1]),
        "C": int(row[IDX_ARG2]),
        "D": int(row[IDX_ARG3]),
    }


COMMAND_HANDLERS = {
    "LOAD_CONST": parse_load_const,
    "READ_MEM": parse_read_mem,
    "WRITE_MEM": parse_write_mem,
    "GE": parse_binary_ge,
}


def assemble_csv(source_path: Path) -> list[dict[str, int]]:
    instructions: list[dict[str, int]] = []
    with source_path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        for row in reader:
            if not row:
                continue
            mnemonic = row[IDX_OP].strip().upper()
            handler = COMMAND_HANDLERS.get(mnemonic)
            if handler is None:
                raise ValueError(f"Неизвестная команда: {mnemonic}")
            instructions.append(handler(row))
    return instructions


def format_instruction(instr: dict[str, int]) -> str:
    parts = [f"{key}={val}" for key, val in instr.items()]
    return f"({', '.join(parts)})"


def parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (Вариант 19)"
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        help="Путь к исходному CSV-файлу с текстом программы",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        required=True,
        help="Путь к двоичному файлу-результату",
    )
    parser.add_argument(
        "-t",
        "--test",
        action="store_true",
        help="Режим тестирования",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_cli_args()
    ir_program = assemble_csv(args.input)

    if args.test:
        for instr in ir_program:
            print(format_instruction(instr))


if __name__ == "__main__":
    main()
