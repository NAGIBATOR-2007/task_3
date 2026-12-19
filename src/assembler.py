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

SIZE_FOUR_BYTES = 4
SIZE_THREE_BYTES = 3
BYTE_ORDER = "little"

SHIFT_B = 7
SHIFT_C_LOAD = 21
SHIFT_C_READ = 12
SHIFT_C_WRITE = 16
SHIFT_D_WRITE = 21
SHIFT_C_GE = 12
SHIFT_D_GE = 17

MASK_7_BITS = 0x7F
MASK_14_BITS = 0x3FFF
MASK_5_BITS = 0x1F
MASK_16_BITS = 0xFFFF
MASK_9_BITS = 0x1FF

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

PARSE_HANDLERS = {
    "LOAD_CONST": parse_load_const,
    "READ_MEM": parse_read_mem,
    "WRITE_MEM": parse_write_mem,
    "GE": parse_binary_ge,
}

def encode_load_const(instr: dict[str, int]) -> bytes:
    val = instr["A"] & MASK_7_BITS
    val |= (instr["B"] & MASK_14_BITS) << SHIFT_B
    val |= (instr["C"] & MASK_5_BITS) << SHIFT_C_LOAD
    return val.to_bytes(SIZE_FOUR_BYTES, byteorder=BYTE_ORDER)

def encode_read_mem(instr: dict[str, int]) -> bytes:
    val = instr["A"] & MASK_7_BITS
    val |= (instr["B"] & MASK_5_BITS) << SHIFT_B
    val |= (instr["C"] & MASK_16_BITS) << SHIFT_C_READ
    return val.to_bytes(SIZE_FOUR_BYTES, byteorder=BYTE_ORDER)

def encode_write_mem(instr: dict[str, int]) -> bytes:
    val = instr["A"] & MASK_7_BITS
    val |= (instr["B"] & MASK_9_BITS) << SHIFT_B
    val |= (instr["C"] & MASK_5_BITS) << SHIFT_C_WRITE
    val |= (instr["D"] & MASK_5_BITS) << SHIFT_D_WRITE
    return val.to_bytes(SIZE_FOUR_BYTES, byteorder=BYTE_ORDER)

def encode_binary_ge(instr: dict[str, int]) -> bytes:
    val = instr["A"] & MASK_7_BITS
    val |= (instr["B"] & MASK_5_BITS) << SHIFT_B
    val |= (instr["C"] & MASK_5_BITS) << SHIFT_C_GE
    val |= (instr["D"] & MASK_5_BITS) << SHIFT_D_GE
    return val.to_bytes(SIZE_THREE_BYTES, byteorder=BYTE_ORDER)

ENCODE_HANDLERS = {
    OP_LOAD_CONST: encode_load_const,
    OP_READ_MEM: encode_read_mem,
    OP_WRITE_MEM: encode_write_mem,
    OP_BINARY_GE: encode_binary_ge,
}

def assemble_csv(source_path: Path) -> list[dict[str, int]]:
    instructions: list[dict[str, int]] = []
    with source_path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        for row in reader:
            if not row:
                continue
            mnemonic = row[IDX_OP].strip().upper()
            handler = PARSE_HANDLERS.get(mnemonic)
            if handler is None:
                raise ValueError(f"Неизвестная команда: {mnemonic}")
            instructions.append(handler(row))
    return instructions

def encode_program(instructions: list[dict[str, int]]) -> list[bytes]:
    encoded_list: list[bytes] = []
    for instr in instructions:
        opcode = instr["A"]
        encoder = ENCODE_HANDLERS.get(opcode)
        if encoder is None:
            raise ValueError(f"Неизвестный код операции: {opcode}")
        encoded_list.append(encoder(instr))
    return encoded_list

def format_bytes(chunk: bytes) -> str:
    return ", ".join(f"0x{byte:02X}" for byte in chunk)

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
    encoded_chunks = encode_program(ir_program)

    args.output.write_bytes(b"".join(encoded_chunks))
    print(f"Ассемблировано команд: {len(ir_program)}")

    if args.test:
        for chunk in encoded_chunks:
            print(format_bytes(chunk))

if __name__ == "__main__":
    main()
